"""FM de-emphasis: audio response, hiss reduction and the Off-by-default setting.

Synthetic FM only. Tones are sent with equal deviation, that is without the
transmitter's pre-emphasis, so the stage's own response is what is measured.
Level ratios are taken inside one signal because the audio leveler scales the
whole signal. Nothing here opens a receiver.
"""

import numpy as np
import pytest
from scipy import signal

from sdr_radio.dsp import AM, BLOCK_BYTES, IQ_RATE, NFM
from sdr_radio.live import CommandError
from test_gain_sweep import R820T_STEPS, make_engine, raw_block
from test_vhf import command

BLOCK = BLOCK_BYTES // 2


def fm_audio(dsp, tones, carrier, noise, blocks=48, seed=7):
    """Demodulated audio for an FM carrier carrying (frequency, deviation) tones."""
    rng = np.random.default_rng(seed)
    t = np.arange(BLOCK * blocks) / IQ_RATE
    phase = 2 * np.pi * (-IQ_RATE / 4) * t
    for frequency, deviation in tones:
        phase = phase + deviation / frequency * np.sin(2 * np.pi * frequency * t)
    iq = carrier * np.exp(1j * phase)
    if noise:
        iq = iq + noise * (rng.standard_normal(len(t)) + 1j * rng.standard_normal(len(t)))
    pcm = [np.frombuffer(dsp.process(raw_block(part), 0)[0], dtype="<i2")
           for part in np.split(iq, blocks)]
    return np.concatenate(pcm[10:]).astype(float) / 32767  # after the filters settle


def tone_levels(audio, frequencies):
    freq, psd = signal.periodogram(audio, 24000, window="hann")
    levels = [10 * np.log10(psd[abs(freq - f) <= 12].sum()) for f in frequencies]
    return np.array(levels), freq, psd


def test_deemphasis_falls_six_decibels_per_octave_around_one_kilohertz():
    tones = [(300, 900), (1000, 900), (3000, 900)]
    frequencies = [f for f, _ in tones]
    flat, _, _ = tone_levels(fm_audio(NFM(), tones, 45, 0), frequencies)
    shaped, _, _ = tone_levels(fm_audio(NFM(deemphasis=True), tones, 45, 0), frequencies)
    change = (shaped - shaped[1]) - (flat - flat[1])  # relative to 1 kHz in each
    # A one-pole 750 microsecond stage: +8.9 dB at 300 Hz and -9.4 dB at 3 kHz
    # (an ideal 6 dB per octave would give +10.5 and -9.5).
    assert change[0] == pytest.approx(8.9, abs=0.6)
    assert change[2] == pytest.approx(-9.4, abs=0.6)


def test_deemphasis_keeps_the_one_kilohertz_level():
    dsp = NFM(deemphasis=True)
    b, a = dsp.deemphasis
    _, response = signal.freqz(b, a, worN=[212, 1000], fs=48000)
    assert abs(response[1]) == pytest.approx(1.0, abs=1e-6)
    assert 20 * np.log10(abs(response[0]) / abs(signal.freqz(b, a, worN=[1], fs=48000)[1][0])) == (
        pytest.approx(-3.0, abs=0.1)  # the corner is at 212 Hz
    )


def test_deemphasis_lowers_hiss_for_the_same_tone_level():
    def tone_to_noise(dsp):
        audio = fm_audio(dsp, [(1000, 3000)], 6, 4, blocks=64)
        levels, freq, psd = tone_levels(audio, [1000])
        band = (freq >= 300) & (freq <= 3400) & (abs(freq - 1000) > 12)
        harmonics = (abs(freq - 2000) <= 12) | (abs(freq - 3000) <= 12)
        return levels[0] - 10 * np.log10(psd[band & ~harmonics].sum())

    off, on = tone_to_noise(NFM()), tone_to_noise(NFM(deemphasis=True))
    assert on - off > 4.0


def test_deemphasis_is_off_by_default_and_never_applies_to_am():
    assert NFM().deemphasis is None
    assert NFM("AM", deemphasis=True).deemphasis is None and AM().deemphasis is None
    assert NFM(deemphasis=True).deemphasis is not None


def test_receiver_applies_deemphasis_only_when_asked_and_keeps_it(tmp_path):
    rx, device, clock = make_engine(tmp_path, R820T_STEPS)
    rx.command(command(rx, frequency_hz=156800000, gain_db=19.7))
    assert rx.data["deemphasis"] is False and rx.dsp.deemphasis is None
    deadline = rx.ends_at
    rx.command(command(rx, action="settings", deemphasis=True))
    assert rx.data["deemphasis"] is True and rx.dsp.deemphasis is not None
    assert rx.ends_at == deadline and rx.gain_db == 19.7
    rx.command(command(rx, frequency_hz=156450000))  # a request without the field keeps it
    assert rx.data["deemphasis"] is True
    for invalid in ("on", 1, 0.0):
        with pytest.raises(CommandError) as error:
            rx.command(command(rx, action="settings", deemphasis=invalid))
        assert error.value.status == 422
    assert rx.data["deemphasis"] is True
    # A gain measurement ignores drafts, this one included.
    rx.command(command(rx, action="gain_sweep", deemphasis=False))
    assert rx.deemphasis is True
    rx.command(command(rx, action="stop"))
    # Aircraft AM never uses it; the receiver-wide choice stays for the next FM task.
    rx.command(command(rx, module="aircraft-voice", frequency_hz=119100000))
    assert rx.dsp.deemphasis is None and rx.data["deemphasis"] is True
    rx.command(command(rx, module="marine-weather", frequency_hz=162550000))
    assert rx.data["deemphasis"] is True
    rx.command(command(rx, action="settings", module="marine-weather", deemphasis=False))
    assert rx.data["deemphasis"] is False and rx.dsp.deemphasis is None
