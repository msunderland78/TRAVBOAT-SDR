# Voice-page waterfall — 2026-12-06

Selected release: `waterfall-20261206`, API **0.5.3**, unchanged radio **0.5.2**.
The owner requested a waterfall for the tuned frequency. All three live voice
pages share the new display below the existing spectrum.

## Behavior

- Browser Canvas plots received FFT snapshots with frequency horizontally,
  newest observations at top and an actual-timestamp two-minute history.
  History is capped at 240 rows and held only in the current page's memory.
- Display spans ±24/48/96 kHz, Color floor, Pause/Resume display and Clear history
  are local controls. They do not issue receiver commands or change RF/audio.
- White marks the confirmed carrier, cyan dashed lines mark receive-filter
  boundaries. The legend is relative digital power per FFT bin. Labels/canvas
  sizing adapt to narrow and high-density displays.
- Duplicate observations/sample counters do not create fake new rows. Gaps
  between snapshots remain blank. Frequency/mode/boot/epoch changes clear
  incompatible history, including when the display is paused.
- Stopped or stale data is explicitly labeled history. Reload/navigation discard
  local history. Pause does not stop reception, recording or the task timer.
- The existing API supplies about one snapshot per second at 1.5 kHz display
  spacing. Short bursts may be missed. This is not continuous IQ capture,
  a finer RF filter, or a way to measure small PPM calibration errors.

## Verification

`make test`: **33 tests pass**, Ruff passes, with the existing Starlette/httpx
deprecation warning. `make test-waterfall` adds offline Chromium, Firefox and
WebKit rendering checks using deterministic FFT fixtures: newest/older pixel
colors, frequency position, duplicate suppression, Pause/Resume, zoom/color,
Clear awaiting fresh data, epoch/retune clearing, stale labeling and history
expiry. All pass, including 390-pixel no-horizontal-overflow checks.

Native ARM64 API build succeeds; no radio/dependency/base-image changes.
`make check`, diff whitespace checks, selected Compose and NGINX syntax pass.
All **38** audited source files match the deployed release. Actual HTTPS browser
checks pass on Chromium, Firefox and WebKit across all three voice pages,
including 390-pixel layout and no receiver commands. The receiver was idle in
those checks, so they verify the deployed page and empty-state behavior rather
than live incoming rows. Desktop/mobile screenshots were visually reviewed.
Actual live waterfall/owner acceptance remains pending until reception is started;
no RF tuning campaign was run just to validate this display change.

All five SDR/navigation containers are healthy and all seven checked parent units
active. Only API was recreated. Radio, gateway and both navigation container
IDs/start times/restart counts remain unchanged. The existing API recovery rule
stopped reception. Immediately beforehand the owner was listening on Weather
WX1, 162.550 MHz, automatic tuner gain, squelch 0, PPM 0. They were told to reload
and Start again; no diagnostic client claimed the receiver afterward.

Protected `.before-waterfall` source/image selectors and an online SQLite backup
retain the prior API 0.5.2 / radio 0.5.2 selection. Rollback is prepared, untested.
The resolver timer was restored. No host network, TLS/login, USB permission,
radio driver, bias-tee or marine-feed changes. Raw checks/screenshots remain in
ignored `local/validation/waterfall/`.
