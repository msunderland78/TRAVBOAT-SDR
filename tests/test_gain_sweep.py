"""Converter headroom metrics, level windows and the bounded gain measurement.

Synthetic data and a fake device only; nothing here opens USB or contacts BOATPI5.
"""

import json

import numpy as np
import pytest

from sdr_radio.dsp import AM, NFM, BLOCK_BYTES, IQ_RATE
from sdr_radio.live import CommandError, LiveReceiver
from sdr_radio.measure import (
    LevelWindow,
    decibels,
    power,
    quantization_floor_dbfs,
    recommend_gain,
    summarize_step,
    sweep_seconds,
)
from sdrapp.receiver_status import receiver_status
from test_receiver_status import IDENTITY
from test_vhf import StreamingDevice, command

R820T_STEPS = [0.0, 0.9, 1.4, 2.7, 3.7, 7.7, 8.7, 12.5, 14.4, 15.7, 16.6, 19.7, 20.7, 22.9,
               25.4, 28.0, 29.7, 32.8, 33.8, 36.4, 37.2, 38.6, 40.2, 42.1, 43.4, 43.9, 44.5,
               48.0, 49.6]


class SteppedDevice(StreamingDevice):
    """Fake receiver that reports a chosen list of manual gain steps."""

    def __init__(self, steps):
        super().__init__()
        self.identity = {**IDENTITY, "gain_steps_db": list(steps)}

    def open(self):
        self.opens += 1
        return self.identity

    def describe(self):
        return self.identity

    @property
    def gain(self):
        return self.starts[-1][1]


def make_engine(tmp_path, steps):
    clock = [100.0]
    device = SteppedDevice(steps)
    rx = LiveReceiver(lambda: device, tmp_path / "status.json", lambda: clock[0])
    rx.tick()
    rx.command({"kind": "heartbeat", "instance": "test-api"})
    return rx, device, clock


def metrics_for(signal, noise, peak=-20.0, clipped=0):
    return {"signal_dbfs": signal, "noise_dbfs": noise, "squelch_open": True,
            "above_noise_db": max(0.0, signal - noise),
            "squelch_level_db": max(0.0, signal - noise), "adc_peak_dbfs": peak,
            "adc_rms_dbfs": peak - 12, "clipped_samples": clipped, "clipped_fraction": 0.0}


def fake_dsp(device, model):
    """A DSP stand-in whose block metrics depend on the gain the device was started with."""

    class Fake:
        cutoff_hz = 4000
        noise_bandwidth_hz = 7305.2

        def __init__(self, **settings):
            pass

        def process(self, raw, squelch, settling=False):
            return b"pcm", model(device.gain)

    return Fake


def run_sweep(rx, clock, raw=b"\0" * BLOCK_BYTES, step=0.1, limit=5000):
    for _ in range(limit):
        if rx.data["gain_sweep"]["state"] != "running":
            return
        clock[0] += step
        rx.process(raw)
    raise AssertionError("gain measurement did not finish")


def raw_block(iq):
    raw = np.empty(len(iq) * 2, dtype=np.uint8)
    raw[::2] = np.clip(np.rint(iq.real + 127.5), 0, 255)
    raw[1::2] = np.clip(np.rint(iq.imag + 127.5), 0, 255)
    return raw.tobytes()


