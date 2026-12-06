from dataclasses import replace
from pathlib import Path

from fastapi.testclient import TestClient

from sdrapp.main import create_app
from test_foundation import configured as configured, sign_in, headers, ORIGIN


def test_live_commands_keep_auth_and_forward_only_operator_identity(configured):
    old_app, _ = configured
    app = create_app(replace(old_app.state.settings, radio_socket=Path("/unused-test.sock")))
    requests = []

    async def request(payload):
        if payload["kind"] == "command":
            requests.append(payload)
        return {"ok": True, "revision": 1}

    app.state.radio.request = request
    body = {
        "request_id": "test-vhf-command",
        "module": "marine-vhf",
        "action": "tune",
        "expected_revision": 0,
        "boot_id": "fixture-boot",
        "client_id": "fixture-browser",
        "frequency_hz": 156800000,
    }
    with TestClient(app, base_url=ORIGIN) as client:
        assert client.get("/api/v1/audio/live.mp3?boot_id=test&epoch=1").status_code == 401
        sign_in(client, "viewer")
        assert (
            client.post("/api/v1/receiver/commands", json=body, headers=headers(client)).status_code
            == 403
        )
        assert not requests
        client.post("/api/v1/logout", headers=headers(client))
        sign_in(client)
        auth = headers(client)
        assert client.post("/api/v1/receiver/commands", json=body).status_code == 403
        assert (
            client.post(
                "/api/v1/receiver/commands", json={**body, "frequency_hz": True}, headers=auth
            ).status_code
            == 422
        )
        assert (
            client.post(
                "/api/v1/receiver/commands", json={**body, "module": "marine-ais"}, headers=auth
            ).status_code
            == 501
        )
        assert not requests
        assert client.post("/api/v1/receiver/commands", json=body, headers=auth).status_code == 200
        assert len(requests) == 1
        assert requests[0]["operator"] == "operator" and len(requests[0]["controller"]) == 64
        assert requests[0]["sent_at"] > 0
        assert client.get("/api/v1/audio/live.mp3?boot_id=test&epoch=1").status_code == 409
        assert client.get("/api/v1/state").json()["vhf_available"]


def test_weather_page_capability_presets_and_compare_command(configured):
    old_app, _ = configured
    app = create_app(replace(old_app.state.settings, radio_socket=Path("/unused-test.sock")))
    requests = []
    async def request(payload):
        if payload["kind"] == "command":
            requests.append(payload)
        return {"ok": True}
    app.state.radio.request = request
    with TestClient(app, base_url=ORIGIN) as client:
        sign_in(client)
        auth = headers(client)
        page = client.get('/marine-weather')
        assert page.status_code == 200 and 'Compare &amp; listen to strongest' in page.text
        assert 'Weather alerts/SAME decoding are not enabled' in page.text
        state = client.get('/api/v1/state').json()
        assert next(m for m in state['modules'] if m['id']=='marine-weather')['runtime']=='available'
        assert next(m for m in state['modules'] if m['id']=='marine-ais')['runtime']=='not_configured'
        body = {'request_id':'weather-compare-test','module':'marine-weather','action':'compare',
                'frequency_hz':162550000,'expected_revision':0,'client_id':'weather-browser'}
        assert client.post('/api/v1/receiver/commands',json=body,headers=auth).status_code==200
        assert requests[-1]['module']=='marine-weather' and requests[-1]['action']=='compare'
        preset={'module':'marine-weather','name':'Weather test','frequency_hz':162450000,'mode':'NFM'}
        assert client.post('/api/v1/presets',json=preset,headers=auth).status_code==201
        assert 'Weather test' in client.get('/marine-weather').text
