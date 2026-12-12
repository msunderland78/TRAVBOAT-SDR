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


def test_aircraft_pack_page_and_am_status(configured):
    import time
    from sdrapp.catalog import BY_ID, AIRCRAFT_PACK
    from sdrapp.receiver_status import Observation
    from test_receiver_status import IDENTITY
    old_app, _ = configured
    app = create_app(replace(old_app.state.settings, radio_socket=Path('/unused-test.sock')))
    async def request(payload):
        return {'ok': True}
    app.state.radio.request = request
    aircraft = BY_ID['aircraft-voice']
    assert [(c.label,c.hz) for c in aircraft.channels] == [
        ('DCA Tower',119100000),('Potomac Approach',119850000),
        ('DCA Final Approach',124700000),('DCA ATIS',132650000),('Potomac Departure',118950000)]
    assert AIRCRAFT_PACK['spacing_hz']==25000 and aircraft.mode=='AM'
    Observation.model_validate(dict(state='receiving',reason='test',observed_at=time.time(),
        identity=IDENTITY,opened_at=time.time(),open_attempts=1,backend_version='test',
        driver_revision='test',bias_policy='off',acquisition_enabled=True,mode='AM',task='aircraft-voice'))
    with TestClient(app, base_url=ORIGIN) as client:
        sign_in(client)
        auth=headers(client)
        page=client.get('/aircraft-voice')
        assert page.status_code==200 and 'DCA / Potomac channels' in page.text
        assert '<option>AM</option>' in page.text and '8.33 kHz labels' in page.text
        assert '<option>NFM</option>' not in page.text
        state=client.get('/api/v1/state').json()
        assert next(m for m in state['modules'] if m['id']=='aircraft-voice')['runtime']=='available'
        assert next(m for m in state['modules'] if m['id']=='aircraft-map')['runtime']=='not_configured'
        preset={'module':'aircraft-voice','name':'Test DCA','frequency_hz':119100000,'mode':'AM'}
        assert client.post('/api/v1/presets',json=preset,headers=auth).status_code==201
        assert 'Test DCA' in client.get('/aircraft-voice').text


def test_gain_measurement_command_page_and_observation(configured):
    import time
    from sdrapp.receiver_status import Observation
    from test_receiver_status import IDENTITY
    old_app, _ = configured
    app = create_app(replace(old_app.state.settings, radio_socket=Path('/unused-test.sock')))
    requests = []
    async def request(payload):
        if payload['kind'] == 'command':
            requests.append(payload)
        return {'ok': True}
    app.state.radio.request = request
    body = {'request_id': 'gain-measure-test', 'module': 'aircraft-voice', 'action': 'gain_sweep',
            'expected_revision': 3, 'boot_id': 'fixture-boot', 'client_id': 'fixture-browser'}
    with TestClient(app, base_url=ORIGIN) as client:
        sign_in(client, 'viewer')
        assert client.post('/api/v1/receiver/commands', json=body, headers=headers(client)).status_code == 403
        client.post('/api/v1/logout', headers=headers(client))
        sign_in(client)
        auth = headers(client)
        assert client.post('/api/v1/receiver/commands', json={**body, 'module': 'fm-radio'},
                           headers=auth).status_code == 501
        assert client.post('/api/v1/receiver/commands', json={**body, 'action': 'gain'},
                           headers=auth).status_code == 422
        assert not requests
        assert client.post('/api/v1/receiver/commands', json=body, headers=auth).status_code == 200
        assert requests[-1]['action'] == 'gain_sweep' and requests[-1]['module'] == 'aircraft-voice'
        assert requests[-1]['operator'] == 'operator' and len(requests[-1]['controller']) == 64
        for route in ['marine-vhf', 'marine-weather', 'aircraft-voice']:
            page = client.get('/' + route).text
            assert 'data-vhf-action="gain_sweep"' in page and 'id="gain-sweep-chart"' in page
            assert 'id="vhf-converter"' in page and 'Rail hits · last 10 s' in page
            assert '/static/gain.js?v=' in page
            assert 'It never changes your gain setting' in page
        assert 'gain-panel' not in client.get('/fm-radio').text
    observed = Observation.model_validate(dict(
        state='scanning', reason='test', observed_at=time.time(), identity=IDENTITY,
        opened_at=time.time(), open_attempts=1, backend_version='test', driver_revision='test',
        bias_policy='off', acquisition_enabled=True, mode='AM', task='aircraft-voice',
        gain_sweep={'state': 'running', 'results': [], 'steps': 2},
        metrics={'converter_state': 'ok', 'adc_headroom_db': 12.0})).model_dump()
    assert observed['gain_sweep']['state'] == 'running'
    assert observed['metrics']['adc_headroom_db'] == 12.0