def test_converter_metrics_report_peak_level_and_rail_hits():
    length = BLOCK_BYTES // 2
    t = np.arange(length) / IQ_RATE
    tone = 64 * np.exp(2j * np.pi * 100000 * t)  # half of full scale
    _, metric = AM().process(raw_block(tone), 0)
    assert abs(metric["adc_peak_dbfs"] - 20 * np.log10(64 / 127.5)) < 0.2
    assert abs(metric["adc_rms_dbfs"] - 10 * np.log10(64**2 / 2 / 127.5**2)) < 0.2
    assert metric["clipped_samples"] == 0 and metric["clipped_fraction"] == 0
    _, metric = AM().process(raw_block(160 * np.exp(2j * np.pi * 100000 * t)), 0)
    assert metric["adc_peak_dbfs"] == 0.0 and metric["clipped_samples"] > 10000
    assert abs(metric["clipped_fraction"] - metric["clipped_samples"] / BLOCK_BYTES) < 1e-5
    # A single sample at a rail is counted exactly; the rounded fraction alone could hide it.
    quiet = np.full(BLOCK_BYTES, 127, dtype=np.uint8)
    quiet[5] = 255
    _, metric = NFM().process(quiet.tobytes(), 0)
    assert metric["clipped_samples"] == 1 and metric["adc_peak_dbfs"] == 0.0


@pytest.mark.parametrize("mode", [AM, NFM])
def test_noise_reference_shares_the_channel_level_scale(mode):
    rng = np.random.default_rng(5)
    dsp = mode()
    signal, noise = [], []
    for _ in range(40):
        raw = np.clip(np.rint(rng.normal(127.5, 4, BLOCK_BYTES)), 0, 255).astype(np.uint8)
        _, metric = dsp.process(raw.tobytes(), 0)
        signal.append(power(metric["signal_dbfs"]))
        noise.append(power(metric["noise_dbfs"]))
    # On noise alone the channel level and the adjacent-spectrum reference must agree.
    assert abs(decibels(np.mean(signal) / np.mean(noise))) < 0.4
    assert abs(quantization_floor_dbfs(AM().noise_bandwidth_hz) + 73.1) < 0.2


def test_level_window_averages_power_and_holds_the_worst_converter_reading():
    window = LevelWindow()
    assert window.summary(0) == {}
    window.add(0.0, metrics_for(-30, -60, peak=-2.0, clipped=3), 1000)
    for i in range(1, 40):
        window.add(i * 0.1, metrics_for(-60, -60, peak=-20.0), 1000)
    summary = window.summary(3.9)
    # The loud first block is outside the two-second average but inside the ten-second hold.
    assert summary["signal_dbfs_avg"] == -60.0 and summary["above_noise_db_avg"] == 0.0
    assert summary["adc_peak_hold_dbfs"] == -2.0 and summary["adc_headroom_db"] == 2.0
    assert summary["clipped_hold_samples"] == 3 and summary["converter_state"] == "clipping"
    assert summary["clipped_hold_fraction"] == pytest.approx(3 / 40000)
    later = window.summary(10.5)  # the first block has aged out of the hold
    assert later["clipped_hold_samples"] == 0 and later["adc_peak_hold_dbfs"] == -20.0
    assert later["converter_state"] == "ok"
    window.add(11.0, metrics_for(-40, -60, peak=-4.0), 1000)
    assert window.summary(11.0)["converter_state"] == "close"
    # Averages are of power, not of decibels: one block 20 dB up dominates.
    assert window.summary(11.0)["signal_dbfs_avg"] > -57
    before = len(window.blocks)
    window.add(11.1, {"signal_dbfs": -30.0}, 1000)  # incomplete metrics are ignored
    assert len(window.blocks) == before


