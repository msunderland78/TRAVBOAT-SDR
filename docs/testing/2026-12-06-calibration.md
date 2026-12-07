# Fine spectrum and weather-reference calibration — 2026-12-06

Selected release: `calibration-20261206`, API/radio **0.6.0**, native ARM64 builds.
The owner supplied two SDR# screenshots and requested enough spectrum/waterfall
zoom to inspect PPM error on weather radio, then reuse correction across the
dongle's frequencies. The original screenshots are unchanged, cataloged and
hashed; their generic receiver and 27 ppm setting do not describe this V3.

## Implemented behavior

- Independent 65,536-sample Hann FFT on translated pre-filter IQ, 23.4375 Hz
  spacing, 2,049 bins spanning ±24 kHz, about 11.7 transforms/second with
  approximately 0.8-second power averaging. Existing demodulation/filtering,
  gain/AGC, squelch and audio paths remain unchanged.
- Shared spectrum/waterfall zoom down to ±1 kHz, six-decimal MHz axes, local
  marker with Hz/ppm readout, Find peak, and explicit Weather-only PPM draft.
  Wider ±48/96 kHz views retain the coarse overview. History remains bounded,
  about one browser snapshot/second, with real gaps, epoch isolation and stale
  labels. Display actions do not issue RF commands.
- Successfully applied integer PPM persists atomically in a mode-0600 file tied
  to the selected receiver serial. New voice-page forms and omitted API PPM use
  the saved value. Actual driver readback remains required. Invalid/mismatched
  files show a zero fallback error; failed saves stop RF and retain the prior
  preference. No EEPROM writes. See [operations](../operations/calibration.md)
  and [ADR 0006](../decisions/0006-fine-spectrum-and-calibration.md).

## Live weather observations

Tests used manual 28 dB, RTL/tuner AGC off, open squelch and the owner's existing
direct USB/antenna arrangement. Each window discarded three settling seconds
then collected twelve approximately one-second snapshots. These are practical
reference observations, not an absolute oscillator or transmitter calibration.
No controlled 15-minute thermal stabilization or traceable reference was tested.

| Channel | Applied PPM | Peak of mean power | Individual snapshot peak range |
| --- | ---: | ---: | ---: |
| WX5, 162.450 MHz | 0 | −140.625 Hz | −140.625 to −117.1875 Hz |
| WX5, 162.450 MHz | +1 | −23.4375 Hz | −23.4375 Hz |
| WX5, returned to 0 | 0 | −140.625 Hz | −140.625 to −117.1875 Hz |
| WX1, 162.550 MHz | 0 | 0 Hz | −23.4375 to 0 Hz |
| WX5, later repeat | 0 | −140.625 Hz | −140.625 Hz |
| WX1, 162.550 MHz | +1 | +210.9375 Hz | +187.5 to +234.375 Hz |
| WX5, repeated +1 | +1 | −23.4375 Hz | −23.4375 Hz |

Values are FFT-bin locations, not accuracy to the printed decimals. The small
step confirms the sign: increasing PPM moves the received peak right. It does
not imply every integer step produces an exactly identical observed shift at
every carrier. Both stations had distinct narrow peaks; measured clipping was
zero in all windows. The station-dependent difference is unresolved: transmitter
offset, tuning granularity and measurement conditions have not been separated.

**Final shared baseline is 0 ppm.** It keeps both measured stations within about
one ppm of nominal. +1 centers WX5 more closely but moves WX1 farther away, so
the evidence does not justify declaring +1 an exact dongle-wide calibration.
There is no evidence for anything near the photos' 27 ppm correction. The owner
can inspect WX5 at fine zoom and explicitly try +1; compare references and allow
warm-up before adopting a new shared setting.

## Verification

`make test`: **40 pass**, Ruff passes; the existing Starlette/httpx deprecation
warning remains. New tests cover synthetic carrier offsets, actual FFT spacing,
serial/file validation, atomic save behavior, module/restart inheritance and
save failure. Existing AM/NFM, filter, calibration readback and arbitration
tests still pass.

`make test-waterfall`: Chromium/Firefox/WebKit pass deterministic history,
pixel colors, duplicate suppression, gaps, Pause/Clear, stale/epoch handling,
fine/coarse zoom, marker sign, draft-only behavior and 390-pixel layout checks.
Actual deployed HTTPS checks also pass in all three engines with incoming fine
data/live rows, Pause/Resume, ±1 kHz shared zoom, marker/draft, persisted PPM across
voice-page navigation and advancing live MP3 playback clocks. These browser
checks issue no receiver commands. Desktop/phone screenshots were visually
reviewed; physical Safari/iPhone and owner acceptance remain separate gates.

A deliberately scoped receiver-container restart while +1 was saved recovered
to **idle with saved +1**, without automatic RF resumption. An explicit weather
command omitting PPM then applied/read back +1. Applying 0 saved/read back 0 and
preserved the active carrier and remaining timer. The final protected file was
checked and backed up. This validates software persistence, not EEPROM changes.

All **39** audited runtime source files match the deployed release; selected
Compose and NGINX syntax pass. Radio status was about 21 kB, below the existing
65,536-byte API limit. Live snapshots showed **zero software queue drops**;
USB transport loss is unmeasured. Receiver resource snapshots were about 31–55%
of one CPU core and 73–74 MiB, within the existing 1.5-CPU/256-MiB limits. These
short checks are not a sustained thermal/load acceptance test.

All five SDR/navigation containers are healthy and all seven checked parent
units active. API/radio were recreated for deployment; radio had one additional
intentional restart for persistence verification. Gateway and both navigation
container IDs/start times/restarts are unchanged. Resolver timer was restored;
host network, TLS/login, USB permission, driver revision, bias policy and marine
feeds remain unchanged. Protected `.before-calibration` selectors and online
SQLite backup retain rollback to API 0.5.3/radio 0.5.2. Full rollback remains
untested. Child scaffold checks include 15 reference hashes; parent checks pass
14 tests. Raw evidence stays ignored in `local/validation/calibration/`.

Final RF task is **WX5 / 162.450 MHz, NFM, manual 28 dB, squelch 0, PPM 0**, on
a bounded 30-minute timer. The diagnostic session has logged out. The owner can
reload Weather, Listen live, and use **Take control & apply settings** to own the
current task; if expired, select WX5 and Start. Do not run further automatic
retunes during their inspection. No unattended scan, soak or host reboot is set.
