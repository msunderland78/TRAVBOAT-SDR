"""Explicit channel recordings: look-back, bounds, interruptions and offline replay.

Synthetic data and a fake device only; nothing here opens USB or contacts BOATPI5.
"""

import hashlib
import json
from pathlib import Path
import sys

import numpy as np
import pytest

from sdr_radio.dsp import AM, BLOCK_BYTES, IQ_RATE
from sdr_radio.live import CommandError, LiveReceiver
from sdr_radio.record import BLOCK_SAMPLES, CHANNEL_RATE, LOOKBACK_SECONDS, Recorder
from sdrapp.receiver_status import Observation
from test_gain_sweep import R820T_STEPS, make_engine, raw_block
from test_vhf import StreamingDevice, command

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import replay_recording  # noqa: E402

BLOCK_SECONDS = BLOCK_SAMPLES / CHANNEL_RATE
AIR = dict(module="aircraft-voice", frequency_hz=119100000, squelch_db=3)


class QuickDSP:
    """Stand-in demodulator that hands the recorder a recognisable block."""

    cutoff_hz = 4000
    count = 0

    def process(self, raw, squelch, settling=False):
        QuickDSP.count += 1
        self.last_channel = np.full(BLOCK_SAMPLES, QuickDSP.count, dtype=np.complex64)
        self.last_ratio = 4.0
        return b"pcm", {"signal_dbfs": -40.0, "noise_dbfs": -46.0, "above_noise_db": 6.0,
                        "squelch_level_db": 6.0, "squelch_open": True, "clipped_samples": 0,
                        "adc_peak_dbfs": -20.0}


def listening(tmp_path, **settings):
    rx, device, clock = make_engine(tmp_path, R820T_STEPS)
    rx.command(command(rx, **{**AIR, **settings}))
    clock[0] += 1  # past the retune settle
    return rx, device, clock


def feed(rx, clock, blocks, raw=b"\0" * BLOCK_BYTES):
    for _ in range(blocks):
        clock[0] += BLOCK_SECONDS
        rx.process(raw)


def quick(rx):
    rx.dsp = QuickDSP()
    return rx


def record(rx, **kwargs):
    return rx.command(command(rx, module="aircraft-voice", action="record", **kwargs))


def saved(tmp_path):
    return sorted((tmp_path / "recordings").glob("*.json"))


def test_recording_saves_the_look_back_and_changes_nothing_about_reception(tmp_path):
    rx, device, clock = listening(tmp_path)
    quick(rx)
    feed(rx, clock, 100)
    assert not (tmp_path / "recordings").exists()  # the look-back lives in memory only
    assert rx.snapshot()["recordings"]["lookback_seconds"] == round(100 * BLOCK_SECONDS, 1)
    deadline, epoch, revision, starts = rx.ends_at, rx.data["epoch"], rx.data["revision"], len(device.starts)
    record(rx, record_seconds=5, note="  weak aircraft   on the ground ")
    assert rx.data["revision"] == revision + 1
    assert (rx.ends_at, rx.data["epoch"], len(device.starts)) == (deadline, epoch, starts)
    assert rx.data["state"] == "receiving"
    running = rx.snapshot()["recording"]
    assert running["state"] == "running" and running["seconds_before"] == 2.1
    feed(rx, clock, 233)
    assert rx.snapshot()["recording"]["state"] == "running"
    feed(rx, clock, 2)
    done = rx.snapshot()["recording"]
    assert done["state"] == "saved" and done["seconds_after"] == 5.01
    (sidecar,) = saved(tmp_path)
    meta = json.loads(sidecar.read_text())
    data = sidecar.with_suffix(".cf32").read_bytes()
    assert meta["blocks"] == 335 and len(data) == 335 * BLOCK_SAMPLES * 8 == done["bytes"]
    assert hashlib.sha256(data).hexdigest() == meta["sha256"]
    assert meta["frequency_hz"] == 119100000 and meta["mode"] == "AM" and meta["squelch_db"] == 3
    assert meta["note"] == "weak aircraft on the ground" and meta["end"] == "complete"
    assert meta["sample_rate_hz"] == 48000 and len(meta["per_block"]["ratio"]) == 335
    samples = np.frombuffer(data, dtype="<c8")
    first = samples[0].real
    # Contiguous blocks in order, starting with the oldest block that was held.
    assert np.array_equal(samples[::BLOCK_SAMPLES].real, np.arange(first, first + 335))
    assert not list((tmp_path / "recordings").glob(".*"))
    library = rx.snapshot()["recordings"]
    assert library["count"] == 1 and library["bytes"] == len(data)
    assert library["recent"][0]["note"] == "weak aircraft on the ground"
    assert rx.ends_at == deadline and rx.data["state"] == "receiving"