def test_gain_measurement_steps_every_gain_then_restores_setting(tmp_path, monkeypatch):
    rx, device, clock = make_engine(tmp_path, R820T_STEPS)

    def model(gain):  # converter floor -70 dBFS, steady signal, rail hits from 43 dB up
        noise = decibels(power(-70) + power(-86 + gain))
        return metrics_for(decibels(power(noise) + power(-65 + gain)), noise,
                           peak=min(0.0, -45 + gain), clipped=40 if gain > 43 else 0)

    monkeypatch.setattr("sdr_radio.live.AM", fake_dsp(device, model))
    rx.command(command(rx, module="aircraft-voice", frequency_hz=119100000, gain_db=19.7,
                       squelch_db=4, duration_seconds=600))
    deadline, epoch = rx.ends_at, rx.data["epoch"]
    # Draft settings sent with the request must be ignored by a measurement.
    rx.command(command(rx, module="aircraft-voice", action="gain_sweep", gain_db=44.5,
                       squelch_db=20, ppm=7, duration_seconds=3600, frequency_hz=124700000))
    record = rx.data["gain_sweep"]
    assert rx.data["state"] == "scanning" and record["state"] == "running"
    assert record["restore_gain_db"] == 19.7 and record["steps"] == 29
    assert rx.data["configured_gain_db"] == 19.7 and rx.data["tuner_agc"] is False
    assert "audio is paused" in rx.data["reason"] and "19.7 dB" in rx.data["reason"]
    delivered = []
    rx.clients.add(type("Client", (), {"full": lambda s: False,
                                       "put_nowait": lambda s, pcm: delivered.append(pcm),
                                       "empty": lambda s: True})())
    run_sweep(rx, clock)
    assert [start[1] for start in device.starts[1:-1]] == R820T_STEPS
    assert all(start[0] == 119100000 and start[2] == 0 for start in device.starts)
    assert device.starts[-1] == (119100000, 19.7, 0)  # original setting restored
    assert rx.gain_db == 19.7 and rx.squelch_db == 4 and rx.ppm == 0
    assert rx.ends_at == deadline and rx.data["duration_seconds"] == 600
    assert rx.data["state"] == "receiving" and rx.data["frequency_hz"] == 119100000
    assert rx.data["tuner_agc"] is False and rx.data["epoch"] > epoch + 29
    assert not [pcm for pcm in delivered if pcm]  # no audio while measuring
    assert record["state"] == "complete" and record["current_gain_db"] is None
    assert [r["gain_db"] for r in record["results"]] == R820T_STEPS
    assert all(r["valid"] and r["blocks"] >= 14 for r in record["results"])
    assert [r["gain_db"] for r in record["results"] if r["clipped_samples"]] == [
        43.4, 43.9, 44.5, 48.0, 49.6]
    advice = record["recommendation"]
    assert advice["basis"] == "signal" and advice["signal"] == "steady"
    assert advice["clipped_from_db"] == 43.4 and advice["clean_steps"] == 24
    # Best clean reading is 21.0 dB at 42.1 dB gain. 22.9 dB gain reads 20.2 dB, within
    # 1 dB of it; 20.7 dB gain reads 19.8 dB and is not.
    assert advice["best_above_noise_db"] == 21.0 and advice["gain_db"] == 22.9
    readings = {r["gain_db"]: r["above_noise_db"] for r in record["results"]}
    assert readings[22.9] == 20.2 and readings[20.7] == 19.8
    assert "Nothing was changed" in rx.data["reason"]
    # The published observation stays inside the API reader's size limit and validates.
    for _ in range(3):
        clock[0] += 0.2
        rx.process(b"\0" * BLOCK_BYTES)
    rx.publish()
    assert (tmp_path / "status.json").stat().st_size < 48000
    observed = receiver_status(tmp_path / "status.json", None)
    assert observed["gain_sweep"]["recommendation"]["gain_db"] == 22.9
    assert observed["metrics"]["converter_state"] == "ok"


def test_gain_measurement_from_automatic_gain_returns_to_automatic(tmp_path, monkeypatch):
    rx, device, clock = make_engine(tmp_path, [0.0, 20.7, 49.6])
    monkeypatch.setattr("sdr_radio.live.NFM", fake_dsp(device, lambda g: metrics_for(-60, -60)))
    rx.command(command(rx, module="marine-weather", frequency_hz=162450000, squelch_db=0))
    assert rx.gain_db is None and rx.data["tuner_agc"] is True
    rx.command(command(rx, module="marine-weather", action="gain_sweep"))
    assert rx.data["tuner_agc"] is False and "automatic gain" in rx.data["reason"]
    run_sweep(rx, clock)
    assert device.starts[-1] == (162450000, None, 0) and rx.data["tuner_agc"] is True
    advice = rx.data["gain_sweep"]["recommendation"]
    assert advice["signal"] == "absent" and advice["basis"] == "noise_floor"
    assert advice["noise_rise_reached"] is False and advice["gain_db"] == 49.6


