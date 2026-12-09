"""Streaming NFM/AM: native polyphase FIR, demodulation and voice filters.

1536 ksample/s complex IQ -> 48 ksample/s discriminator -> 24 ksample/s mono.
All levels are relative digital levels, never calibrated field strength.
"""

import numpy as np
from scipy import signal

IQ_RATE = 1536000
AUDIO_RATE = 24000
BLOCK_BYTES = 65536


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
    def __init__(self, mode="NFM"):
        if mode not in {"NFM", "AM"}:
            raise ValueError("Unsupported voice mode")
        self.mode = mode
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
        self.window = np.hanning(2048)
        # The reference noise is measured per FFT bin. Scale it to the channel
        # filter's noise bandwidth so it shares a scale with the channel level.
        taps = self.channel.taps
        self.noise_bandwidth_hz = IQ_RATE * float(np.sum(taps**2)) / float(np.sum(taps)) ** 2
        bin_bandwidth_hz = IQ_RATE * float(np.sum(self.window**2)) / float(self.window.sum()) ** 2
        self.noise_scale = self.noise_bandwidth_hz / bin_bandwidth_hz
        self.fine_spectrum = FineSpectrum()

    def process(self, raw, squelch_db=0):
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
        fft = np.fft.fftshift(np.fft.fft(iq[-2048:] * self.window))
        power = abs(fft) ** 2 / self.window.sum() ** 2
        freq = np.fft.fftshift(np.fft.fftfreq(2048, 1 / IQ_RATE))
        signal_power = float(np.mean(power[abs(freq) <= self.cutoff_hz]))
        noise_power = float(np.median(power[(abs(freq) >= 24000) & (abs(freq) <= 60000)])) / np.log(
            2
        )
        above_noise = max(0.0, float(10 * np.log10((signal_power + 1e-15) / (noise_power + 1e-15))))
        channel = self.channel.process(iq)
        level = float(10 * np.log10(np.mean(abs(channel) ** 2) + 1e-15))
        if self.mode == "AM":
            envelope = abs(channel)
            # Normalize modulation to the local carrier, with a floor for weak/no signal.
            # Voice filtering removes DC; output gain/limiting is shared with NFM.
            demod = envelope / max(float(np.mean(envelope)), 0.005) - 1.0
        else:
            previous = np.concatenate(([self.previous], channel[:-1]))
            demod = np.angle(channel * np.conjugate(previous)) * (48000 / (2 * np.pi * 5000))
            self.previous = channel[-1]
        voice, self.voice_state = signal.sosfilt(self.voice, demod, zi=self.voice_state)
        audio = self.audio.process(voice)
        rms = float(np.sqrt(np.mean(audio**2) + 1e-12))
        target = min(6.0, 0.16 / max(rms, 0.025))
        self.gain += (target - self.gain) * (0.3 if target < self.gain else 0.025)
        opened = squelch_db == 0 or above_noise >= squelch_db
        gate = np.linspace(self.gate, float(opened), min(240, len(audio)))
        audio[: len(gate)] *= gate
        audio[len(gate) :] *= float(opened)
        self.gate = float(opened)
        audio = np.clip(audio * self.gain, -0.90, 0.90)
        bins = power[(freq >= -96000) & (freq <= 96000)][::2]
        return (audio * 32767).astype("<i2").tobytes(), {
            **fine,
            "signal_dbfs": round(level, 1),
            "above_noise_db": round(above_noise, 1),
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


class AM(NFM):
    """8 kHz total RF bandwidth, envelope detection and 250–3400 Hz voice audio."""

    def __init__(self):
        super().__init__(mode="AM")
