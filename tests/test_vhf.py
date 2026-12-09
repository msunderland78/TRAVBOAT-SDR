import json
import time
import uuid
from pathlib import Path
import queue

import numpy as np
import pytest
from scipy import signal

from sdr_radio.dsp import NFM, Decimator, IQ_RATE, BLOCK_BYTES
from sdr_radio.live import LiveReceiver, CommandError, frequency_valid
from test_receiver_status import IDENTITY, FakeDevice


class StreamingDevice(FakeDevice):
    def __init__(self):
        super().__init__()
        self.samples = queue.Queue()
        self.sample_count = self.dropped_samples = 0
        self.read_result = None
        self.starts = []
        self.stops = 0

    def start(self, hz, gain, ppm):
        self.starts.append((hz, gain, ppm))

    def stop(self):
        self.stops += 1

    def describe(self):
        return IDENTITY


@pytest.fixture
def engine(tmp_path):
    clock = [100.0]
    device = StreamingDevice()
    engine = LiveReceiver(lambda: device, tmp_path / "status.json", lambda: clock[0])
    engine.tick()
    engine.command({"kind": "heartbeat", "instance": "test-api"})
    return engine, device, clock


def command(engine, **kwargs):
    return {
        "kind": "command",
        "request_id": str(uuid.uuid4()),
        "boot_id": engine.data["boot_id"],
        "expected_revision": engine.data["revision"],
        "controller": "a" * 64,
        "operator": "test",
        "client_id": "test-browser",
        "sent_at": time.time(),
        "module": "marine-vhf",
        "action": "tune",
        "frequency_hz": 156800000,
        **kwargs,
    }


def test_command_ownership_revision_idempotency_and_api_restart(engine):
    rx, device, _ = engine
    request = command(rx)
    result = rx.command(request)
    assert rx.data["state"] == "receiving" and len(device.starts) == 1
    assert (
        rx.command({**request, "sent_at": time.time() + 0.1}) == result and len(device.starts) == 1
    )
    with pytest.raises(CommandError) as failure:
        rx.command({**request, "frequency_hz": 156450000})
    assert failure.value.status == 409
    for stale in [
        command(rx, expected_revision=0),
        command(rx, boot_id="previous-boot"),
        command(rx, sent_at=time.time() - 10),
        command(rx, controller="b" * 64),
    ]:
        with pytest.raises(CommandError) as failure:
            rx.command(stale)
        assert failure.value.status == 409
    rx.command(command(rx, controller="b" * 64, takeover=True))
    assert len(device.starts) == 2 and device.opens == 1
    rx.command({"kind": "heartbeat", "instance": "restarted-api"})
    assert rx.data["state"] == "idle" and rx.dsp is None
    assert device.opens == 1
    rx.command(command(rx))
    rx.command(command(rx, action="stop", controller="b" * 64))
    assert rx.data["state"] == "idle" and rx.data["frequency_hz"] is None


@pytest.mark.parametrize('module,hz', [
    ('marine-vhf', 156800000), ('marine-weather', 162450000),
    ('aircraft-voice', 119850000),
])
def test_settings_takeover_keeps_carrier_and_deadline(engine, module, hz):
    rx, device, clock = engine
    rx.command(command(rx, module=module, frequency_hz=hz, squelch_db=0))
    deadline, epoch, mode = rx.ends_at, rx.data['epoch'], rx.data['mode']
    clock[0] += 2
    gain = IDENTITY['gain_steps_db'][-1]
    settings = dict(module=module, action='settings', controller='b' * 64,
                    client_id='new-browser', frequency_hz=118000000, squelch_db=10,
                    duration_seconds=3600, ppm=2, gain_db=gain)
    with pytest.raises(CommandError) as rejected:
        rx.command(command(rx, **settings))
    assert rejected.value.status == 409
    assert rx.squelch_db == 0 and len(device.starts) == 1
    rx.command(command(rx, takeover=True, **settings))
    assert rx.data['owner_client_id'] == 'new-browser'
    assert rx.data['squelch_db'] == 10
    assert rx.data['frequency_hz'] == hz and device.starts[-1][0] == hz
    assert device.starts[-1] == (hz, gain, 2)
    assert rx.data['rtl_agc'] is False and rx.data['tuner_agc'] is False
    assert rx.data['rf_bandwidth_hz'] == (8000 if module == 'aircraft-voice' else 16000)
    assert rx.data['mode'] == mode and rx.ends_at == deadline
    assert rx.data['epoch'] > epoch  # Old audio is discarded when settings change.
    rx.command(command(rx, **{**settings, 'squelch_db': 0}))
    assert rx.squelch_db == 0 and rx.ends_at == deadline