def test_gain_measurement_requires_steady_listening_and_enough_time(tmp_path, monkeypatch):
    rx, device, clock = make_engine(tmp_path, R820T_STEPS)
    monkeypatch.setattr("sdr_radio.live.NFM", fake_dsp(device, lambda g: metrics_for(-60, -60)))
    sweep = dict(action="gain_sweep")
    with pytest.raises(CommandError) as idle:
        rx.command(command(rx, **sweep))
    assert idle.value.status == 409 and rx.data["gain_sweep"] is None
    rx.command(command(rx, action="scan", frequencies=[156800000, 156450000], squelch_db=6))
    with pytest.raises(CommandError):
        rx.command(command(rx, **sweep))  # scanning
    rx.command(command(rx, duration_seconds=60))
    with pytest.raises(CommandError):
        rx.command(command(rx, module="marine-weather", **sweep))  # another section
    with pytest.raises(CommandError) as short:
        rx.command(command(rx, **sweep))  # 60 s is less than a 29-step measurement
    assert short.value.status == 409 and "64 seconds" in short.value.message
    assert sweep_seconds(29) == pytest.approx(63.8)
    assert rx.data["state"] == "receiving" and len(device.starts) == 2  # nothing retuned
    rx.command(command(rx))
    with pytest.raises(CommandError) as other:
        rx.command(command(rx, controller="b" * 64, **sweep))
    assert other.value.status == 409 and rx.data["gain_sweep"] is None
    rx.command(command(rx, **sweep))
    for rejected in ["gain_sweep", "settings", "resume"]:
        with pytest.raises(CommandError) as busy:
            rx.command(command(rx, action=rejected))
        assert busy.value.status == 409
    assert rx.data["gain_sweep"]["state"] == "running"


def test_gain_measurement_is_cancelled_by_stop_tune_timeout_and_api_restart(tmp_path, monkeypatch):
    rx, device, clock = make_engine(tmp_path, R820T_STEPS)
    monkeypatch.setattr("sdr_radio.live.NFM", fake_dsp(device, lambda g: metrics_for(-60, -60)))

    def begin():
        rx.command({"kind": "heartbeat", "instance": "test-api"})
        rx.command(command(rx, gain_db=28.0))
        rx.command(command(rx, action="gain_sweep"))
        for _ in range(60):  # a few steps in
            clock[0] += 0.1
            rx.process(b"\0" * BLOCK_BYTES)
        assert rx.data["gain_sweep"]["state"] == "running"
        assert 2 <= len(rx.data["gain_sweep"]["results"]) < 29

    begin()
    rx.command(command(rx, action="stop", controller="b" * 64))  # anyone may stop
    record = rx.data["gain_sweep"]
    assert record["state"] == "interrupted" and record["recommendation"] is None
    assert rx.data["state"] == "idle" and rx.sweep is None and rx.gain_db == 28.0
    begin()
    rx.command(command(rx, frequency_hz=156450000))  # a new tune uses the operator's gain
    assert rx.data["gain_sweep"]["state"] == "interrupted" and rx.data["state"] == "receiving"
    assert device.starts[-1] == (156450000, 28.0, 0)
    begin()
    rx.command({"kind": "heartbeat", "instance": "restarted-api"})
    assert rx.data["gain_sweep"]["state"] == "interrupted" and rx.data["state"] == "idle"
    begin()
    rx.stop_task("Selected listening duration ended.")
    assert rx.data["gain_sweep"]["state"] == "interrupted" and rx.sweep is None


