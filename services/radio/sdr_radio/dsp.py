"""Streaming NFM/AM: native polyphase FIR, demodulation and voice filters.

1536 ksample/s complex IQ -> 48 ksample/s discriminator -> 24 ksample/s mono.
All levels are relative digital levels, never calibrated field strength.
"""

import numpy as np
from scipy import signal, special

IQ_RATE = 1536000
AUDIO_RATE = 24000
BLOCK_BYTES = 65536
SPECTRUM_SIZE = 2048
# Marine VHF and weather transmitters pre-emphasise voice by 6 dB per octave.
# A 750 microsecond one-pole stage (corner 212 Hz) reverses it across 300-3000 Hz.
DEEMPHASIS_SECONDS = 750e-6


class Squelch:
    """Noise-referenced gate with smoothing, hysteresis and a hang time.

    It is fed one reading per block: the channel's power over the noise reference,
    both measured on the same samples, so a broadband burst moves neither.
    """

    SMOOTHING = 0.2  # per 21 ms block: about 100 ms
    STEP_DB = 3.0  # a block this far from the smoothed reading is a real change
    HYSTERESIS_DB = 1.5  # the gate closes this far below its opening threshold
    HANG_SECONDS = 0.4  # and stays open this long after the signal drops

    def __init__(self):
        self.reset()

    def reset(self):
        self.ratio = None
        self.open = False
        self.keep_until = 0.0
        self.time = 0.0

    def step(self, ratio, threshold_db, seconds):
        """Take one block's power ratio; return (open, smoothed level in dB)."""
        self.time += seconds
        ratio = max(float(ratio), 1e-6)
        if self.ratio is None or abs(10 * np.log10(ratio / self.ratio)) >= self.STEP_DB:
            self.ratio = ratio  # follow a clear change at once, in either direction
        else:
            self.ratio += self.SMOOTHING * (ratio - self.ratio)
        level = float(10 * np.log10(self.ratio))
        if threshold_db <= 0:
            return True, level
        # Low thresholds keep a closing level above the noise itself.
        close_db = max(threshold_db - self.HYSTERESIS_DB, threshold_db / 2)
        if level >= threshold_db:
            self.open, self.keep_until = True, self.time + self.HANG_SECONDS
        elif self.open and level >= close_db:
            self.keep_until = self.time + self.HANG_SECONDS
        elif self.time >= self.keep_until:
            self.open = False
        return self.open, level


class FineSpectrum:
    """Independent wide-IQ display analysis; never changes demodulation/audio."""

    def __init__(self):
        self.previous = None
        self.frames = 0
        self.window = np.hanning(65536)
        frequency = np.fft.fftshift(np.fft.fftfreq(65536, 1 / IQ_RATE))
        self.mask = abs(frequency) <= 24000
        self.power = None
        self.observation = {}

    def process(self, iq):
        self.frames += 1
        if self.previous is not None and self.frames % 4 == 0:
            joined = np.concatenate((self.previous, iq))
            fft = np.fft.fftshift(np.fft.fft(joined * self.window))
            power = (abs(fft[self.mask]) / self.window.sum()) ** 2
            self.power = power if self.power is None else .9 * self.power + .1 * power
            self.observation = {
                "fine_spectrum_dbfs": np.round(10 * np.log10(self.power + 1e-15), 1).tolist(),
                "fine_spectrum_start_offset_hz": -24000,
                "fine_spectrum_step_hz": IQ_RATE / len(self.window),
                "fine_spectrum_sequence": self.frames,
            }
        self.previous = iq
        return self.observation