def test_look_back_is_limited_to_thirty_seconds_and_cleared_by_a_retune(tmp_path):
    rx, device, clock = listening(tmp_path)
    quick(rx)
    feed(rx, clock, 1600)
    assert rx.snapshot()["recordings"]["lookback_seconds"] == LOOKBACK_SECONDS
    rx.command({"kind": "heartbeat", "instance": "test-api"})
    rx.command(command(rx, **{**AIR, "frequency_hz": 132650000}))
    assert rx.snapshot()["recordings"]["lookback_seconds"] == 0
    clock[0] += 1
    quick(rx)
    feed(rx, clock, 10)
    record(rx, record_seconds=5)
    assert rx.snapshot()["recording"]["seconds_before"] == round(10 * BLOCK_SECONDS, 1)


@pytest.mark.parametrize("ending,reason", [
    ("stop", "stopped by operator"), ("settings", "retuned"), ("gain_sweep", "gain measurement"),
    ("timer", "duration ended"), ("record_stop", "Finished early"),
])
def test_every_interruption_keeps_what_was_captured(tmp_path, ending, reason):
    rx, device, clock = listening(tmp_path, duration_seconds=600)
    quick(rx)
    feed(rx, clock, 50)
    record(rx, record_seconds=60)
    feed(rx, clock, 20)
    if ending == "timer":
        clock[0] = rx.ends_at + 1
        rx.stop_task("Selected listening duration ended.")
    else:
        rx.command(command(rx, module="aircraft-voice", action=ending, squelch_db=3))
    last = rx.data["recording"]
    assert last["state"] == ("saved" if ending == "record_stop" else "interrupted")
    assert reason in last["reason"] and last["seconds"] == round(70 * BLOCK_SECONDS, 2)
    (sidecar,) = saved(tmp_path)
    assert json.loads(sidecar.read_text())["blocks"] == 70
    assert rx.recorder.active is None
    if ending == "record_stop":
        assert rx.data["state"] == "receiving" and len(device.starts) == 1


def test_recording_is_refused_outside_single_frequency_aircraft_listening(tmp_path):
    rx, device, clock = make_engine(tmp_path, R820T_STEPS)

    def refused(status, **kwargs):
        with pytest.raises(CommandError) as failure:
            rx.command(command(rx, **{"module": "aircraft-voice", "action": "record", **kwargs}))
        assert failure.value.status == status
        assert rx.recorder.active is None

    refused(409)  # idle
    rx.command(command(rx, module="marine-vhf"))
    refused(422, module="marine-vhf")
    refused(409)  # another section is using the receiver
    rx.command(command(rx, module="aircraft-voice", action="scan", squelch_db=6,
                       frequency_hz=119100000, frequencies=[119100000, 118950000]))
    refused(409)  # scans cannot be recorded
    rx.command(command(rx, **AIR))
    clock[0] += 1
    quick(rx)
    feed(rx, clock, 5)
    refused(409, controller="b" * 64)
    refused(409, controller="b" * 64, takeover=True)  # recording never transfers control
    assert rx.data["owner_client_id"] == "test-browser"
    refused(422, record_seconds=61)
    refused(422, record_seconds=4)
    refused(422, record_seconds=30.0)
    refused(422, note="x" * 121)
    refused(409, action="record_stop")
    record(rx)
    with pytest.raises(CommandError) as failure:
        record(rx)
    assert failure.value.status == 409 and rx.recorder.active
    assert not saved(tmp_path)


