"""Second-pass checks of specific claims made in the review (offline, synthetic IQ).

F. The 8-bit converter floor quoted in the review (about -73 dBFS in an 8 kHz channel).
G. Whether an averaged squelch detector with hysteresis and hang time really removes
   the false opens and the chopping measured in sim_am.py section B/C.
H. Where the receiver's CPU time goes, and what two-stage decimation would save.

Read-only use of services/radio/sdr_radio/dsp.py. Nothing here touches BOATPI5.
The prototypes below exist only to test the claims; they are not the implementation.
"""
import importlib.util
import sys
import time

import numpy as np
from scipy import signal

spec = importlib.util.spec_from_file_location("dsp", sys.argv[1])
dsp = importlib.util.module_from_spec(spec)
spec.loader.exec_module(dsp)

FS = dsp.IQ_RATE
N = dsp.BLOCK_BYTES // 2
BLOCK_S = N / FS
CHAN_BW = 8000.0
SHIFT = np.tile(np.array([1, 1j, -1, -1j], np.complex64), N // 4)
rng = np.random.default_rng(11)


def db(x):
    return 10 * np.log10(x + 1e-20)


def noise_sigma(noise_chan_dbfs):
    return np.sqrt(10 ** (noise_chan_dbfs / 10) * FS / CHAN_BW / 2)


def make_block(n0, sigma, cnr_db=None, noise_chan_dbfs=-60.5):
    n = n0 + np.arange(N)
    x = sigma * (rng.standard_normal(N) + 1j * rng.standard_normal(N))
    if cnr_db is not None:
        amp = np.sqrt(10 ** (noise_chan_dbfs / 10) * 10 ** (cnr_db / 10))
        x = x + amp * (1 + 0.5 * np.sin(2 * np.pi * 1000 * n / FS)) * np.exp(
            2j * np.pi * (-FS / 4 + 150.0) * n / FS
        )
    return x


def quantize(x):
    raw = np.empty(2 * N)
    raw[0::2] = x.real * 128 + 127.5
    raw[1::2] = x.imag * 128 + 127.5
    return np.clip(np.round(raw), 0, 255).astype(np.uint8)


def to_iq(u8):
    d = u8.astype(np.float32)
    return ((d[::2] - 127.5 + 1j * (d[1::2] - 127.5)) / 128) * SHIFT


print("== F. Converter (quantization) floor inside the 8 kHz AM channel ==")
for label, level in (("noise as observed at 19.7 dB gain (-60.5 dBFS)", -60.5),
                     ("noise 10 dB higher (-50.5 dBFS)", -50.5)):
    chan = dsp.NFM("AM").channel
    sigma = noise_sigma(level)
    acc, count = 0.0, 0
    for k in range(120):
        x = make_block(k * N, sigma)
        err = to_iq(quantize(x)) - x * SHIFT          # what 8-bit rounding added
        out = chan.process(err.astype(np.complex64))
        if k >= 4:
            acc += float(np.mean(np.abs(out) ** 2))
            count += 1
    print(f"   {label}: rounding noise in channel = {db(acc / count):6.1f} dBFS")
print(f"   textbook value for ideal 8 bits: {db(2 / (12 * 128**2) * CHAN_BW / FS):6.1f} dBFS")

print()
print("== G. Squelch: current single-snapshot detector vs averaged detector + hysteresis + hang ==")
SEG = 2048
K = N // SEG
WIN = np.hanning(SEG)
FREQ = np.fft.fftshift(np.fft.fftfreq(SEG, 1 / FS))
IN_CH = np.abs(FREQ) <= 4000
NOISE = (np.abs(FREQ) >= 24000) & (np.abs(FREQ) <= 60000)
MEDIAN_K = (1 - 1 / (9 * K)) ** 3                      # median/mean of a K-average periodogram


def current_detector(iq):
    p = np.abs(np.fft.fftshift(np.fft.fft(iq[-SEG:] * WIN))) ** 2
    return max(0.0, db(np.mean(p[IN_CH]) / (np.median(p[NOISE]) / np.log(2))))


def block_powers(iq):
    seg = iq.reshape(K, SEG) * WIN
    p = np.mean(np.abs(np.fft.fftshift(np.fft.fft(seg, axis=1), axes=1)) ** 2, axis=0)
    return float(np.mean(p[IN_CH])), float(np.median(p[NOISE]) / MEDIAN_K)


class Proposed:
    def __init__(self, threshold, hysteresis=1.5, hang_s=0.4, alpha=0.2):
        self.t, self.h, self.hang, self.a = threshold, hysteresis, hang_s, alpha
        self.s = self.n = None
        self.open = False
        self.keep_until = -1.0

    def step(self, iq, now):
        s, n = block_powers(iq)
        fast = db(s / n)
        self.s = s if self.s is None else self.s + self.a * (s - self.s)
        self.n = n if self.n is None else self.n + 0.05 * (n - self.n)
        ratio = db(self.s / self.n)
        if ratio >= self.t or fast >= self.t + 3:      # fast path for clear signals
            self.open, self.keep_until = True, now + self.hang
        elif ratio >= self.t - self.h and self.open:
            self.keep_until = now + self.hang
        elif now >= self.keep_until:
            self.open = False
        return self.open


def trial(seconds, cnr_db, threshold):
    sigma = noise_sigma(-60.5)
    prop = Proposed(threshold)
    cur_open, prop_open = [], []
    for k in range(int(seconds / BLOCK_S)):
        iq = to_iq(quantize(make_block(k * N, sigma, cnr_db)))
        cur_open.append(current_detector(iq) >= threshold)
        prop_open.append(prop.step(iq, k * BLOCK_S))
    return np.array(cur_open), np.array(prop_open)


def events(a):
    return int(np.sum(a[1:] & ~a[:-1]) + a[0])


print("   Noise only, 120 s -- times the gate opens per minute (should be 0):")
print("     threshold   current   proposed")
for thr in (3, 4, 6):
    c, p = trial(120, None, thr)
    print(f"       {thr} dB      {events(c) / 2:6.1f}    {events(p) / 2:6.1f}")
print("   Steady weak carrier, 40 s -- share of the time the audio is muted (should be 0 %):")
print("     carrier/noise  threshold   current   proposed")
for cnr, thr in ((3, 3), (6, 3), (6, 4), (6, 6), (8, 6)):
    c, p = trial(40, cnr, thr)
    print(f"       {cnr} dB          {thr} dB      {100 * np.mean(~c):5.1f} %   {100 * np.mean(~p):5.1f} %")
print("   Opening delay when a carrier appears (proposed detector, threshold 3 dB):")
for cnr in (3, 6, 10, 20):
    sigma = noise_sigma(-60.5)
    delays = []
    for rep in range(12):
        prop = Proposed(3)
        for k in range(40):
            prop.step(to_iq(quantize(make_block(k * N, sigma))), k * BLOCK_S)
        for k in range(40, 120):
            if prop.step(to_iq(quantize(make_block(k * N, sigma, cnr))), k * BLOCK_S):
                delays.append((k - 40 + 1) * BLOCK_S * 1000)
                break
        else:
            delays.append(float("nan"))
    print(f"       carrier {cnr:>2d} dB above noise: median {np.nanmedian(delays):5.0f} ms, worst {np.nanmax(delays):5.0f} ms")

print()
print("== H. Where the CPU time goes (this Mac; ratios matter, not absolute times) ==")
sigma = noise_sigma(-60.5)
blocks = [quantize(make_block(k * N, sigma, 15)).tobytes() for k in range(96)]
rx = dsp.AM()
t0 = time.perf_counter()
for b in blocks:
    rx.process(b, 0)
total = (time.perf_counter() - t0) / len(blocks)

iqs = [to_iq(np.frombuffer(b, np.uint8)).astype(np.complex64) for b in blocks]
chan = dsp.NFM("AM").channel
t0 = time.perf_counter()
for iq in iqs:
    chan.process(iq)
one_stage = (time.perf_counter() - t0) / len(iqs)

# Same job in two stages: 1.536 MHz -> 192 kHz (wide, cheap), then 192 kHz -> 48 kHz (sharp).
stage1 = dsp.Decimator(signal.firwin(129, 40000, fs=FS, window=("kaiser", 8)), 8, np.complex64)
stage2 = dsp.Decimator(signal.firwin(257, 4000, fs=FS // 8, window=("kaiser", 7)), 4, np.complex64)
t0 = time.perf_counter()
for iq in iqs:
    stage2.process(stage1.process(iq).astype(np.complex64))
two_stage = (time.perf_counter() - t0) / len(iqs)

# Leaner first stage: it only has to pass +/-6 kHz and reject what would fold back
# onto the channel after dividing by 8 (186 kHz and beyond).
lean1 = dsp.Decimator(signal.firwin(49, 96000, fs=FS, window=("kaiser", 8)), 8, np.complex64)
lean2 = dsp.Decimator(signal.firwin(257, 4000, fs=FS // 8, window=("kaiser", 7)), 4, np.complex64)
t0 = time.perf_counter()
for iq in iqs:
    lean2.process(lean1.process(iq).astype(np.complex64))
lean = (time.perf_counter() - t0) / len(iqs)

h1 = signal.firwin(2049, 4000, fs=FS, window=("kaiser", 7))
ha = signal.firwin(129, 40000, fs=FS, window=("kaiser", 8))
hl = signal.firwin(49, 96000, fs=FS, window=("kaiser", 8))
hb = signal.firwin(257, 4000, fs=FS // 8, window=("kaiser", 7))
probe = np.array([2500, 3000, 3400, 4000, 5000, 6000, 12500, 25000, 50000])
_, r1 = signal.freqz(h1, worN=probe, fs=FS)
_, ra = signal.freqz(ha, worN=probe, fs=FS)
_, rl = signal.freqz(hl, worN=probe, fs=FS)
_, rb = signal.freqz(hb, worN=probe, fs=FS // 8)
fold = np.array([186000, 192000, 198000, 378000, 390000, 576000, 762000])
_, fa = signal.freqz(ha, worN=fold, fs=FS)
_, fl = signal.freqz(hl, worN=fold, fs=FS)


def line(label, cost):
    whole = total - one_stage + cost
    print(f"   {label}: {1000 * cost:6.2f} ms  ({one_stage / cost:4.1f}x less filter time, "
          f"{total / whole:4.2f}x less for the whole receiver)")


print(f"   whole receiver per 21.3 ms block  : {1000 * total:6.2f} ms  ({100 * total / BLOCK_S:4.1f} % of real time here)")
print(f"   current one-stage channel filter  : {1000 * one_stage:6.2f} ms  ({100 * one_stage / total:4.1f} % of the receiver's time)")
line("two-stage, 129-tap first stage    ", two_stage)
line("two-stage,  49-tap first stage    ", lean)
print("   response check (dB) at " + ", ".join(f"{f / 1000:g}k" for f in probe))
print("     current         : " + " ".join(f"{20 * np.log10(abs(v) + 1e-12):7.1f}" for v in r1))
print("     two-stage (129) : " + " ".join(f"{20 * np.log10(abs(a * b) + 1e-12):7.1f}" for a, b in zip(ra, rb)))
print("     two-stage (49)  : " + " ".join(f"{20 * np.log10(abs(a * b) + 1e-12):7.1f}" for a, b in zip(rl, rb)))
print("   first-stage rejection (dB) of signals that would fold onto the channel, at "
      + ", ".join(f"{f / 1000:g}k" for f in fold))
print("     129-tap         : " + " ".join(f"{20 * np.log10(abs(v) + 1e-12):7.1f}" for v in fa))
print("     49-tap          : " + " ".join(f"{20 * np.log10(abs(v) + 1e-12):7.1f}" for v in fl))
