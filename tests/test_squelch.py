"""Squelch detector: whole-block reading, smoothing, hysteresis and hang time.

Synthetic 8-bit IQ only. Noise is 4 converter codes per component; a carrier of
`a` codes at the tuned frequency reads about 10*log10(1 + 5.82*a*a) dB above
noise in the AM channel. Nothing here opens a receiver.
"""

import numpy as np
import pytest

from sdr_radio.dsp import AM, BLOCK_BYTES, IQ_RATE, NFM, Squelch
from test_gain_sweep import R820T_STEPS, make_engine, raw_block
from test_vhf import command

BLOCK_SECONDS = BLOCK_BYTES / 2 / IQ_RATE
SHIFT = np.tile(np.array([1, 1j, -1, -1j], np.complex64), BLOCK_BYTES // 8)


class Source:
    """Seeded noise with an optional carrier on the tuned frequency."""

    def __init__(self, seed):
        self.rng = np.random.default_rng(seed)
        self.sample = 0

    def block(self, carrier=0.0):
        count = BLOCK_BYTES // 2
        iq = 4.0 * (self.rng.standard_normal(count) + 1j * self.rng.standard_normal(count))
        if carrier:
            t = (self.sample + np.arange(count)) / IQ_RATE
            iq = iq + carrier * np.exp(2j * np.pi * (-IQ_RATE / 4 + 150) * t)
        self.sample += count
        return raw_block(iq)


def single_snapshot_reading(raw, cutoff_hz):
    """The reading this detector replaced: one 1.3 ms spectrum at the end of a block."""
    data = np.frombuffer(raw, dtype=np.uint8).astype(np.float32)
    iq = (data[::2] - 127.5 + 1j * (data[1::2] - 127.5)) / 128 * SHIFT
    power = abs(np.fft.fftshift(np.fft.fft(iq[-2048:] * np.hanning(2048)))) ** 2
    freq = np.fft.fftshift(np.fft.fftfreq(2048, 1 / IQ_RATE))
    noise = np.median(power[(abs(freq) >= 24000) & (abs(freq) <= 60000)]) / np.log(2)
    return 10 * np.log10(np.mean(power[abs(freq) <= cutoff_hz]) / noise)


def feed(gate, level_db, threshold, blocks):
    return [gate.step(10 ** (level_db / 10), threshold, BLOCK_SECONDS)[0] for _ in range(blocks)]


def test_gate_opens_holds_with_hysteresis_and_closes_after_the_hang_time():
    gate = Squelch()
    assert not any(feed(gate, 0.0, 6, 50))
    assert feed(gate, 5.9, 6, 50)[-1] is False  # just under the threshold never opens
    assert feed(gate, 0.0, 6, 30)[-1] is False
    assert feed(gate, 6.5, 6, 1) == [True]  # a clear step opens on its first block
    assert all(feed(gate, 4.6, 6, 200))  # 1.4 dB under the threshold keeps it open
    # A small drop below the 4.5 dB closing level is smoothed in over a few blocks,
    # then the gate stays open for the 0.4 s hang time and closes.
    after = feed(gate, 4.4, 6, 40)
    assert all(after[:18]) and not after[-1] and after.index(False) < 26
    assert not any(feed(gate, 4.6, 6, 50))  # the closing level does not reopen it
    assert feed(gate, 30.0, 6, 1) == [True]
    after = feed(gate, 0.0, 6, 30)  # a strong signal that ends adds no extra tail
    assert after[:18] == [True] * 18 and not any(after[18:])


def test_gate_at_zero_is_always_open_and_low_thresholds_still_close():
    gate = Squelch()
    assert all(feed(gate, -3.0, 0, 20))
    # At 1 dB the closing level is 0.5 dB, above the noise's own 0 dB.
    assert feed(gate, 1.3, 1, 1) == [True]
    assert all(feed(gate, 0.6, 1, 60))
    after = feed(gate, 0.0, 1, 30)
    assert after[:18] == [True] * 18 and not any(after[18:])
    gate.reset()
    assert gate.ratio is None and not gate.open and gate.time == 0


def test_smoothing_steadies_a_reading_that_hovers_at_the_threshold():
    rng = np.random.default_rng(11)
    gate = Squelch()
    states = [gate.step(10 ** (rng.uniform(2.2, 4.0) / 10), 3, BLOCK_SECONDS)[0] for _ in range(600)]
    first = states.index(True)
    assert first < 30 and all(states[first:])  # single blocks dip below 3 dB; the gate holds


@pytest.mark.parametrize("mode", [AM, NFM])
def test_noise_alone_never_opens_a_three_decibel_gate(mode):
    source, dsp = Source(21), mode()
    opened, levels, previous = 0, [], []
    for _ in range(400):  # 8.5 seconds
        raw = source.block()
        pcm, metric = dsp.process(raw, 3)
        opened += metric["squelch_open"]
        levels.append(metric["squelch_level_db"])
        previous.append(single_snapshot_reading(raw, dsp.cutoff_hz))
        assert not np.any(np.frombuffer(pcm, dtype="<i2"))
    assert opened == 0 and max(levels) < 1.5
    if mode is AM:
        # The single-snapshot reading crossed 3 dB repeatedly on the same samples.
        assert sum(reading >= 3 for reading in previous) >= 5


@pytest.mark.parametrize("carrier,threshold", [(0.45, 3), (0.75, 6)])
def test_a_weak_steady_carrier_is_not_chopped(carrier, threshold):
    source, dsp = Source(22), AM()
    states, previous = [], []
    for _ in range(300):
        raw = source.block(carrier)
        states.append(dsp.process(raw, threshold)[1]["squelch_open"])
        previous.append(single_snapshot_reading(raw, dsp.cutoff_hz))
    first = states.index(True)
    assert first < 5 and all(states[first:])
    # The single-snapshot reading fell below the threshold on a share of the same blocks.
    assert np.mean(np.array(previous) < threshold) > 0.1


def test_gate_opens_on_the_first_block_of_a_carrier_and_hangs_after_it_ends():
    source, dsp = Source(23), AM()
    assert not any(dsp.process(source.block(), 6)[1]["squelch_open"] for _ in range(30))
    assert dsp.process(source.block(1.25), 6)[1]["squelch_open"]  # about 10 dB above noise
    assert all(dsp.process(source.block(1.25), 6)[1]["squelch_open"] for _ in range(40))
    tail = [dsp.process(source.block(), 6) for _ in range(30)]
    states = [metric["squelch_open"] for _, metric in tail]
    assert states[:18] == [True] * 18 and not any(states[18:])
    assert np.any(np.frombuffer(tail[5][0], dtype="<i2"))  # the short noise tail is audible
    assert not np.any(np.frombuffer(tail[20][0], dtype="<i2"))  # then silence


def test_blocks_taken_while_settling_cannot_open_the_gate():
    source, dsp = Source(24), NFM()
    for _ in range(5):
        _, metric = dsp.process(source.block(40.0), 6, settling=True)
        assert not metric["squelch_open"] and metric["above_noise_db"] > 20
    _, metric = dsp.process(source.block(), 6)
    assert not metric["squelch_open"]  # no hang time is left over from the transient
    assert dsp.process(source.block(40.0), 0, settling=True)[1]["squelch_open"]  # 0 stays open


def test_scan_does_not_hold_on_a_retune_transient(tmp_path):
    rx, device, clock = make_engine(tmp_path, R820T_STEPS)
    source = Source(25)
    rx.command(command(rx, action="scan", frequencies=[156800000, 156450000], squelch_db=6))
    for _ in range(5):  # a burst while the tuner settles
        clock[0] += 0.02
        rx.process(source.block(40.0))
    for _ in range(12):
        clock[0] += BLOCK_SECONDS
        rx.process(source.block())
        assert rx.data["state"] == "scanning" and rx.scan["phase"] != "holding"
    assert not rx.history
    # A carrier that is really there still holds the scan.
    clock[0] += BLOCK_SECONDS
    rx.process(source.block(4.0))
    assert rx.data["state"] == "holding"


def test_activity_history_ignores_noise_and_logs_a_signal(tmp_path):
    rx, device, clock = make_engine(tmp_path, R820T_STEPS)
    source = Source(26)
    rx.command(command(rx, module="aircraft-voice", frequency_hz=119100000, squelch_db=0))
    clock[0] += 0.2
    for _ in range(150):  # 3.2 seconds of noise with the squelch at 0
        clock[0] += BLOCK_SECONDS
        rx.process(source.block())
    assert not rx.history and rx.data["metrics"]["squelch_open"]
    for _ in range(60):
        clock[0] += BLOCK_SECONDS
        rx.process(source.block(1.25))
    assert len(rx.history) >= 1 and all(entry["above_noise_db"] >= 3 for entry in rx.history)
