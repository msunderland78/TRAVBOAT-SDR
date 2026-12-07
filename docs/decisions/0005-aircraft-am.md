# ADR 0005 — Aircraft AM through the shared voice receiver

- Date: 2026-12-06
- Status: Accepted for the first U.S. Aircraft Voice implementation
- Extends: [ADR 0004](0004-vhf-acquisition-and-audio.md)

The owner selected Aircraft Radio next and supplied five DCA/Potomac test
frequencies. They report being about three miles west of DCA, with BOATPI5 now
upstairs over Wi-Fi. These are listening examples, not a request for ADS-B or a
worldwide airport directory. Existing VHF and owner-confirmed WX5 listening
must remain usable.

Reuse the same single-owner receiver, pinned bias-tee-off library, asynchronous
1.536 Msample/s IQ, command arbitration, bounded task duration, 24 kHz mono PCM
and shared MP3 path. Add an AM envelope detector after a 2,049-tap channel FIR
with 4 kHz low-pass cutoff (nominal 8 kHz total RF bandwidth), decimating to
48 ksample/s. Normalize the envelope to its block mean with a 0.005 full-scale
floor, remove DC through the existing 250–3,400 Hz voice filter, then reuse the
bounded audio leveling, limiting, smooth squelch and 24 kHz decimation. NFM's
8 kHz cutoff and discriminator behavior remain unchanged.

Module selection fixes demodulation: Aircraft Voice uses AM, Marine VHF/Weather
use NFM. Clients cannot independently supply an arbitrary demodulator or shell
command. Every retune rebuilds filter state and advances the audio epoch so AM
and NFM cannot share stale samples. Status, Home and the player show confirmed
mode. No new dependency, process, container or privileged host access is needed.

The first profile accepts exact U.S. 25 kHz carriers from 118.000 to 136.975 MHz.
The five dated DCA records are cached in
[the channel pack](../../config/bands/us-dca-aircraft-2026-12.json), including
source/effective dates and the qualification of the Final Approach label.
Direct entry is a tuning grid, not proof that every carrier is assigned voice.
Scan visits checked listed records only; it never silently scans the entire
band. ATIS is initially unchecked because a repeating broadcast can hold a scan.

European 8.33 kHz channel designators/carrier mapping, adjustable RF filters,
other airport packs, military UHF and ADS-B remain separate work. Reject off-grid
8.33 labels explicitly rather than rounding them into a different carrier. Keep
ordinary AM listening usable while those features remain unfinished.

AM replay tests cover recovered modulation with carrier offset, rejection of a
strong adjacent-channel modulated signal, output limits and noise squelch. Engine
checks cover carrier limits, scan/resume and AM↔NFM switching without reopening
USB. Actual reception/browser evidence belongs in the
[validation record](../testing/2026-12-06-aircraft.md); quiet channels cannot
establish failure or successful speech reception.

## Owner-selected filter and gain refinement — 2026-12-06

Release 0.5.2 replaces the original 12 kHz AM filter with **8 kHz total**
(−4 to +4 kHz, nominal −6 dB edges). Increasing FIR length from 1,025 to 2,049
retains the upper voice frequencies while steepening rejection beyond the
channel. This is a fixed AM profile, not an adjustable-filter feature; NFM keeps
its original filter. Actual active bandwidth is published to the webpage.

Explicitly disable RTL digital AGC with a checked library call on each start.
Numeric RF gain already selects manual tuner mode. New Aircraft selections use
28 dB when that step is available, a bench starting point rather than an optimum;
existing active settings are retained. Automatic tuner gain remains an explicit
option. The separate bounded audio leveling remains active and is not DNR.

Verify PPM readback after setting it and reject a mismatch before acquisition.
Show applied calibration separately from its draft input. PPM corrects oscillator
error across carriers; this does not implement per-channel Hz fine tuning or
prove absolute frequency calibration. DNR/noise blanking remain future work.
