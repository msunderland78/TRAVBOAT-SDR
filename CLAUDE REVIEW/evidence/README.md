# Evidence for the 2026-12-09 review

Everything here was gathered without changing BOATPI5 or the application.
Addresses, serial numbers and credentials are deliberately left out.

| File | What it is |
| --- | --- |
| [sim_am.py](sim_am.py) | First-pass simulation: loudness against signal strength, squelch false opens, squelch chopping, recovery after a strong station, and an illustration of gain against clipping |
| [sim_am-output.txt](sim_am-output.txt) | Its saved output |
| [verify_claims.py](verify_claims.py) | Second-pass checks: the converter floor, a prototype of the proposed squelch detector, and where the CPU time goes |
| [verify_claims-output.txt](verify_claims-output.txt) | Its saved output |

## Running the simulations again

Both scripts load the repository's own `dsp.py` by path and feed it synthetic
8-bit IQ. They use fixed random seeds, so the output repeats exactly.

```sh
python sim_am.py ../../services/radio/sdr_radio/dsp.py
python verify_claims.py ../../services/radio/sdr_radio/dsp.py
```

They need NumPy and SciPy. The saved output came from Python 3.11.15 with
NumPy 2.4.6 and SciPy 1.17.1 on an Apple-silicon Mac, not the pinned
Python 3.14, NumPy 2.5.5 and SciPy 1.18.1 the radio image uses. Each takes a few minutes.

The synthetic noise level is set to match the quiet channel observed on BOATPI5
(−60.5 dBFS in the 8 kHz AM channel). Signals are a carrier with a 1 kHz tone at
50% modulation. Section E of `sim_am.py` is an illustration with an invented
strong neighbour; its numbers are not a prediction for this site. The timings in
section H of `verify_claims.py` are from the Mac; only the ratios are meaningful.
The prototypes in `verify_claims.py` exist to test claims and are not the
proposed implementation.

## Read-only observations on BOATPI5 — 2026-12-09, 16:36 EST

Read over SSH from the receiver's published status file, the command audit log
(action and frequency only) and standard system files. No command was sent to
the receiver, and no service was started, stopped or restarted.

**Receiver state.** Idle, "Receiver stopped by operator" at 16:25:42. Backend
0.6.0, driver revision `67d4a4e`, saved correction 0 ppm, zero software queue
drops. Last applied settings: manual gain 19.7 dB, squelch 3 dB. Settings had
been applied at 119.100 MHz four times between 16:06 and 16:10. The receiver
service had been running for 72 minutes, since the dongle was re-plugged at
15:24.

**Activity log at 119.100 MHz AM, gain 19.7 dB.**

| Time | Channel level | Above noise | What it was |
| --- | --- | --- | --- |
| 16:25:27 to 16:25:35, six entries | −60.4 to −61.2 dBFS | 3.1 to 4.0 dB | Empty channel; noise crossing the 3 dB activity threshold |
| 16:25:36 to 16:25:42, six entries | −30.0 to −35.9 dBFS | 24.7 to 29.3 dB | Tower transmitting |

**Weather comparison at 16:00:46, automatic tuner gain, 0 ppm.**

| Channel MHz | Channel level | Above noise |
| --- | --- | --- |
| 162.400 | −32.7 dBFS | 12.7 dB |
| 162.425 | −46.3 dBFS | 0.5 dB |
| 162.450 | −5.9 dBFS | 40.4 dB |
| 162.475 | −45.2 dBFS | 1.7 dB |
| 162.500 | −44.1 dBFS | 0.6 dB |
| 162.525 | −47.9 dBFS | 0.2 dB |
| 162.550 | −6.0 dBFS | 41.3 dB |

**Host.** CPU 48.5 °C. Under-voltage alarm clear. Wi-Fi link level −74 dBm.
The dongle is on a USB 2 port at 480 Mbit/s. The radio process had averaged
46.7% of one core over its 72 minutes and used 111 MB.

## Earlier records used for the second pass

These come from Codex's private validation files of 2026-12-06 under the ignored
`local/validation/` directory. They predate the FM filter and ferrites, and the
antenna was moved and re-oriented during that day, so they are not directly
comparable with the readings above.

| Time (6 Dec) | Frequency | Gain | Channel level | Above noise | Rail fraction | Note |
| --- | --- | --- | --- | --- | --- | --- |
| 19:35 | 119.100 AM | 28.0 dB | −47.2 dBFS | 0.0 dB | 0 | Empty channel |
| 20:28 | 119.100 AM | 28.0 dB | −45.5 to −45.7 dBFS | 0.0 to 1.9 dB | 0 | Empty channel |
| 20:45 | 132.650 AM | 36.4 dB | −33.7 dBFS | 6.5 dB | 0 | ATIS, one snapshot |
| 22:53 | 119.100 AM | 32.8 dB | −18.1 dBFS | 34.5 dB | 0 | Tower transmitting, closing snapshot |
| USB-extension incident | 119.100 AM | 28.0 dB, and the same at 0 dB | −22.9 dBFS | 0.0 dB | 0.013 | Interference present; the only recorded clipping. Gain taken from the tracked test note |
