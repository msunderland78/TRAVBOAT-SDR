# Aircraft Voice operations

Selected release: `/srv/travboat-sdr/releases/recording-20261212`, API/radio
**0.10.0**, built natively on BOATPI5 ARM64 and deployed 2026-12-12; see
[current release and rollback](README.md#current-release-and-rollback). It carries the
[converter readout and gain measurement](gain.md), the new [squelch](squelch.md)
and [channel recordings](recording.md).
See [calibration operations](calibration.md) for zoom and saved PPM; older
release notes below are historical.
Aircraft AM extends the existing
three-service Compose stack; see [ADR 0005](../decisions/0005-aircraft-am.md).
Weather/VHF retain their NFM demodulation and controls. ADS-B remains unfinished.

## Owner closeout — 2026-12-06

The owner confirms aviation radio is working and is stopping for today. Preserve
the working setup and resume only their next selected task. At 22:53:32 EST,
read-only status showed DCA Tower 119.100 MHz AM, 8 kHz RF bandwidth, manual gain
32.8 dB, squelch 4 dB, saved/applied PPM 0 and both RTL/tuner AGC off. The existing
timer had 323 seconds remaining; it was not extended or stopped. These are the
observed session settings, not changes to the page's starting defaults.

An owner-purchased **FM filter** is expected this week. Model and characteristics
are not yet recorded; it has not arrived or been installed/tested. Record those
details and compare reception at matched settings when the owner selects that
work. Preserve direct USB and the current antenna arrangement. No automatic
calibration, DNR/blanker, overnight test or host change is authorized by this
handoff. [Owner validation](../testing/2026-12-06-aircraft.md#owner-listening-confirmation-and-closeout)
separates this listening confirmation from remaining acceptance gates.

## Listening controls

Reload the website after upgrading, open `/aircraft-voice`, select a channel and
press **Start reception**. Selecting a channel, stepping ±25 kHz or navigating
between pages never retunes on its own. The large readout and LIVE AM badge show
confirmed tuning. The shared **Listen live** button joins an active stream;
**Take control & tune** explicitly replaces another browser's task.

Move **Squelch selection**, then press **Apply receiver settings**. The text
below it shows the actual applied value and any unapplied changes. If another
browser controls this section, the button becomes **Take control & apply
settings**: it transfers control and applies squelch/gain/PPM at the current
confirmed carrier, preserving the timer even if a different carrier is selected.
Audio briefly reconnects. Applying is unavailable while idle, while another
section is active, or during a weather comparison. Squelch is shared by listeners;
local volume remains independent.

The owner's five test channels are built-in named selections, independent of
personal saved presets:

| Label | MHz | Qualification |
| --- | --- | --- |
| DCA Tower | 119.100 | Washington Tower |
| Potomac Approach | 119.850 | West/south sector |
| DCA Final Approach | 124.700 | FAA approach/departure listing; Final Approach label corroborated by AirNav |
| DCA ATIS | 132.650 | Repeating D-ATIS/airport information |
| Potomac Departure | 118.950 | West sector |

The owner reports a listening location about three miles west of DCA. This is
not a coverage guarantee; aircraft can be audible while ground transmissions
are obstructed. Short quiet observations are inconclusive. Frequencies and
source dates are in the [channel pack](../../config/bands/us-dca-aircraft-2026-12.json).
The [FAA airport diagram](https://www.faa.gov/aero_docs/dtpp/2612/00443AD.PDF)
confirms Tower/ATIS; the
[FAA Chart Supplement](https://aeronav.faa.gov/Upload_313-d/supplements/CS_NE_20261029.pdf)
indexed entry supplies sector assignments, corroborated by
[AirNav KDCA](https://www.airnav.com/airport/KDCA?simple=True).

AM uses a nominal **8 kHz total RF bandwidth** (±4 kHz) and 250–3,400 Hz
voice audio. The applied RF bandwidth appears below the confirmed frequency.
Manual **28 dB** RF gain (when supported), the saved receiver PPM (currently 0)
and open squelch are the new Aircraft starting selections; active receiver settings
are retained. Increase squelch
to suppress idle noise after confirming reception; scan/seek require a value
above zero. Scan defaults to the four intermittent voice channels, with ATIS
unchecked because its continuous carrier can hold the scan. Resume skips a held
channel. All five can be selected explicitly. Save useful selections as named
AM presets. **Use presets for scan** adds saved frequencies to the current
channel list and checks them, including frequencies outside the five DCA examples.
Scan requires 2–32 valid carriers; presets themselves persist across page reloads.
Local mute/volume do not affect the shared receiver.

Direct entry is restricted to U.S. 25 kHz carriers, 118.000–136.975 MHz. 8.33 kHz
channel designators are not enabled or rounded. This profile does not implement
a worldwide assignment database or guarantee voice use on arbitrary carriers.
Listening ends at the selected 10/30/60-minute duration or Stop; API/radio recovery
returns idle. One receiver means switching to weather/VHF interrupts aircraft
listening. Home and page navigation preserve the current task and audio.

## Deployment and rollback

Current API and radio image tags are both `recording-20261212`; see
[current release and rollback](README.md#current-release-and-rollback) for the
protected `.before-voice-upgrade` selectors. The previous release was
`calibration-20261206`, whose own rollback is in [calibration](calibration.md).
The release-specific records below are historical.

Earlier waterfall images: `travboat/sdr-api:waterfall-20261206` and
`travboat/sdr-radio:aircraft-filter-20261206`. Protected release/image selectors are
updated, but gateway/TLS, login, SQLite schema, USB policy, parent services,
Wi-Fi and navigation are unchanged. The source commit/image IDs are recorded
privately in the release's `RELEASE.json`.

The waterfall update recreates only API; radio remains 0.5.2. Protected
`/etc/travboat/sdr/{runtime.env,service.env}.before-waterfall` plus an online
SQLite backup retain the prior selection. Restore those selectors while the
resolver timer is stopped, recreate only API, restart the timer and verify
idle/Home/login. Recovery stops acquisition; Start is explicit. Rollback has
not been exercised. The earlier filter rollback below remains historical.

The filter update recreates API and radio only. Both recover idle. Pre-filter
selectors are retained as `/etc/travboat/sdr/{runtime.env,service.env}.before-filter`,
with an online SQLite backup. Stop RF and the resolver timer, restore those two
selectors, recreate only API/radio using the restored base/private/receiver/
generated Compose selection, then restart the timer and verify idle/Home/login.
This returns API 0.5.1 / radio 0.5.0 and the 12 kHz AM profile. Rollback is prepared
but untested. Earlier `.before-controls` selectors are retained separately.

Pre-aircraft selectors are retained as
`/etc/travboat/sdr/{runtime.env,service.env}.before-aircraft`; an online database
backup is under `/var/lib/travboat-sdr/backups/`. To roll back, stop RF and the
resolver timer, restore the two selectors, recreate only API/radio with the
Weather base/private/receiver/generated Compose files, restart the resolver timer
and verify idle/Home/login. Do not restart navigation. Rollback remains an
untested procedure. The [Weather runbook](weather.md) retains the shared stream,
control and earlier recovery details. Actual checks are recorded in
[Aircraft validation](../testing/2026-12-06-aircraft.md) and
[8 kHz/calibration evidence](../testing/2026-12-06-aircraft-filter.md).

## Calibration, gain and noise

**Frequency calibration · ppm** is connected to `librtlsdr`. Change the number,
then Apply; the applied readback appears below the button. The driver readback
must match or acquisition fails. At 119.100 MHz, 1 ppm corresponds to about
119.1 Hz. It corrects the receiver clock across frequencies, not an individual
station's nominal channel. Leave 0 until a known reference establishes an error.
The live +1/0 check verifies setting delivery/readback, not RF frequency accuracy.

**RTL AGC** is explicitly disabled before each acquisition. Selecting numeric
**RF gain** disables **tuner AGC** and applies that gain; selecting Automatic
re-enables tuner AGC. The status text reports the successfully configured modes;
the library provides no AGC-mode getter for independent register readback.
28 dB is only a repeatable starting point. Compare gain steps with squelch open,
use the lowest gain that gives useful weak-signal reception, and back down if
strong stations distort or the noise/interference rises without improving speech.
Do not tune gain using speaker loudness alone: audio leveling is separate.

The current AM path normalizes each block's envelope to its mean carrier level,
then uses bounded audio leveling/limiting. That can still raise audible noise
between transmissions even with both hardware AGCs off. There is **no DNR or
noise blanker** yet. A proposed optional DNR should offer Off/adjustable strength
and same-recording comparisons; weak speech can be damaged by strong suppression.
A noise blanker is a separate tool for short impulsive interference, not ordinary
steady hiss. See [research](../research/aircraft-and-broadcast.md#aircraft-noise-controls).

## Waterfall

API 0.5.3 adds a browser-only waterfall below the spectrum on Aircraft, Marine
VHF and Weather. It uses the existing FFT snapshots, arriving about once per
second, and stores up to two minutes / 240 observations in this page's memory.
Frequency runs left to right; newest snapshots appear at the top. Brightness/
color indicates relative dBFS per FFT bin. White marks the confirmed carrier;
cyan dashed lines mark the current receive-filter edges.

Choose ±24/48/96 kHz display span, adjust Color floor, Pause/Resume display or
Clear history. These controls never issue a receiver command or alter audio.
They do not change RF bandwidth or sample rate. Gaps between snapshots remain
blank. The original 1.5 kHz display spacing could not establish small PPM errors, and
about-one-second snapshots can miss short transmissions. This is a view of
spectrum snapshots, not recorded audio/IQ or a continuous waterfall capture.

History resets when frequency, mode, receiver boot or audio epoch changes,
including gain/PPM/squelch Apply. A stopped/stale receiver leaves clearly labeled
history, not a live claim. Browser reload or leaving this page discards history;
paused display does not pause the receiver or listening timer. Display height
and labels remain readable on narrow screens. No WAN/chart/CDN is required.

Validation: [waterfall behavior and deployment checks](../testing/2026-12-06-waterfall.md).

## Fine calibration follow-up

API/radio 0.6.0 supersedes the coarse-only limitation above with shared fine
spectrum/waterfall zoom and saved receiver-wide PPM. The Aircraft AM filter
remains 8 kHz; narrow display zoom does not narrow that filter. See
[calibration operations](calibration.md).
