import json
from sdr_radio.__main__ import Receiver
from sdr_radio.device import DeviceError
from sdrapp.receiver_status import receiver_status


IDENTITY = {
    "manufacturer": "Test",
    "product": "Test USB",
    "serial": "fixture-only",
    "tuner": "R820T / R820T2 family",
    "gain_steps_db": [0.0, 49.6],
    "rtl_clock_hz": 28800000,
    "tuner_clock_hz": 28800000,
    "sampling_mode": "Quadrature",
    "frequency_correction_ppm": 0,
    "configured_sample_rate_hz": None,
    "bias_tee": "off_requested_locked",
    "bias_voltage_verified": False,
}


class FakeDevice:
    def __init__(self, error=None):
        self.opens, self.beats, self.closes = 0, 0, 0
        self.error = error

    def open(self):
        self.opens += 1
        if self.error:
            raise self.error
        return IDENTITY

    def heartbeat(self):
        self.beats += 1
        if self.error:
            raise self.error

    def close(self):
        self.closes += 1


def test_status_ticks_hold_one_handle_without_acquisition():
    device = FakeDevice()
    receiver = Receiver(lambda: device)
    first = receiver.tick()
    for _ in range(5):
        state = receiver.tick()
    assert first["state"] == state["state"] == "idle"
    assert device.opens == 1 and device.beats == 5
    assert state["samples_acquired"] == 0 and state["frequency_hz"] is None
    assert not state["acquisition_enabled"] and state["sample_loss"] is None
    receiver.close()
    assert device.closes == 1


def test_busy_permission_loss_and_retry_clear_identity():
    for code, expected in [(-6, "busy"), (-3, "permission_denied"), (-4, "absent")]:
        now = [0]
        device = FakeDevice()
        receiver = Receiver(lambda: device, clock=lambda: now[0])
        assert receiver.tick()["state"] == "idle"
        device.error = DeviceError(code, "Test")
        failed = receiver.tick()
        assert failed["state"] == expected and failed["identity"] is None
        assert failed["opened_at"] is None and device.closes == 1
        assert receiver.tick()["open_attempts"] == 1
        now[0] = 11
        device.error = None
        assert receiver.tick()["state"] == "idle"
        assert device.opens == 2


def test_reader_rejects_stale_invalid_and_disconnected_observations(tmp_path):
    target, access = tmp_path / "status.json", tmp_path / "access.json"
    observed = Receiver(FakeDevice).tick()
    observed["observed_at"] = 100
    target.write_text(json.dumps(observed))
    access.write_text(json.dumps({"state": "ready", "observed_at": 100}))
    assert receiver_status(target, access, now=101)["state"] == "idle"
    stale = receiver_status(target, access, now=120)
    assert stale["state"] == "backend_stale" and stale["identity"] is None
    access.write_text(json.dumps({"state": "absent", "observed_at": 101, "reason": "Disconnected"}))
    assert receiver_status(target, access, now=102)["state"] == "absent"
    assert receiver_status(target, access, now=102)["identity"] is None
    target.write_text('{"state":"idle","observed_at":100}')
    access.unlink()
    assert receiver_status(target, access, now=102)["state"] == "backend_unavailable"
    assert receiver_status(None, None)["state"] == "not_configured"


def test_reading_home_status_does_not_touch_receiver_file(tmp_path):
    target = tmp_path / "status.json"
    data = Receiver(FakeDevice).tick()
    target.write_text(json.dumps(data))
    before = target.read_bytes(), target.stat().st_mtime_ns
    for _ in range(30):
        assert receiver_status(target, None)["state"] == "idle"
    assert (target.read_bytes(), target.stat().st_mtime_ns) == before
