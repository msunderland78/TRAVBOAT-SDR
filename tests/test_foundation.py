import json
from dataclasses import replace
from pathlib import Path
import re
import time

from argon2 import PasswordHasher
from fastapi.testclient import TestClient
import pytest
from starlette.websockets import WebSocketDisconnect

from sdrapp.catalog import MODULES
from sdrapp.config import Settings
from sdrapp.db import User
from sdrapp.main import create_app

PASSWORD = "test-only-password-not-a-deployed-secret"
ORIGIN = "https://testserver"


def sign_in(client, username="operator", password=PASSWORD):
    page = client.get("/login")
    nonce = re.search(r'name="nonce" value="([^"]+)"', page.text)[1]
    return client.post(
        "/login",
        data={"username": username, "password": password, "nonce": nonce},
        headers={"Origin": ORIGIN},
        follow_redirects=False,
    )


def headers(client):
    page = client.get("/")
    csrf = re.search(r'name="csrf-token" content="([^"]+)"', page.text)[1]
    return {"Origin": ORIGIN, "X-CSRF-Token": csrf}


@pytest.fixture
def configured(tmp_path):
    settings = Settings(
        data_dir=tmp_path / "state",
        origin=ORIGIN,
        root=Path(__file__).resolve().parents[1],
        inventory=tmp_path / "status.json",
    )
    app = create_app(settings)
    with TestClient(app, base_url=ORIGIN) as client:
        hashed = PasswordHasher().hash(PASSWORD)
        with app.state.store.session() as db:
            for username, role in [
                ("operator", "operator"),
                ("viewer", "viewer"),
                ("second", "operator"),
            ]:
                db.add(User(username=username, role=role, password_hash=hashed))
        yield app, client


def test_login_cookies_logout_and_origin(configured):
    app, client = configured
    assert client.get("/", follow_redirects=False).status_code == 303
    assert client.get("/api/v1/state").status_code == 401
    assert client.post("/login", data={}).status_code == 403
    result = sign_in(client)
    assert result.status_code == 303
    cookie = result.headers.get("set-cookie", "")
    assert "Secure" in cookie and "HttpOnly" in cookie and "SameSite=strict" in cookie
    assert client.get("/api/v1/state").status_code == 200
    assert client.post("/api/v1/logout").status_code == 403
    assert client.post("/api/v1/logout", headers=headers(client)).status_code == 200
    assert client.get("/api/v1/state").status_code == 401


def test_expired_login_form_recovers_without_raw_json(configured):
    _, client = configured
    page = client.get("/login")
    old_nonce = re.search(r'name="nonce" value="([^"]+)"', page.text)[1]
    client.cookies.clear()
    form = {"username": "operator", "password": PASSWORD, "nonce": old_nonce}
    expired = client.post("/login", data=form, headers={"Origin": ORIGIN})
    assert expired.status_code == 403
    assert expired.headers["content-type"].startswith("text/html")
    assert "Your sign-in page expired" in expired.text
    fresh_nonce = re.search(r'name="nonce" value="([^"]+)"', expired.text)[1]
    assert fresh_nonce != old_nonce
    result = client.post(
        "/login",
        data={**form, "nonce": fresh_nonce},
        headers={"Origin": ORIGIN},
        follow_redirects=False,
    )
    assert result.status_code == 303
    assert client.get("/api/v1/state").status_code == 200


def test_all_thirteen_routes_honest_without_decoders(configured):
    _, client = configured
    sign_in(client)
    for module in MODULES:
        path = "/" if module.id == "home" else "/" + module.id
        page = client.get(path)
        assert page.status_code == 200
        assert f'data-page="{module.id}"' in page.text
        assert page.text.count('class="band-tile') == 13
        if module.id != "home":
            assert "Under construction" in page.text
            assert "Live reception not enabled" in page.text
        fragment = client.get(path, headers={"X-SDR-Fragment": "1"})
        assert fragment.status_code == 200 and "<html" not in fragment.text
    assert client.get("/not-a-section").status_code == 404
    state = client.get("/api/v1/state").json()
    assert state["receiver"]["frequency_hz"] is None
    assert state["receiver"]["task"] is None
    assert state["exports_enabled"] is False
    assert client.get("/api/v1/jobs").json()["available"] is False
    assert client.get("/api/v1/audio/diagnostic.mp3").status_code == 503


def test_presets_validation_ownership_and_escaping(configured):
    _, client = configured
    sign_in(client)
    body = {
        "module": "marine-vhf",
        "name": "<script>alert(1)</script>",
        "frequency_hz": 156800000,
        "mode": "NFM",
    }
    assert client.post("/api/v1/presets", json=body).status_code == 403
    auth = headers(client)
    assert (
        client.post(
            "/api/v1/presets", json=body, headers={**auth, "Origin": "https://other.example"}
        ).status_code
        == 403
    )
    assert (
        client.post(
            "/api/v1/presets", json={**body, "frequency_hz": 1090000000}, headers=auth
        ).status_code
        == 422
    )
    assert (
        client.post("/api/v1/presets", json={**body, "mode": "AM"}, headers=auth).status_code == 422
    )
    assert (
        client.post(
            "/api/v1/presets", json={**body, "frequency_hz": True}, headers=auth
        ).status_code
        == 422
    )
    response = client.post("/api/v1/presets", json=body, headers=auth)
    assert response.status_code == 201
    preset_id = response.json()["id"]
    html = client.get("/marine-vhf").text
    assert "&lt;script&gt;alert(1)&lt;/script&gt;" in html
    assert "<script>alert(1)</script>" not in html
    client.post("/api/v1/logout", headers=auth)
    sign_in(client, "second")
    assert client.get("/api/v1/presets?module=marine-vhf").json() == []
    assert client.delete(f"/api/v1/presets/{preset_id}", headers=headers(client)).status_code == 404