def test_record_command_is_validated_and_offered_only_on_the_aircraft_page(configured):
    from dataclasses import replace
    from pathlib import Path
    old_app, _ = configured
    app = create_app(replace(old_app.state.settings, radio_socket=Path('/unused-test.sock')))
    requests = []
    async def request(payload):
        if payload['kind'] == 'command':
            requests.append(payload)
        return {'ok': True}
    app.state.radio.request = request
    body = {'request_id': 'record-test', 'module': 'aircraft-voice', 'action': 'record',
            'expected_revision': 3, 'boot_id': 'fixture-boot', 'client_id': 'fixture-browser'}
    with TestClient(app, base_url=ORIGIN) as client:
        sign_in(client, 'viewer')
        assert client.post('/api/v1/receiver/commands', json=body, headers=headers(client)).status_code == 403
        client.post('/api/v1/logout', headers=headers(client))
        sign_in(client)
        auth = headers(client)
        for invalid in [{'record_seconds': 61}, {'record_seconds': 4}, {'record_seconds': '30'},
                        {'note': 'x' * 121}, {'note': 5}]:
            assert client.post('/api/v1/receiver/commands', json={**body, **invalid},
                               headers=auth).status_code == 422
        assert not requests
        assert client.post('/api/v1/receiver/commands', json={**body, 'record_seconds': 15, 'note': 'weak'},
                           headers=auth).status_code == 200
        assert requests[-1]['action'] == 'record' and requests[-1]['record_seconds'] == 15
        assert requests[-1]['note'] == 'weak' and requests[-1]['operator'] == 'operator'
        assert client.post('/api/v1/receiver/commands', json={**body, 'action': 'record_stop'},
                           headers=auth).status_code == 200
        assert requests[-1]['action'] == 'record_stop' and requests[-1]['record_seconds'] == 30
        page = client.get('/aircraft-voice').text
        assert 'data-vhf-action="record"' in page and 'data-vhf-action="record_stop"' in page
        assert 'never retunes, changes a setting or extends the listening timer' in page
        assert '/static/record.js?v=' in page
        for route in ['marine-vhf', 'marine-weather', 'fm-radio']:
            assert 'record-panel' not in client.get('/' + route).text


def test_deemphasis_setting_is_validated_and_offered_only_on_fm_pages(configured):
    old_app, _ = configured
    app = create_app(replace(old_app.state.settings, radio_socket=Path('/unused-test.sock')))
    requests = []
    async def request(payload):
        if payload['kind'] == 'command':
            requests.append(payload)
        return {'ok': True}
    app.state.radio.request = request
    body = {'request_id': 'deemphasis-test', 'module': 'marine-weather', 'action': 'settings',
            'expected_revision': 3, 'boot_id': 'fixture-boot', 'client_id': 'fixture-browser'}
    with TestClient(app, base_url=ORIGIN) as client:
        sign_in(client)
        auth = headers(client)
        assert client.post('/api/v1/receiver/commands', json={**body, 'deemphasis': True},
                           headers=auth).status_code == 200
        assert requests[-1]['deemphasis'] is True
        assert client.post('/api/v1/receiver/commands', json=body, headers=auth).status_code == 200
        assert requests[-1]['deemphasis'] is None  # omitted: the receiver keeps its setting
        for invalid in ('on', 1):
            assert client.post('/api/v1/receiver/commands', json={**body, 'deemphasis': invalid},
                               headers=auth).status_code == 422
        assert len(requests) == 2
        for route in ['marine-vhf', 'marine-weather']:
            assert 'id="vhf-deemphasis"' in client.get('/' + route).text
        assert 'vhf-deemphasis' not in client.get('/aircraft-voice').text