def test_scan_hold_resume_seek_and_epoch_queue_flush(engine):
    rx, device, clock = engine
    rx.command(command(rx, action="scan", frequencies=[156800000, 156450000], squelch_db=6))
    epoch = rx.data["epoch"]

    class DSP:
        opened = False

        def process(self, raw, threshold, settling=False):
            return b"pcm", {
                "squelch_open": self.opened,
                "signal_dbfs": -30.0,
                "above_noise_db": 12.0 if self.opened else 0.0,
                "squelch_level_db": 12.0 if self.opened else 0.0,
            }

    dsp = DSP()
    rx.dsp = dsp
    clock[0] += 1
    dsp.opened = True
    rx.process(b"")
    assert rx.data["state"] == "holding"
    dsp.opened = False
    clock[0] += 0.5
    rx.process(b"")
    assert rx.data["frequency_hz"] == 156800000
    clock[0] += 3
    rx.process(b"")
    assert rx.data["frequency_hz"] == 156450000 and rx.data["epoch"] > epoch
    rx.command(command(rx, action="resume"))
    assert rx.data["frequency_hz"] == 156800000
    rx.command(command(rx, action="seek", frequencies=[156800000, 156450000]))
    rx.dsp = dsp
    dsp.opened = True
    clock[0] += 1
    rx.process(b"")
    assert rx.data["state"] == "receiving" and rx.scan is None
    rx.command(command(rx, action="stop"))
    assert not rx.data["acquisition_enabled"]


def test_channel_pack_and_receive_parameter_boundaries(engine):
    rx, _, _ = engine
    for hz in [156525000, 161975000, 162025000, 156800001, 162550000, True]:
        assert not frequency_valid(hz, "marine-vhf")
        with pytest.raises(CommandError):
            rx.command(command(rx, frequency_hz=hz))
    for invalid in [
        {"gain_db": 9.9},
        {"ppm": 101},
        {"squelch_db": 31},
        {"duration_seconds": 3601},
        {"action": "scan", "frequencies": [156800000, 156450000], "squelch_db": 0},
    ]:
        with pytest.raises(CommandError):
            rx.command(command(rx, **invalid))
    pack = json.loads(
        (Path(__file__).parents[1] / "config/bands/us-marine-vhf-2026-12.json").read_text()
    )
    channels = {x["channel"]: x for x in pack["channels"]}
    assert len(channels) == 51
    assert channels["16"]["ships_hz"] == 156800000
    assert channels["09"]["ships_hz"] == 156450000
    assert channels["20"]["ships_hz"] == 157000000 and channels["20"]["shore_hz"] == 161600000
    assert all(not channels[x]["voice"] for x in ["70", "AIS 1", "AIS 2"])
    assert all(not channels[x]["scan_eligible"] for x in ["15", "27", "28"])


def test_polyphase_filter_preserves_block_boundaries():
    rng = np.random.default_rng(123)
    values = rng.normal(size=4096) + 1j * rng.normal(size=4096)
    taps = signal.firwin(129, 0.1)
    reference = signal.lfilter(taps, [1], values)[::8]
    decimator = Decimator(taps, 8, np.complex128)
    actual = np.concatenate([decimator.process(v) for v in np.split(values, 4)])
    np.testing.assert_allclose(actual, reference, atol=1e-14)


