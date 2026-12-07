# Aircraft 8 kHz filter, calibration and manual gain — 2026-12-06

Release: `aircraft-filter-20261206`, API/radio **0.5.2**. The owner selected
8 kHz after discussing AM bandwidth, asked whether PPM works, and raised DNR
and disabling RTL/tuner AGC. The receiver was idle before this work.

## Changes and software checks

- AM uses a 2,049-tap FIR at 1.536 Msample/s with 4 kHz low-pass cutoff:
  nominal 8 kHz total bandwidth, −6 dB at ±4 kHz. Measured design response:
  −0.46 dB at 3 kHz, −1.64 dB at 3.4 kHz, −25.84 dB at 5 kHz and less than
  −70 dB at 6 kHz. NFM keeps its previous FIR/discriminator.
- PPM was already forwarded to the driver. A mismatch between requested PPM
  and library readback now rejects acquisition. The UI shows the applied value
  and explains oscillator calibration separately from per-channel fine tuning.
- RTL digital AGC is explicitly disabled by a checked library call at every
  acquisition start. Numeric RF gain continues to select manual tuner mode.
  New Aircraft selections default to 28 dB when supported, with squelch 0 and
  PPM 0. Active receiver settings are retained. Status shows configured modes;
  independent AGC register readback is unavailable in the library API.
- Existing AM envelope normalization and audio leveling/limiting remain active.
  DNR and noise blanking are not implemented by this release.
- `make test`: **33 passed**, Ruff passed. Includes known AM modulation with
  carrier offset and a strong adjacent channel, filter response, failure on PPM
  mismatch/AGC command error, and PPM/manual-gain forwarding during settings
  handover without changing carrier/deadline. A test fixture initially used a
  gain absent from its fake device; corrected to a reported fake-device step.
  One pre-existing Starlette/httpx deprecation warning remains.
- `make check` and diff whitespace checks pass. Native ARM64 API/radio builds
  pass with unchanged dependency locks/base digests and pinned Blog library.

## Live and browser evidence

At **119.100 MHz AM**, **28 dB manual gain**, **squelch 0**, Chromium started
reception through the actual UI and confirmed 8,000 Hz total RF width, RTL AGC
off and tuner AGC off. PPM draft 1 did not issue a command until Apply. Applied
readback changed **0 → +1 → 0**, with unchanged nominal carrier, retained timer,
new audio epochs and MP3 playback resuming. 0 ppm was restored. This verifies
configuration delivery/readback; absolute frequency accuracy was not measured
against an external reference.

Firefox and Playwright WebKit joined the same live MP3 stream, advanced playback,
showed 8 kHz/0 ppm/manual 28 dB and explicit control handover. All three engines
passed 390-pixel no-horizontal-overflow checks. Chromium desktop/mobile captures
were visually reviewed. This is browser-engine playback evidence, not a new
human confirmation of clearer speech or physical Safari/iPhone acceptance.

The first browser harness attempt hit a page-load timing race before scripts
were ready; waiting for loaded application state resolved it. All functional
assertions then passed. Final cleanup hit an ambiguous two-button Stop locator;
we corrected the private harness and completed Stop through the authenticated
API after checking the diagnostic browser still owned the task. No extra RF
sweep or repeated listening campaign was run. The receiver was returned idle,
unclaimed, with PPM 0 so the owner's Start command controls the next trial.

Deployed source hashes match all **37** audited files; selected Compose and
NGINX syntax pass. All five SDR/navigation containers are healthy and all seven
checked parent units active. API/radio alone were recreated; gateway and both
navigation containers retain their IDs/start times/restart counts. No network,
TLS/login, USB policy, driver, bias tee or marine-feed change was made.

A live snapshot reports **51,150,848 IQ samples**, **zero software queue drops**,
receiver CPU **51.84% of one core** and **70.35 MiB / 256 MiB** memory. API used
25.36% of one core and 98.55 MiB / 512 MiB. This is a short snapshot, not sustained
load/thermal acceptance; software queue counts do not measure USB transport loss.

Protected `.before-filter` image/source selectors and an online SQLite backup
retain the previous API 0.5.1 / radio 0.5.0 rollback. Rollback was not exercised.
Private raw observations/screenshots live in `local/validation/aircraft-filter/`.

Next: owner listens with the same channel/antenna and compares intelligibility.
28 dB is a starting point, not an optimized gain. Keep PPM 0 until a reference
establishes error. Optional DNR and audio-leveling controls need separate weak-
speech comparisons; quieter output alone is not evidence of recovered speech.