def step(gain, above, noise, clipped=0, spread=1.0):
    return {"gain_db": gain, "valid": True, "blocks": 60, "above_noise_db": above,
            "noise_dbfs": noise, "signal_dbfs": noise + above, "level_spread_db": spread,
            "adc_peak_dbfs": -20.0, "adc_rms_dbfs": -32.0, "clipped_samples": clipped,
            "clipped_fraction": clipped / 1e6}


def test_recommendation_uses_a_steady_signal_and_never_a_clipped_step():
    results = [step(0, 0.2, -72), step(10, 6.0, -71), step(20, 14.0, -66), step(30, 17.2, -57),
               step(40, 17.9, -47), step(45, 21.0, -40, clipped=900), step(50, 9.0, -30, clipped=9000)]
    advice = recommend_gain(results, 7305)
    assert advice == {
        "basis": "signal", "gain_db": 30, "signal": "steady", "best_above_noise_db": 17.9,
        "converter_floor_dbfs": -72.0, "noise_rise_db": 15.0, "noise_rise_reached": False,
        "clipped_from_db": 45, "clean_steps": 5}
    # A reading that only looks best because the converter clipped must not win.
    assert recommend_gain(results[:5] + [step(45, 30.0, -40, clipped=1)], 7305)["gain_db"] == 30


def test_recommendation_falls_back_to_the_noise_floor_for_intermittent_or_absent_signals():
    quiet = [step(0, 0.1, -72.5), step(10, 0.0, -71.8), step(20, 0.3, -66.0),
             step(30, 0.2, -57.0), step(40, 0.1, -47.0)]
    advice = recommend_gain(quiet, 7305)
    assert advice["signal"] == "absent" and advice["basis"] == "noise_floor"
    assert advice["gain_db"] == 30 and advice["noise_rise_db"] == 15.5
    assert advice["noise_rise_reached"] and advice["best_above_noise_db"] is None
    # A tower call that covers two steps is not a gain effect.
    call = [dict(r) for r in quiet]
    call[1].update(above_noise_db=27.0)
    call[2].update(above_noise_db=26.0)
    assert recommend_gain(call, 7305)["signal"] == "intermittent"
    assert recommend_gain(call, 7305)["gain_db"] == 30
    # A call that starts or ends inside one step shows as a wide spread within it.
    partial = [dict(r) for r in quiet]
    partial[3].update(above_noise_db=12.0, level_spread_db=24.0)
    assert recommend_gain(partial, 7305)["signal"] == "intermittent"
    # A signal that appears steadily and then vanishes at higher gain is not steady either.
    gone = [dict(r) for r in quiet]
    gone[2].update(above_noise_db=6.0)
    assert recommend_gain(gone, 7305)["signal"] == "intermittent"
    # The ideal converter floor bounds an implausibly low measured floor.
    low = [step(0, 0.0, -90.0), step(20, 0.0, -66.0), step(40, 0.0, -50.0)]
    assert recommend_gain(low, 7305)["converter_floor_dbfs"] == pytest.approx(-73.15, abs=0.06)
    assert recommend_gain(low, 7305)["gain_db"] == 40


def test_recommendation_without_a_clean_or_valid_step_suggests_nothing():
    clipped = [step(0, 3.0, -40, clipped=5), step(20, 3.0, -30, clipped=50)]
    advice = recommend_gain(clipped, 7305)
    assert advice["basis"] == "none" and advice["gain_db"] is None
    assert advice["clipped_from_db"] == 0 and advice["clean_steps"] == 0
    assert recommend_gain([summarize_step(10.0, [])], 7305)["basis"] == "none"
    assert summarize_step(10.0, []) == {"gain_db": 10.0, "blocks": 0, "valid": False}