def test_nfm_recovers_tone_squelches_noise_and_limits_audio():
    rng = np.random.default_rng(42)
    length = BLOCK_BYTES // 2 * 24
    t = np.arange(length) / IQ_RATE
    phase = 2 * np.pi * (-IQ_RATE / 4 * t) - 3 * np.cos(2 * np.pi * 1000 * t)
    iq = 0.35 * np.exp(1j * phase) + 0.005 * (
        rng.normal(size=length) + 1j * rng.normal(size=length)
    )
    raw = np.empty(length * 2, dtype=np.uint8)
    raw[::2] = np.clip(iq.real * 128 + 127.5, 0, 255)
    raw[1::2] = np.clip(iq.imag * 128 + 127.5, 0, 255)
    dsp = NFM()
    pcm = []
    for chunk in np.split(raw, 24):
        audio, metric = dsp.process(chunk.tobytes(), 6)
        pcm.append(np.frombuffer(audio, dtype="<i2"))
    audio = np.concatenate(pcm).astype(float)[2400:] / 32767
    frequencies, psd = signal.periodogram(audio, 24000)
    assert abs(frequencies[np.argmax(psd)] - 1000) < 5
    assert metric["above_noise_db"] > 15 and metric["squelch_open"]
    assert 0.03 < np.sqrt(np.mean(audio**2)) < 0.4
    assert np.max(abs(audio)) <= 0.901
    noise = np.clip(rng.normal(127.5, 5, BLOCK_BYTES), 0, 255).astype(np.uint8)
    for _ in range(4):
        pcm, metric = dsp.process(noise.tobytes(), 6)
    assert metric["squelch_open"] and metric["above_noise_db"] < 2  # held open for 0.4 s
    for _ in range(20):
        pcm, metric = dsp.process(noise.tobytes(), 6)
    assert not metric["squelch_open"] and np.max(abs(np.frombuffer(pcm, dtype="<i2"))) == 0


def test_audio_client_disconnect_does_not_stop_acquisition(engine):
    import asyncio
    from sdr_radio.live import serve
    import tempfile

    rx, device, _ = engine
    rx.command(command(rx))

    async def exercise():
        path = Path(short_path) / "r.sock"
        server = await serve(rx, path)
        try:
            reader, writer = await asyncio.open_unix_connection(str(path))
            writer.write(
                json.dumps(
                    {"kind": "audio", "boot_id": rx.data["boot_id"], "epoch": rx.data["epoch"]}
                ).encode()
                + b"\n"
            )
            await writer.drain()
            assert json.loads(await reader.readline())["ok"]
            writer.transport.abort()
            for queue in list(rx.clients):
                queue.put_nowait(b"pcm" * 1000)
            await asyncio.sleep(0.1)
            assert rx.data["state"] == "receiving" and rx.device is device
            assert device.opens == 1 and device.stops == 0
        finally:
            server.close()
            await server.wait_closed()

    with tempfile.TemporaryDirectory(prefix="sdr-", dir="/tmp") as short_path:
        asyncio.run(exercise())


def test_weather_carriers_and_module_handover(engine):
    rx, _, _ = engine
    for hz in range(162400000, 162550001, 25000):
        rx.command(command(rx, module="marine-weather", frequency_hz=hz))
        assert rx.data["task"] == "marine-weather" and rx.data["frequency_hz"] == hz
    for invalid in [162399999, 162400001, 162575000, 156800000, True]:
        with pytest.raises(CommandError):
            rx.command(command(rx, module="marine-weather", frequency_hz=invalid))
    with pytest.raises(CommandError):
        rx.command(command(rx, action="settings"))
    with pytest.raises(CommandError):
        rx.command(command(rx, controller="b"*64))
    rx.command(command(rx, controller="b"*64, takeover=True))
    assert rx.data["task"] == "marine-vhf"
    rx.command(command(rx, module="marine-weather", action="stop"))
    assert rx.data["state"] == "idle"
    assert not frequency_valid(156800000, "unknown")


def test_weather_comparison_measures_all_carriers_and_can_be_cancelled(engine):
    rx, _, clock = engine
    def start():
        rx.command(command(rx, module="marine-weather", action="compare", frequency_hz=162550000,
                           squelch_db=0, duration_seconds=30))
    class MetricDSP:
        def process(self, raw, squelch, settling=False):
            score = 20.0 if rx.data["frequency_hz"] == 162450000 else 5.0
            return b"pcm", {"signal_dbfs": -35.0, "above_noise_db": score, "squelch_open": True}
    start()
    for _ in range(7):
        rx.dsp = MetricDSP()
        clock[0] += 1.1
        rx.process(b"")
    result = rx.data["weather_comparison"]
    assert result["state"] == "complete" and len(result["results"]) == 7
    assert result["best_frequency_hz"] == rx.data["frequency_hz"] == 162450000
    assert rx.data["state"] == "receiving" and rx.scan is None
    assert rx.data["squelch_db"] == 0
    rx.command({"kind": "heartbeat", "instance": "test-api"})
    start()
    with pytest.raises(CommandError):
        rx.command(command(rx, module="marine-weather", action="resume"))
    rx.command(command(rx, action="stop"))
    assert rx.data["weather_comparison"]["state"] == "interrupted"
    assert rx.data["state"] == "idle" and rx.scan is None
    start()
    rx.command(command(rx))
    assert rx.data["weather_comparison"]["state"] == "interrupted"
    assert rx.data["task"] == "marine-vhf"
    start()
    rx.command({"kind": "heartbeat", "instance": "new-api"})
    assert rx.data["state"] == "idle"
    assert rx.data["weather_comparison"]["state"] == "interrupted"