def test_storage_is_bounded_and_unfinished_files_are_cleared_at_start(tmp_path):
    directory = tmp_path / "recordings"
    directory.mkdir()
    (directory / ".aircraft-1-x.part").write_bytes(b"left by a power loss")
    recorder = Recorder(directory, max_total_bytes=(LOOKBACK_SECONDS + 5) * CHANNEL_RATE * 8 + 10)
    assert not list(directory.iterdir())
    block = np.ones(BLOCK_SAMPLES, dtype=np.complex64)
    meta = {"task": "aircraft-voice", "frequency_hz": 119100000}
    recorder.add(1000.0, block, {"ratio": 1.0})
    recorder.start(meta, 5)
    recorder.add(1000.1, block, {"ratio": 2.0})
    assert recorder.finish("complete", "test")["state"] == "saved"
    from sdr_radio.record import RecordingError
    with pytest.raises(RecordingError) as failure:
        recorder.start(meta, 5)
    assert failure.value.status == 507 and "full" in failure.value.message
    with pytest.raises(RecordingError) as failure:
        Recorder(directory, min_free_bytes=10**18).start(meta, 5)
    assert failure.value.status == 507
    # A restarted service finds what was saved before.
    again = Recorder(directory)
    assert again.summary()["count"] == 1 and again.summary()["recent"][0]["seconds"] == 0.04
    # A block of the wrong length is never stored.
    assert recorder.add(1001.0, block[:10], {"ratio": 1.0}) is False


def test_status_with_recordings_stays_small_and_is_accepted_by_the_website(tmp_path):
    rx, device, clock = listening(tmp_path)
    quick(rx)
    for _ in range(8):  # pressed within one second: names stay distinct
        feed(rx, clock, 3)
        record(rx, record_seconds=5, note="n" * 120)
        rx.command(command(rx, module="aircraft-voice", action="record_stop"))
    snapshot = rx.snapshot()
    assert snapshot["recordings"]["count"] == 8 and len(snapshot["recordings"]["recent"]) == 6
    assert len(json.dumps(snapshot["recordings"])) < 3000
    observed = Observation.model_validate(snapshot).model_dump()
    assert observed["recordings"]["count"] == 8 and observed["recording"]["state"] == "saved"


def test_a_replayed_recording_gives_the_audio_that_was_heard(tmp_path):
    """Real AM DSP: the saved channel samples reproduce the live audio offline."""
    rx, device, clock = listening(tmp_path, squelch_db=3)
    rng = np.random.default_rng(11)
    reference = AM()  # what a listener heard: the same blocks through the same DSP
    length = BLOCK_BYTES // 2
    heard = []
    record_at, total = 40, 110
    for index in range(total):
        t = (np.arange(length) + index * length) / IQ_RATE
        calling = 30 <= index < 90  # a weak transmission that starts before the button is pressed
        voice = 1 + 0.6 * np.sin(2 * np.pi * 800 * t) + 0.2 * np.sin(2 * np.pi * 1900 * t)
        carrier = (1.2 * voice if calling else 0) * np.exp(2j * np.pi * (-IQ_RATE / 4) * t)
        raw = raw_block(carrier + 2.5 * (rng.normal(size=length) + 1j * rng.normal(size=length)))
        if index == record_at:
            record(rx, record_seconds=5)
        clock[0] += BLOCK_SECONDS
        rx.process(raw)
        heard.append(np.frombuffer(reference.process(raw, 3)[0], dtype="<i2"))
    rx.command(command(rx, module="aircraft-voice", action="record_stop"))
    (sidecar,) = saved(tmp_path)
    meta, samples = replay_recording.load(sidecar)
    assert meta["blocks"] == total and meta["seconds_before"] == round(record_at * BLOCK_SECONDS, 2)
    audio, opened = replay_recording.replay(meta, samples)
    replayed = (audio * 32767).astype("<i2")
    live = np.concatenate(heard)
    assert any(opened) and not all(opened)  # the gate was closed before the call and opened on it
    assert np.abs(live).max() > 3000
    # Saved as 32-bit floats, so the replay may differ from live by rounding only.
    assert np.abs(replayed.astype(int) - live.astype(int)).max() <= 2
    # A different squelch on replay is a different, repeatable result from the same input.
    open_audio, always = replay_recording.replay(meta, samples, squelch_db=0)
    assert all(always) and np.abs(open_audio[:2000]).max() > 0
    # A damaged file is refused rather than replayed.
    target = sidecar.with_suffix(".cf32")
    target.write_bytes(target.read_bytes()[:-8] + b"\0" * 8)
    with pytest.raises(ValueError):
        replay_recording.load(sidecar)


def test_engine_without_a_recordings_directory_starts_and_reports_empty_storage(tmp_path):
    rx = LiveReceiver(lambda: StreamingDevice(), tmp_path / "missing" / "status.json")
    assert rx.snapshot()["recordings"]["count"] == 0 and rx.snapshot()["recording"] is None
