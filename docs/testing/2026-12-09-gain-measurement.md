# Converter headroom and gain measurement — 2026-12-09

Source version API/radio **0.7.0**, item 1 of the
[Claude upgrade plan](../../CLAUDE%20REVIEW/CLAUDE-UPGRADE.md). Operations:
[gain](../operations/gain.md). Design:
[ADR 0007](../decisions/0007-converter-headroom-and-gain-measurement.md).

**Everything below ran on the workstation with synthetic data. Nothing was built,
deployed or run on BOATPI5, and no receiver was opened or tuned.** BOATPI5 still
runs `calibration-20261206`, API/radio 0.6.0.

## What was run

| Check | Result |
| --- | --- |
| `make test` (lint and 54 tests; 40 existed before) | Pass |
| `make test-gain` (new, Chromium 159, Firefox 159, WebKit 27.2) | Pass in all three |
| `make test-waterfall` (existing, same three engines) | Pass in all three |
| `make check`, `git diff --check` | Pass |
| `uv lock --check --offline` after the version change | Pass |

Workstation: Apple silicon Mac, Python 3.14.10, NumPy 2.5.5, SciPy 1.18.1,
Playwright 1.65.3. These are the versions pinned in `uv.lock`; the BOATPI5 ARM64
images were not rebuilt.

## Receiver tests (`tests/test_gain_sweep.py`)

- **Converter metrics.** A half-scale tone reads −6.0 dBFS peak and −9.0 dBFS
  RMS within 0.2 dB with no rail hits. An over-range tone reads 0 dBFS with the
  fraction matching the exact count. A single sample at a rail is counted.
- **Noise reference.** On noise alone the channel level and the scaled noise
  floor agree within 0.4 dB in both AM and NFM, so their difference reads 0 dB
  with no signal. The channel filters' noise bandwidths are 7,305 Hz (AM) and
  14,610 Hz (NFM), which puts the ideal 8-bit floor at −73.1 and −70.1 dBFS.
- **Level window.** Averages are of power, cover two seconds, and exclude older
  blocks. Peak and rail hits are held for ten seconds and then clear. The three
  converter states are produced at the documented thresholds.
- **Measurement with a fake device.** All 29 gains are applied once, in order,
  on the confirmed frequency. The original gain is re-applied at the end, also
  when the setting was automatic gain. The gain, squelch and PPM settings, the
  listening deadline and its duration are unchanged. Drafts sent with the request
  are ignored. No audio is delivered while measuring. The published observation
  is under 48 kB and passes the API's validation.
- **Refusals.** Idle, scanning, another section, another browser, a measurement
  already running, and less listening time than the measurement needs each
  return 409 without retuning. Settings and Resume are refused while measuring.
- **Cancellation.** Stop from any browser, a new tune, a website restart and the
  listening timer each leave the result marked interrupted with no suggestion,
  and the next tune uses the operator's gain.
- **Suggestion rules.** Steady, absent and intermittent signals are classified
  as documented, a clipped step is never suggested even when its reading is the
  best, and an implausibly low floor is bounded by the ideal converter floor.

### Replay with an answer known in advance

The real AM DSP processed a modelled front end: external noise, a carrier and a
strong neighbour 200 kHz away all scale with gain; the converter adds 0.5 code of
its own noise, quantises to 8 bits and clips. Its parameters fix the answer
before the run.

| Case | Predicted | Measured |
| --- | --- | --- |
| Carrier 20 dB above external noise | 18.1, 19.5 and 20.0 dB above noise at 18, 24 and 36 dB gain; rail hits from 42 dB; suggestion **24 dB** | 18.1, 19.2 and 19.9 dB; rail hits at 42 and 48 dB; suggestion **24 dB**, steady signal |
| No carrier | Noise floor 8.9 dB above the converter's at 24 dB and 14.6 dB at 30 dB; suggestion **30 dB** | 9.0 and 14.5 dB; suggestion **30 dB**, noise floor only |

Measured converter floor: −66.9 dBFS against −67.1 dBFS calculated for that
model. In the clipped steps the signal reading stayed high at 42 dB (19.5 dB)
and fell at 48 dB (15.9 dB); the rule excluded both.

## Browser check (`tests/gain_browser.py`)

The real website ran on a loopback port with a temporary database. Receiver
observations came from the real engine and DSP on the modelled front end, through
the API's own status reader and WebSocket. Commands went to a recorder. Checked
in each engine:

- Idle: measure button disabled with its reason; readouts blank.
- Listening: headroom, rail hits, averages and noise floor shown; state OK.
- A strong burst: state Clipping with a non-zero rail percentage.
- Another browser in control: button disabled with the reason.
- Pressing the button sends exactly one `gain_sweep` command for this section
  and revision. While running: badge and state say so, Apply is disabled with
  its reason, Stop stays enabled, partial rows appear.
- Complete: one row per step, suggested and set rows marked, clipped rows marked
  with a cross, both series and the crosses drawn, a text alternative on the
  chart, a readout on pointer hover.
- Drafts change only the RF gain selector, mark the settings as not applied,
  survive the next status update and send no command.
- Noise-floor-only, intermittent and interrupted results show their own wording.
- The Marine Weather and Marine VHF pages carry the panel; a result measured in
  another section offers no draft there.
- No horizontal overflow at 390 px on the three voice pages; no script errors;
  requests to other origins blocked.

Screenshots were reviewed by Claude and are not kept in Git.

## Cost

The added per-block converter arithmetic made no measurable difference on the
workstation: AM 3.0 ms per 21.3 ms block after against 3.2 ms before, NFM 1.6 ms
both, within run-to-run variation. The level summary runs twice a second.

## Not tested

- BOATPI5: the ARM64 image build, CPU use, and the status size on the device.
- The real dongle: how long each acquisition restart takes (the page's
  58-second estimate assumes about 0.2 seconds a step), whether 0.3 seconds is
  enough settling for every gain step, and whether rail hits and the noise floor
  behave as modelled.
- Real signals: no measurement has been run on ATIS, a weather channel or the
  tower. The plan calls for one on ATIS and one on a weather channel with the
  owner present.
- Whether the suggested gain sounds better to the owner.
- Physical Safari, iPhone, iPad and TV browsers; audio resuming after a
  measurement on a real device. Playwright WebKit is not Safari.
- Two real browsers contending for control during a measurement.