def test_aircraft_frequency_mode_and_scan_handover(engine):
    from sdr_radio.dsp import AM
    rx, device, _ = engine
    carriers = [119100000, 119850000, 124700000, 132650000, 118950000]
    for hz in [118000000, *carriers, 136975000]:
        rx.command(command(rx, module="aircraft-voice", frequency_hz=hz))
        assert rx.data["mode"] == "AM" and isinstance(rx.dsp, AM)
    for hz in [117975000, 137000000, 119105000, 119108333, 119100001, 162450000, True]:
        with pytest.raises(CommandError):
            rx.command(command(rx, module="aircraft-voice", frequency_hz=hz))
    epoch = rx.data["epoch"]
    rx.command(command(rx, module="aircraft-voice", action="scan", frequency_hz=119100000,
                       frequencies=carriers, squelch_db=6))
    rx.command(command(rx, module="aircraft-voice", action="resume"))
    assert rx.data["frequency_hz"] == 119850000 and rx.data["mode"] == "AM"
    assert rx.data["epoch"] > epoch
    rx.command(command(rx, module="marine-weather", frequency_hz=162450000))
    assert rx.data["mode"] == "NFM" and not isinstance(rx.dsp, AM)
    assert rx.scan is None and device.opens == 1
    rx.command(command(rx, module="aircraft-voice", action="stop"))
    assert rx.data["state"] == "idle"


def test_am_recovers_modulation_with_offset_and_adjacent_channel():
    from sdr_radio.dsp import AM
    rng = np.random.default_rng(19)
    length = BLOCK_BYTES // 2 * 32
    t = np.arange(length) / IQ_RATE
    wanted = .2 * (1 + .6*np.cos(2*np.pi*1000*t)) * np.exp(2j*np.pi*(-IQ_RATE/4+1500)*t)
    adjacent = .3 * (1 + .4*np.cos(2*np.pi*2000*t)) * np.exp(2j*np.pi*(-IQ_RATE/4+25000)*t)
    iq = wanted + adjacent + .002*(rng.normal(size=length)+1j*rng.normal(size=length))
    raw = np.empty(length*2, dtype=np.uint8)
    raw[::2] = np.clip(iq.real*128+127.5, 0, 255)
    raw[1::2] = np.clip(iq.imag*128+127.5, 0, 255)
    dsp = AM()
    frames = []
    for chunk in np.split(raw, 32):
        pcm, metric = dsp.process(chunk.tobytes(), 6)
        frames.append(np.frombuffer(pcm, dtype='<i2'))
    audio = np.concatenate(frames).astype(float)[4800:]/32767
    freq, psd = signal.periodogram(audio, 24000)
    assert abs(freq[np.argmax(psd)]-1000) < 5
    assert psd[np.argmin(abs(freq-1000))] > 100*psd[np.argmin(abs(freq-2000))]
    assert .05 < np.sqrt(np.mean(audio**2)) < .4
    assert np.max(abs(audio)) <= .901
    assert metric['squelch_open'] and metric['above_noise_db'] > 15
    # Noise must mute instead of passing stale samples from the previous carrier.
    noise = np.clip(rng.normal(127.5, 4, BLOCK_BYTES), 0, 255).astype(np.uint8)
    for _ in range(24):  # past the 0.4 s the gate stays open after a signal ends
        pcm, metric = dsp.process(noise.tobytes(), 10)
    assert not metric['squelch_open'] and not np.any(np.frombuffer(pcm, dtype='<i2'))


