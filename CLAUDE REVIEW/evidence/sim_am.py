"""Offline check of the repo's AM voice chain with synthetic 8-bit IQ.

Read-only use of services/radio/sdr_radio/dsp.py. Nothing here touches the Pi.
Levels are chosen to match the read-only observation taken from BOATPI5:
in-channel noise about -60.5 dBFS at 119.100 MHz / 19.7 dB gain.
"""
import importlib.util
import sys

import numpy as np

spec = importlib.util.spec_from_file_location("dsp", sys.argv[1])
dsp = importlib.util.module_from_spec(spec)
spec.loader.exec_module(dsp)

FS = dsp.IQ_RATE
N = dsp.BLOCK_BYTES // 2          # complex samples per USB block
BLOCK_S = N / FS                  # 21.3 ms
CHAN_BW = 8000.0
rng = np.random.default_rng(7)


def db(x):
    return 10 * np.log10(x + 1e-20)


class Source:
    """Target sits at -Fs/4 in the hardware baseband, as the driver tunes it."""

    def __init__(self, noise_chan_dbfs=-60.5, offset_hz=150.0):
        total = 10 ** (noise_chan_dbfs / 10) * FS / CHAN_BW   # white over full Fs
        self.sigma = np.sqrt(total / 2)
        self.n0 = 0
        self.offset = offset_hz
        self.noise_chan = 10 ** (noise_chan_dbfs / 10)

    def block(self, cnr_db=None, depth=0.5, tone_hz=1000.0, rf_gain_db=0.0, blocker_db=None):
        n = self.n0 + np.arange(N)
        self.n0 += N
        x = self.sigma * (rng.standard_normal(N) + 1j * rng.standard_normal(N))
        if cnr_db is not None:
            amp = np.sqrt(self.noise_chan * 10 ** (cnr_db / 10))
            mod = 1 + depth * np.sin(2 * np.pi * tone_hz * n / FS)
            x = x + amp * mod * np.exp(2j * np.pi * (-FS / 4 + self.offset) * n / FS)
        if blocker_db is not None:      # strong off-channel carrier, +300 kHz from target
            amp = np.sqrt(self.noise_chan * 10 ** (blocker_db / 10))
            x = x + amp * np.exp(2j * np.pi * (-FS / 4 + 300e3) * n / FS)
        x = x * 10 ** (rf_gain_db / 20)
        raw = np.empty(2 * N, np.float64)
        raw[0::2] = x.real * 128 + 127.5
        raw[1::2] = x.imag * 128 + 127.5
        return np.clip(np.round(raw), 0, 255).astype(np.uint8).tobytes()


def run(rx, src, seconds, squelch=0, **kw):
    audio, metrics = [], []
    for _ in range(int(seconds / BLOCK_S)):
        pcm, m = rx.process(src.block(**kw), squelch)
        audio.append(np.frombuffer(pcm, "<i2").astype(np.float64) / 32767)
        metrics.append(m)
    return np.concatenate(audio), metrics


def tone_snr(audio, tone_hz=1000.0, rate=24000):
    w = np.hanning(len(audio))
    p = np.abs(np.fft.rfft(audio * w)) ** 2
    f = np.fft.rfftfreq(len(audio), 1 / rate)
    tone = p[np.abs(f - tone_hz) < 25].sum()
    rest = p[(f > 250) & (f < 3400) & (np.abs(f - tone_hz) >= 25)].sum()
    return db(tone / rest)


def rms_db(a):
    return 20 * np.log10(np.sqrt(np.mean(a ** 2)) + 1e-12)


print("== A. Loudness at the speaker vs. signal strength (squelch open) ==")
print("   carrier/noise   'Above noise'   audio RMS    tone-to-noise in audio")
for cnr in (None, 3, 6, 10, 15, 20, 27, 40):
    rx, src = dsp.AM(), Source()
    run(rx, src, 4, cnr_db=cnr)                       # settle the leveler
    a, m = run(rx, src, 4, cnr_db=cnr)
    above = np.mean([x["above_noise_db"] for x in m])
    label = "noise only " if cnr is None else f"{cnr:>4d} dB    "
    snr = "      —" if cnr is None else f"{tone_snr(a):7.1f} dB"
    print(f"   {label}     {above:6.1f} dB     {rms_db(a):6.1f} dBFS   {snr}")

print()
print("== B. Squelch detector on pure noise (no transmission), 120 s ==")
rx, src = dsp.AM(), Source()
_, m = run(rx, src, 120)
above = np.array([x["above_noise_db"] for x in m])
print(f"   blocks={len(above)}  mean={above.mean():.2f} dB  p50={np.percentile(above,50):.2f}  "
      f"p95={np.percentile(above,95):.2f}  p99={np.percentile(above,99):.2f}  max={above.max():.2f}")
for thr in (3, 4, 5, 6, 8):
    opens = int((above >= thr).sum())
    print(f"   squelch {thr} dB: opens on noise {opens:4d} times in 120 s  ({opens/2:.1f}/min)")

print()
print("== C. Squelch chatter on a steady weak carrier (fraction of 21 ms blocks muted) ==")
print("   carrier/noise   squelch 3    squelch 4    squelch 6")
for cnr in (3, 6, 8, 10, 13):
    rx, src = dsp.AM(), Source()
    _, m = run(rx, src, 40, cnr_db=cnr)
    above = np.array([x["above_noise_db"] for x in m])
    print(f"   {cnr:>4d} dB        " + "    ".join(f"{100*np.mean(above < t):6.1f} %" for t in (3, 4, 6)))

print()
print("== D. Weak reply right after a strong station (tower 27 dB, then aircraft 8 dB) ==")
rx, src = dsp.AM(), Source()
run(rx, src, 5, cnr_db=27)
strong, _ = run(rx, src, 1, cnr_db=27)
print(f"   strong station audio: {rms_db(strong):6.1f} dBFS")
t = 0.0
for seg in (0.25, 0.25, 0.5, 1.0, 2.0):
    a, _ = run(rx, src, seg, cnr_db=8)
    t += seg
    print(f"   weak reply, up to t={t:4.2f} s: {rms_db(a):6.1f} dBFS  ({rms_db(a)-rms_db(strong):+5.1f} dB vs strong)")

print()
print("== E. Why 'more gain' stops helping: fixed antenna signal (12 dB), strong neighbour +300 kHz ==")
print("   RF gain rel.   noise floor   'Above noise'   audio tone/noise   rail hits")
for g in range(-24, 43, 6):
    rx, src = dsp.AM(), Source()
    kw = dict(cnr_db=12, rf_gain_db=g, blocker_db=62)
    run(rx, src, 3, **kw)
    a, m = run(rx, src, 4, **kw)
    above = np.mean([x["above_noise_db"] for x in m])
    clip = np.mean([x["clipped_fraction"] for x in m])
    rx2, src2 = dsp.AM(), Source()
    _, m2 = run(rx2, src2, 2, rf_gain_db=g, blocker_db=62)
    floor = np.mean([x["signal_dbfs"] for x in m2])
    print(f"   {g:+4d} dB        {floor:6.1f} dBFS    {above:5.1f} dB        {tone_snr(a):6.1f} dB       {100*clip:6.3f} %")