@pytest.mark.parametrize("landing", ["marine-ais", "navtex", "weather-fax"])
def test_preferences_survive_reopen_and_choose_landing_page(configured, landing):
    app, client = configured
    sign_in(client)
    auth = headers(client)
    pref = {"units": "metric", "preferred_module": landing}
    assert client.post("/api/v1/preferences", json=pref, headers=auth).status_code == 200
    assert (
        client.post(
            "/api/v1/preferences", json={**pref, "preferred_module": "bogus"}, headers=auth
        ).status_code
        == 422
    )
    client.post("/api/v1/logout", headers=auth)
    second_app = create_app(app.state.settings)
    with TestClient(second_app, base_url=ORIGIN) as reopened:
        assert sign_in(reopened).headers["location"] == "/" + landing
        assert '<option value="metric" selected>' in reopened.get("/").text


def test_commands_roles_and_no_hardware_side_effect(configured):
    _, client = configured
    command = {
        "request_id": "test-command-1",
        "module": "marine-vhf",
        "action": "tune",
        "frequency_hz": 156800000,
        "expected_revision": 0,
    }
    sign_in(client, "viewer")
    auth = headers(client)
    assert client.post("/api/v1/receiver/commands", json=command, headers=auth).status_code == 403
    client.post("/api/v1/logout", headers=auth)
    sign_in(client)
    auth = headers(client)
    response = client.post("/api/v1/receiver/commands", json=command, headers=auth)
    assert response.status_code == 501 and "No radio command" in response.json()["detail"]
    assert client.get("/api/v1/state").json()["receiver"]["revision"] == 0


def test_bulletin_placeholders_cannot_command_configured_receiver(configured):
    original, _ = configured
    app = create_app(replace(original.state.settings, radio_socket=Path("/unused-test.sock")))
    commands = []

    async def request(payload):
        if payload["kind"] == "command":
            commands.append(payload)
        return {"ok": True}

    app.state.radio.request = request
    with TestClient(app, base_url=ORIGIN) as client:
        sign_in(client)
        auth = headers(client)
        for module in ["navtex", "weather-fax"]:
            assert client.get("/" + module).status_code == 200
            state = next(m for m in client.get("/api/v1/state").json()["modules"]
                         if m["id"] == module)
            assert state["implementation"] == "planned"
            assert state["runtime"] == "not_configured"
            for action in ["tune", "scan", "capture", "decode", "stop", "record", "settings"]:
                response = client.post("/api/v1/receiver/commands", headers=auth, json={
                    "request_id": "placeholder-command", "module": module, "action": action,
                    "frequency_hz": 518000, "expected_revision": 0,
                    "client_id": "fixture-browser",
                })
                assert response.status_code == 501
                assert "No radio command" in response.json()["detail"]
        assert not commands


def test_stale_inventory_is_never_live(configured):
    app, client = configured
    sign_in(client)
    path = app.state.settings.inventory
    path.write_text(
        json.dumps({"observed_at": time.time() - 120, "usb": [{"driver": "dvb_usb_rtl28xxu"}]})
    )
    assert client.get("/api/v1/state").json()["inventory_stale"] is True
    path.write_text(
        json.dumps({"observed_at": time.time(), "usb": [{"driver": "dvb_usb_rtl28xxu"}]})
    )
    state = client.get("/api/v1/state").json()
    assert state["inventory_stale"] is False
    assert state["receiver"]["state"] == "not_configured"
    path.write_text("broken-json")
    assert client.get("/api/v1/state").json()["inventory_stale"] is True


def test_websocket_requires_session_and_origin(configured):
    _, client = configured
    with pytest.raises(WebSocketDisconnect):
        with client.websocket_connect("wss://testserver/api/v1/events", headers={"Origin": ORIGIN}):
            pass
    sign_in(client)
    with pytest.raises(WebSocketDisconnect):
        with client.websocket_connect(
            "wss://testserver/api/v1/events", headers={"Origin": "https://other.example"}
        ):
            pass
    with client.websocket_connect(
        "wss://testserver/api/v1/events", headers={"Origin": ORIGIN}
    ) as ws:
        message = ws.receive_json()
        assert message["type"] == "snapshot"
        assert message["state"]["receiver"]["task"] is None


def test_security_headers_and_host_boundary(configured):
    _, client = configured
    response = client.get("/login")
    assert "frame-ancestors 'none'" in response.headers["content-security-policy"]
    assert response.headers["cache-control"] == "no-store"
    assert "strict-transport-security" not in response.headers
    assert client.get("/healthz", headers={"Host": "untrusted.example"}).status_code == 400
    assert client.post("/login", content=b"x" * 17000).status_code == 413


def test_login_failure_is_generic_and_limited(configured):
    _, client = configured
    for _ in range(8):
        response = sign_in(client, "missing-user", "wrong-password")
        assert response.status_code == 401
        assert "Username or password was not recognized" in response.text
    assert sign_in(client, "missing-user", "wrong-password").status_code == 429