def front_end(rng, gain_db, carrier):
    """Synthetic front end: external noise and signals scale with gain; the converter adds
    its own noise, quantizes to 8 bits and clips. All amplitudes are in converter codes."""
    length = BLOCK_BYTES // 2
    t = np.arange(length) / IQ_RATE
    g = 10 ** (gain_db / 20)
    external = 0.0963 * (rng.normal(size=length) + 1j * rng.normal(size=length))
    wanted = carrier * np.exp(2j * np.pi * (-IQ_RATE / 4) * t)
    strong_neighbour = 1.0 * np.exp(2j * np.pi * (-IQ_RATE / 4 + 200000) * t)
    converter = 0.5 * (rng.normal(size=length) + 1j * rng.normal(size=length))
    return raw_block(g * (external + wanted + strong_neighbour) + converter)


@pytest.mark.parametrize("carrier,basis,expected", [(0.0939, "signal", 24.0),
                                                   (0.0, "noise_floor", 30.0)])
def test_synthetic_replay_finds_the_gain_known_in_advance(tmp_path, carrier, basis, expected):
    """Real AM DSP on a modelled front end whose answer follows from its parameters.

    Per sample the converter's own noise is 0.5 code of dither plus quantizing, 0.333
    code squared; the external noise is 0.0963 code at 0 dB gain, so the two are equal
    at 15.6 dB gain and external noise is 7 times the converter's at 24 dB. The
    neighbour reaches the rails from 42 dB. With the carrier 100 times the external
    noise in the 7.3 kHz channel, the reading is 18.1 dB at 18 dB gain, 19.5 dB at
    24 dB and 20.0 dB at 36 dB: 24 dB is the lowest gain within 1 dB of the best.
    With no carrier the noise floor is 8.9 dB above the converter's at 24 dB and
    14.6 dB at 30 dB: 30 dB is the lowest gain with a 10 dB rise.
    """
    steps = [0.0, 6.0, 12.0, 18.0, 24.0, 30.0, 36.0, 42.0, 48.0]
    rx, device, clock = make_engine(tmp_path, steps)
    rng = np.random.default_rng(31)
    rx.command(command(rx, module="aircraft-voice", frequency_hz=132650000, gain_db=12.0,
                       squelch_db=0))
    rx.command(command(rx, module="aircraft-voice", action="gain_sweep"))
    for _ in range(2000):
        if rx.data["gain_sweep"]["state"] != "running":
            break
        clock[0] += 0.06
        rx.process(front_end(rng, device.gain, carrier))
    record = rx.data["gain_sweep"]
    assert record["state"] == "complete" and device.starts[-1][1] == 12.0
    results = {r["gain_db"]: r for r in record["results"]}
    assert [g for g, r in results.items() if r["clipped_samples"]] == [42.0, 48.0]
    advice = record["recommendation"]
    assert advice["basis"] == basis and advice["gain_db"] == expected
    assert advice["clipped_from_db"] == 42.0
    assert abs(advice["converter_floor_dbfs"] + 67.1) < 0.6  # 0.5-code noise plus quantizing
    if carrier:
        assert advice["signal"] == "steady"
        for gain, reading in [(18.0, 18.1), (24.0, 19.5), (36.0, 20.0)]:
            assert abs(results[gain]["above_noise_db"] - reading) < 0.45
    else:
        assert advice["signal"] == "absent"
        assert abs(results[24.0]["noise_dbfs"] - results[0.0]["noise_dbfs"] - 8.9) < 0.5
        assert abs(results[30.0]["noise_dbfs"] - results[0.0]["noise_dbfs"] - 14.5) < 0.5
    # The live metrics feeding the page readout come from the same blocks.
    rx.process(front_end(rng, 12.0, carrier))
    clock[0] += 0.5
    rx.process(front_end(rng, 12.0, carrier))
    snapshot = json.loads(json.dumps(rx.snapshot()))
    assert snapshot["metrics"]["converter_state"] == "ok"
    assert snapshot["metrics"]["adc_headroom_db"] > 6 and snapshot["gain_sweep"]["results"]
