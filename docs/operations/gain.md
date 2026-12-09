# Converter headroom and gain measurement

Source version: API/radio **0.7.0**. **Not deployed.** BOATPI5 still runs
`calibration-20261206`, API/radio 0.6.0, until the owner asks for a release.
Design: [ADR 0007](../decisions/0007-converter-headroom-and-gain-measurement.md).
What was tested: [2026-12-09 record](../testing/2026-12-09-gain-measurement.md).

This is item 1 of the [Claude upgrade plan](../../CLAUDE%20REVIEW/CLAUDE-UPGRADE.md).
It answers two questions on the three voice pages: is the dongle clipping, and
which RF gain is best here. It is receive-only and changes no setting by itself.

## What the page shows

Under the confirmed frequency, next to Channel level, Above local noise and
Squelch:

| Reading | Meaning |
| --- | --- |
| 2 s average (channel level, above noise) | Power average of the last two seconds. Use these to compare settings; the large numbers above them are single 21 ms blocks. In 0.7.0 the above-noise figure comes from 1.3 ms and jumps by about 2 dB; from 0.8.0 it covers the whole block |
| Noise floor | Noise in this channel's bandwidth, estimated from the empty spectrum 24–60 kHz either side of the carrier |
| Converter headroom | How far the largest sample of the last 10 seconds stayed below the 8-bit converter's limit |
| Rail hits · last 10 s | Share of samples that reached the limit (codes 0, 1, 254 or 255). Any rail hit is clipping |
| Converter | **OK**; **Close to limit** (under 6 dB of headroom); **Clipping** (any rail hit in the last 10 seconds) |

The converter readings cover everything the dongle hears across 1.5 MHz, not
only the tuned channel. They reset when the receiver is retuned or settings are
applied, and fill again over the next 10 seconds.

**Clipping → reduce RF gain.** If rail hits remain at the lowest gains, gain is
not the cause: suspect a very strong nearby signal or interference entering
through the USB cable or power. The 6 December
[USB-extension incident](../testing/2026-12-06-usb-extension.md) looked like this.

## Find best gain

1. Start reception on one frequency. A station that transmits continuously gives
   the best answer: DCA ATIS 132.650 on Aircraft Voice, or any weather channel
   that is heard. Marine channels are intermittent.
2. Press **Measure gain steps**. The receiver steps through every gain setting
   the tuner reports (29 on this dongle), about 1.8 seconds each, close to a
   minute in total. Audio is paused and the page says so. Tuner AGC and RTL AGC
   are off during the measurement.
3. When it ends the receiver tunes the same frequency again with the gain that
   was set before, and audio resumes. The listening timer is not extended.
4. Read the suggestion, the chart and the table. To use a gain, press
   **Use … as draft** (or **Draft** on any row), then **Apply receiver settings**.
   A draft only fills the RF gain selector.

The measurement needs about 69 seconds of listening time left, the receiver
controlled by this browser, and no scan running; the page states which of these
is missing. **Stop receiver** cancels it. Starting reception or a scan also ends
it. An interrupted measurement shows its partial readings and no suggestion.
Draft settings on the page are ignored when a measurement starts.

### How the suggestion is chosen

Steps with any rail hit are never suggested.

- **Steady signal** (present at every step from where it first appears, without
  jumps a gain step cannot explain): the lowest gain whose averaged signal above
  noise is within 1 dB of the best reading. More gain than that adds nothing and
  uses up headroom.
- **No signal, or traffic that came and went:** labelled *noise floor only*. The
  suggestion is the lowest gain at which the noise floor stands at least 10 dB
  above the converter's own floor. Past that point more gain can improve a weak
  signal by less than half a decibel. If the floor never rises that far without
  rail hits, the highest clean step is offered as a starting point.
- **Every step clipped:** nothing is suggested.

The converter's own floor is the lowest noise floor measured at any clean step,
but never below the ideal 8-bit figure (−73.1 dBFS in the AM channel, −70.1 dBFS
in the NFM channel).

### Limits

- A result describes this antenna, location, frequency and minute. Repeat it
  after moving the antenna or fitting a filter. Results are kept in memory and
  are lost when the radio service restarts; only the latest one is kept.
- The noise-floor rule tends to suggest slightly less gain than a signal would,
  because the tuner's own noise keeps improving a little as its gain rises.
  Prefer a measurement on a continuous station.
- The steady-signal test cannot tell a continuous station from one transmission
  that happened to last the whole minute.
- Overload inside the tuner, before the converter, produces no rail hits. It
  shows as the signal reading falling at high gain.
- Readings are relative digital levels, not calibrated field strength.

## Deployment and rollback

Not deployed. A release needs new API and radio images built on BOATPI5 and the
parent's protected selectors updated, following the same procedure as
[calibration](calibration.md): stop reception first, keep the previous selectors
for rollback, recreate only API and radio. Gateway, TLS, login, SQLite schema,
USB policy, calibration file and navigation are not touched. Browsers need a
full reload after the version changes. The feature stores no files, so a
rollback leaves nothing behind.