class Decimator:
    def __init__(self, taps, factor, dtype):
        self.taps, self.factor = taps, factor
        self.history = np.zeros(len(taps) - 1, dtype=dtype)
        assert len(self.history) % factor == 0

    def process(self, values):
        assert len(values) % self.factor == 0
        joined = np.concatenate((self.history, values))
        filtered = signal.upfirdn(self.taps, joined, down=self.factor)
        start = len(self.history) // self.factor
        self.history = joined[-len(self.history) :].copy()
        return filtered[start : start + len(values) // self.factor]


class NFM:
    def __init__(self, mode="NFM", deemphasis=False):
        if mode not in {"NFM", "AM"}:
            raise ValueError("Unsupported voice mode")
        self.mode = mode
        self.deemphasis = None
        if deemphasis and mode == "NFM":
            # One-pole low-pass at the 48 kHz discriminator rate, with its gain set
            # to one at 1 kHz so mid-voice loudness is the same with it on or off.
            pole = float(np.exp(-1 / (48000 * DEEMPHASIS_SECONDS)))
            b, a = np.array([1 - pole]), np.array([1, -pole])
            _, response = signal.freqz(b, a, worN=[1000], fs=48000)
            self.deemphasis = (b / abs(response[0]), a)
            self.deemphasis_state = np.zeros(1)
        self.cutoff_hz = 4000 if mode == "AM" else 8000
        # AM's narrower transition needs more taps to retain the voice band.
        taps = 2049 if mode == "AM" else 1025
        self.channel = Decimator(
            signal.firwin(taps, self.cutoff_hz, fs=IQ_RATE, window=("kaiser", 7)), 32, np.complex64
        )
        self.audio = Decimator(signal.firwin(65, 4000, fs=48000), 2, np.float64)
        self.voice = signal.butter(4, [250, 3400], btype="bandpass", fs=48000, output="sos")
        self.voice_state = np.zeros((len(self.voice), 2))
        self.previous = 1 + 0j
        self.gain = 1.0
        self.gate = 0.0
        self.squelch = Squelch()
        self.window = np.hanning(SPECTRUM_SIZE)
        freq = np.fft.fftshift(np.fft.fftfreq(SPECTRUM_SIZE, 1 / IQ_RATE))
        self.in_channel = abs(freq) <= self.cutoff_hz
        self.reference = (abs(freq) >= 24000) & (abs(freq) <= 60000)
        self.display = (freq >= -96000) & (freq <= 96000)
        self.median_to_mean = {}
        # The reference noise is measured per FFT bin. Scale it to the channel
        # filter's noise bandwidth so it shares a scale with the channel level.
        taps = self.channel.taps
        self.noise_bandwidth_hz = IQ_RATE * float(np.sum(taps**2)) / float(np.sum(taps)) ** 2
        bin_bandwidth_hz = IQ_RATE * float(np.sum(self.window**2)) / float(self.window.sum()) ** 2
        self.noise_scale = self.noise_bandwidth_hz / bin_bandwidth_hz
        self.fine_spectrum = FineSpectrum()

    def process(self, raw, squelch_db=0, settling=False):
        """Demodulate one block. `settling` marks blocks taken just after a retune."""
        data = np.frombuffer(raw, dtype=np.uint8).astype(np.float32)
        # Converter view of everything the dongle hears, before any filtering.
        clipped_samples = int(np.count_nonzero((data <= 1) | (data >= 254)))
        clipped = clipped_samples / len(data)
        centered = data - 127.5
        adc_peak = float(np.abs(centered).max()) / 127.5
        adc_power = float(np.mean(centered**2)) / 127.5**2
        iq = (data[::2] - 127.5 + 1j * (data[1::2] - 127.5)) / 128
        # Hardware center is target + Fs/4; translate target back to DC.
        iq = iq * np.tile(np.array([1, 1j, -1, -1j], np.complex64), len(iq) // 4)
        fine = self.fine_spectrum.process(iq)
        # Consecutive 1.3 ms spectra cover the whole block. Their average feeds the
        # level readings and the squelch; the newest alone stays the display snapshot.
        count = len(iq) // SPECTRUM_SIZE
        segments = iq[len(iq) - count * SPECTRUM_SIZE :].reshape(count, SPECTRUM_SIZE)
        spectra = abs(np.fft.fft(segments * self.window, axis=1)) ** 2 / self.window.sum() ** 2
        spectra = np.fft.fftshift(spectra, axes=1)
        power, average = spectra[-1], spectra.mean(axis=0)
        if count not in self.median_to_mean:
            # Median over mean of an average of `count` exponential spectra.
            self.median_to_mean[count] = float(special.gammaincinv(count, 0.5)) / count
        signal_power = float(np.mean(average[self.in_channel]))
        noise_power = float(np.median(average[self.reference])) / self.median_to_mean[count]
        ratio = (signal_power + 1e-15) / (noise_power + 1e-15)
        above_noise = max(0.0, float(10 * np.log10(ratio)))
        channel = self.channel.process(iq)
        level = float(10 * np.log10(np.mean(abs(channel) ** 2) + 1e-15))
        # Kept for the optional channel recorder; nothing in this class reads it back.
        self.last_channel, self.last_ratio = channel, ratio
        audio, opened, squelch_level = self.audio_from_channel(
            channel, ratio, squelch_db, settling, len(iq) / IQ_RATE
        )
        bins = power[self.display][::2]
        return (audio * 32767).astype("<i2").tobytes(), {
            **fine,
            "signal_dbfs": round(level, 1),
            "above_noise_db": round(above_noise, 1),
            "squelch_level_db": round(max(0.0, squelch_level), 1),
            "squelch_open": opened,
            "noise_dbfs": round(float(10 * np.log10(noise_power * self.noise_scale + 1e-15)), 1),
            "clipped_fraction": round(clipped, 5),
            "clipped_samples": clipped_samples,
            "adc_peak_dbfs": round(float(20 * np.log10(max(adc_peak, 1e-6))), 1),
            "adc_rms_dbfs": round(float(10 * np.log10(adc_power + 1e-15)), 1),
            "audio_peak_dbfs": round(float(20 * np.log10(max(abs(audio).max(), 1e-6))), 1),
            "spectrum_dbfs": np.round(10 * np.log10(bins + 1e-15), 1).tolist(),
            "spectrum_start_offset_hz": -96000,
            "spectrum_step_hz": 1500,
        }


    def audio_from_channel(self, channel, ratio, squelch_db=0, settling=False, seconds=None):
        """Demodulate one block of 48 kHz channel samples to gated, leveled audio.

        `ratio` is the block's channel power over the noise reference, which needs
        the wide capture and so is supplied by the caller. A saved channel recording
        replayed through this method takes the same path as live reception.
        """
        if seconds is None:
            seconds = len(channel) / 48000
        above_noise = max(0.0, float(10 * np.log10(ratio)))
        if self.mode == "AM":
            envelope = abs(channel)
            # Normalize modulation to the local carrier, with a floor for weak/no signal.
            # Voice filtering removes DC; output gain/limiting is shared with NFM.
            demod = envelope / max(float(np.mean(envelope)), 0.005) - 1.0
        else:
            previous = np.concatenate(([self.previous], channel[:-1]))
            demod = np.angle(channel * np.conjugate(previous)) * (48000 / (2 * np.pi * 5000))
            self.previous = channel[-1]
            if self.deemphasis:
                demod, self.deemphasis_state = signal.lfilter(
                    *self.deemphasis, demod, zi=self.deemphasis_state
                )
        voice, self.voice_state = signal.sosfilt(self.voice, demod, zi=self.voice_state)
        audio = self.audio.process(voice)
        rms = float(np.sqrt(np.mean(audio**2) + 1e-12))
        target = min(6.0, 0.16 / max(rms, 0.025))
        self.gain += (target - self.gain) * (0.3 if target < self.gain else 0.025)
        if settling:
            # A retune transient must neither open the gate nor start its hang time.
            self.squelch.reset()
            opened, squelch_level = squelch_db == 0, above_noise
        else:
            opened, squelch_level = self.squelch.step(ratio, squelch_db, seconds)
        gate = np.linspace(self.gate, float(opened), min(240, len(audio)))
        audio[: len(gate)] *= gate
        audio[len(gate) :] *= float(opened)
        self.gate = float(opened)
        return np.clip(audio * self.gain, -0.90, 0.90), opened, squelch_level

class AM(NFM):
    """8 kHz total RF bandwidth, envelope detection and 250–3400 Hz voice audio."""

    def __init__(self):
        super().__init__(mode="AM")