def test_am_eight_khz_filter_retains_voice_and_rejects_outside_channel():
    from sdr_radio.dsp import AM
    dsp = AM()
    _, response = signal.freqz(dsp.channel.taps, worN=np.array([3000, 3400, 4000, 5000, 6000]),
                              fs=IQ_RATE)
    db = 20 * np.log10(abs(response))
    assert db[0] > -.5 and db[1] > -1.8
    assert -6.1 < db[2] < -5.9  # Nominal full width spans -4 to +4 kHz.
    assert db[3] < -25 and db[4] < -70


@pytest.mark.parametrize('fault', ['ppm_readback', 'rtl_agc'])
def test_device_rejects_unconfirmed_calibration_or_failed_agc_disable(fault):
    from unittest.mock import Mock
    from sdr_radio.device import Device, DeviceError
    device = Device.__new__(Device)
    device.handle = object()
    device.stop = Mock()
    device.lib = Mock()
    device.lib.rtlsdr_get_freq_correction.side_effect = [0, 0 if fault == 'ppm_readback' else 2]
    device.lib.rtlsdr_set_freq_correction.return_value = 0
    device.lib.rtlsdr_set_sample_rate.return_value = 0
    device.lib.rtlsdr_set_agc_mode.return_value = -1
    with pytest.raises(DeviceError, match='Frequency correction readback' if fault == 'ppm_readback' else 'RTL digital AGC off'):
        device.start(119100000, 28, 2)
    device.lib.rtlsdr_read_async.assert_not_called()
    device.lib.rtlsdr_set_tuner_gain_mode.assert_not_called()


@pytest.mark.parametrize('offset', [-4400, -162.55, 0, 162.55, 4400])
def test_fine_spectrum_resolves_weather_ppm_offsets(offset):
    from sdr_radio.dsp import FineSpectrum
    spectrum = FineSpectrum()
    length = BLOCK_BYTES // 2
    for frame in range(12):
        t = (np.arange(length) + frame * length) / IQ_RATE
        iq = .2 * np.exp(2j*np.pi*offset*t) + .1 * np.exp(2j*np.pi*25000*t)
        observed = spectrum.process(iq)
    bins = observed['fine_spectrum_dbfs']
    step = observed['fine_spectrum_step_hz']
    peak = observed['fine_spectrum_start_offset_hz'] + np.argmax(bins)*step
    assert step == 23.4375 and len(bins) == 2049
    assert abs(peak-offset) <= step/2
    assert max(bins) - np.median(bins) > 30


def test_calibration_survives_restart_and_module_change(tmp_path):
    from sdr_radio.calibration import load_calibration
    path = tmp_path / 'calibration.json'
    device = StreamingDevice()
    rx = LiveReceiver(lambda: device, tmp_path/'status.json', lambda: 100,
                      calibration_path=path, serial='test-receiver')
    rx.tick()
    rx.command({'kind':'heartbeat','instance':'test-api'})
    rx.command(command(rx, module='marine-weather', frequency_hz=162550000, ppm=2))
    assert load_calibration(path, 'test-receiver') == (2, None)
    assert path.stat().st_mode & 0o777 == 0o600
    rx.command(command(rx, module='aircraft-voice', frequency_hz=119100000))
    assert device.starts[-1][2] == 2
    rx.stop_task()
    restarted = LiveReceiver(lambda: device, tmp_path/'status.json', lambda: 100,
                             calibration_path=path, serial='test-receiver')
    restarted.tick()
    assert restarted.data['state'] == 'idle' and restarted.data['calibration_ppm'] == 2
    restarted.command({'kind':'heartbeat','instance':'test-api'})
    restarted.command(command(restarted))
    assert device.starts[-1][2] == 2
    with pytest.raises(CommandError):
        restarted.command(command(restarted, frequency_hz=1, ppm=27))
    assert load_calibration(path, 'test-receiver') == (2, None)
    assert load_calibration(path, 'different-receiver')[0] == 0
    path.write_text('{broken')
    assert load_calibration(path, 'test-receiver')[0] == 0
    assert load_calibration(path, 'test-receiver')[1]


def test_failed_calibration_save_stops_and_retains_previous(engine, monkeypatch):
    rx, _, _ = engine
    def fail(*args):
        raise OSError('Disk unavailable')
    monkeypatch.setattr('sdr_radio.live.save_calibration', fail)
    with pytest.raises(CommandError) as result:
        rx.command(command(rx, ppm=1))
    assert result.value.status == 503
    assert rx.data['state'] == 'idle'
    assert rx.ppm == rx.data['calibration_ppm'] == 0
