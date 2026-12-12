# Website feature and design guide

Status: high-level build guide, 2026-12-06. Based on the owner's page-by-page
clarification and close visual review of **all 12 supplied pictures**. This is
the primary guide for the intended website. The original eleven-page foundation
is deployed, with later VHF/Weather/Aircraft listening. On 2026-12-12 the owner
added NAVTEX and Weather Fax (HF): thirteen pages deployed in
`marine-pages-20261212`, with these two placeholders disabled and radio setup deferred. See the
[validation record](testing/2026-12-06-foundation.md) for implemented behavior.
The target remains the RTL-SDR Blog **V3** attached to BOATPI5, with the browser
entry on HTTPS **9443**. All radio functions are receive-only.

The later [SDR research collection](research/README.md) supplements this guide
with verified channel facts, driver/decoder candidates and dated service changes.
It records the early CH 16 goal, optional nrsc5 HD Radio and Meteor LRPT evidence.
The picture observations below are unchanged. The owner subsequently authorized
the [implementation plan](implementation-plan.md) and website foundation build;
this guide remains detailed requirements/design context.

## How to read this guide

**Owner requirement** describes the requested outcome. **Visible reference**
records what a supplied picture actually shows. **Build direction** supplies
the behavior needed to turn those pictures and requirements into a usable site;
details absent from pictures are proposals, not evidence of an existing feature.
Open implementation choices stay explicit. Frequencies, readings, device names,
hosts and software versions shown in pictures are examples, not boat defaults.

Marine VHF and marine weather are the owner's first operational priorities.
Aircraft voice, FM and AM support listening for interest, news and entertainment;
aircraft voice may also provide received information during an emergency. HF
amateur reception, an investigative sensor workbench, a boat-relative aircraft
map, backup AIS reception, decoded satellite imagery, NAVTEX text and HF weather
fax charts complete the intended site.
The page numbers below are the owner's navigation order, not implementation order.

## Page map and picture coverage

| Page | Website destination | Purpose | Supplied pictures |
| --- | --- | --- | --- |
| 1 | Home / RTL-SDR | Dongle, receiver and service status | `01 RTL-SDR HomePage.jpg` |
| 2 | Marine VHF | Priority marine voice reception | `02 RTL-SDR Marine VHF.jpg` |
| 3 | Marine Weather | Priority weather radio listening | `03 RTL-SDR Weather.jpg` |
| 4 | Aircraft Voice | Aircraft radio audio | `04 RTL-SDR Aircraft.jpg` |
| 5 | FM Radio | Broadcast entertainment/news | `05 RTL-SDR FM Radio.jpg` |
| 6 | AM Radio | Broadcast entertainment/news | No dedicated picture; AM tab/switch visible |
| 7 | HAM HF | HF amateur radio reception on V3 | `07 RTL-SDR HF Ham Radio.jpg`, showing a different band selection |
| 8 | Sensor Sniffer | Discover, investigate, decode and troubleshoot devices | All four `08 ...` pictures |
| 9 | Aircraft Map / ADS-B | Received aircraft positions relative to the boat | No dedicated picture; Aircraft Map tab visible |
| 10 | Marine AIS | Receive-only backup to the dedicated AIS transceiver | `10 RTL-SDR Marine AIS.jpg`, idle view only |
| 11 | Weather Satellites | Receive, record, decode and view satellite weather images | `11 RTL-SDR Satellite.jpg`, scheduling/empty gallery view |
| 12 | NAVTEX | Maritime safety and weather text bulletins | No picture; owner addition, 2026-12-12 |
| 13 | Weather Fax (HF) | Receive and view HF radiofacsimile charts | No picture; owner addition, 2026-12-12 |

The [picture catalog](../Website-Pictures/README.md) and
[checksum manifest](reference-manifest.json) preserve the exact source inventory.
There are no missing files to fabricate for pages 6, 9, 12 and 13; their designs below
are explicitly derived from the owner's requirements and shared visual language.

## Shared appearance and interactions

### Navigation and visual language

The desktop reference uses a full-width row of eleven rounded rectangular tiles.
Each has a colored pictogram, title and small purpose label: audio, decode or
pictures. From left to right: gray receiver, cyan marine handheld, yellow weather
cloud, blue aircraft, pink FM radio, orange AM antenna, purple ham handheld,
red sensor, blue aircraft-map symbol, green ship and yellow satellite.

The deployed site adds NAVTEX and Weather Fax after those original eleven tiles,
using a text-bulletin icon and a chart icon. Wrap the desktop grid as needed and
retain keyboard/touch access through the narrow-screen scrolling navigation.
The original picture inventory and its eleven-tile observations stay unchanged.

Use a near-black background, navy/blue panels, fine cyan/blue borders, rounded
corners and restrained glow. The current tile has a bright outline and matching
accent; several pictures also show a small star. Treat that tile star as a
selection decoration unless a distinct shortcut behavior is designed. The star
beside a station/channel is a separate favorite control. The RTL-SDR tile has a
green ON indicator even when another page is selected; actual receiver presence,
active capture and current page must remain distinguishable.

Large white/cyan frequency numerals dominate listening pages. Smaller muted text
describes units, bands, state and age. Use monospaced numbers/packet fields where
alignment aids reading. Signal meters have discrete green/yellow segments and
numeric labels. STOP is visually prominent in red; START is green in the sensor
detail view. Color must be accompanied by a label/icon, including for errors.

Maintain the same destination order on smaller devices. Let the navigation wrap
or scroll with a clearly visible current page. Stack the desktop's receiver,
main display and channel panels on phones; retain quick tune, audio and stop
controls without making the user scroll through long logs. Tables can become
compact rows/details and raw packet views can scroll horizontally. Support touch,
keyboard and TV/remote focus; never require hover or dragging as the only action.
Do not reproduce the desktop OS/window chrome seen in one sensor screenshot.

### Shared listening layout, pages 2–7

The marine, weather, aircraft and ham pictures share a useful three-column form:

| Region | Reference content | Build direction |
| --- | --- | --- |
| Page header | Band title/description and RTL-SDR status with small meter | Show current band/mode and real receiver connection state |
| Left receiver panel | USB source, demodulation, squelch down/value/up, state, frequency entry and GO | Validate frequency/unit and show confirmed tune/error; expose supported controls only |
| Main tuning header | Previous/next arrows, channel/name, purpose, favorite star and large MHz | Keep named channel and exact receive frequency consistent |
| Main state strip | RX, SCAN and demodulation badges, segmented SIGNAL meter, dB | Distinguish receiving, scanning, seeking, quiet and disconnected |
| Main plot | Spectrum trace, frequency axis, markers and SWEEP BAND | Give units, acquisition time and snapshot/live status |
| Main lower panel | Activity rows: TIME, CHANNEL, FREQUENCY, MODE and PEAK | Bounded history; selecting an entry can recall its channel/frequency |
| Right channel panel | Search box, CH / MHz / USE columns, highlighted row | Filter by name/channel/frequency; preserve selection when searching |
| Right quick actions | Page-specific shortcuts plus SCAN, SEEK, STOP | Keep the active operation and cancellation result visible |

FM uses a larger tuning ruler and two lower panels instead; AM can reuse it.
Squelch value `600` and the pictured dB figures are not calibrated specifications.
Label the actual measurement type, such as relative level, SNR or dBFS, when the
backend is selected; do not silently label arbitrary values as absolute dBm.

Add a clear **Play audio**, mute and volume control to listening pages even
though the pictures do not provide a complete browser audio player. Audio plays
on the user's connected device, with local mute/volume independent of receiver
tuning. Show waiting-for-user-play, buffering, playing, muted and stream-loss
states. Receiver activity does not prove that a browser has audible output.
The audio codec/transport and client browser checks remain implementation work.

### Control meanings and one shared dongle

These are proposed consistent meanings for the pictured controls:

| Action | Intended result |
| --- | --- |
| Tune / GO / channel or preset selection | Request one valid frequency/mode and display the confirmed result |
| Previous / next | Move within the selected channel list or configured tuning step |
| SCAN | Repeatedly inspect a selected channel list/range with defined dwell and hold/resume behavior |
| SEEK | Find the next qualifying signal in the chosen direction and stop on it |
| SWEEP BAND | Produce a timestamped spectrum survey; restore the prior listening task if that is still the user's desired task |
| STOP | Cancel the active receiver task and release its claim; keep displayed history clearly marked as historical |
| Mute / pause local audio | Silence that browser without stopping a shared receiver or another listener |
| Favorite / save preset | Store the station's band, receive frequency, mode and user label |

The scan pause/release thresholds, dwell, timeout and priority policy need final
definition with the backend. Clicking a navigation tab only opens a view; it
must not silently retune the dongle. Distinguish selected page from active task.
Show which page/task holds the receiver and tell an operator what a new task
will interrupt. Page 10 must say when backup AIS reception is inactive because
the dongle is listening or scanning elsewhere. A scheduled satellite capture
must follow the same explicit arbitration policy.

Several browsers may watch the same receiver/output. Separate viewing and local
audio settings from authority to retune or stop it. Preserve an enabled backend
task across ordinary page navigation; define behavior for last-client disconnect,
service restart and abandoned control ownership before deployment. Do not promise
independent simultaneous frequencies across widely separated bands on one V3.

All pages need loading, idle, active, busy, stopping, disconnected and error
states as appropriate. Empty results must distinguish **no signal found**, **not
yet scanned**, **decoder not running**, **unsupported mode** and **lost device**.
Use last-observed timestamps and age, not just a refreshed web-page clock. Live
values, snapshots, replay and estimated values must be visibly distinguishable.

## 1. Home — dongle and system status

**Owner requirement:** display the dongle's status.

**Visible reference:** [homepage picture](../Website-Pictures/01%20RTL-SDR%20HomePage.jpg).
One wide bordered panel divides into system information on the left and antenna
reception diagnostics on the right. The left begins with a large RTL-SDR label,
model heading and connection statement. Rows are Radio/model/serial, Connected,
Box/host, Network, Radio server, Box up/uptime, Software and Doing now. Buttons
are Refresh and Check for updates. The sample identifies a Blog V4 and an
unrelated host; our view must identify the actual V3 and BOATPI5.

The right side has CHECK RECEPTION, a receive-only explanation and a note that
the check takes about 20 seconds and stops audio. A semicircular weak-to-good
gauge includes a qualitative result and checked-age. Four bars list FM broadcast,
Weather radio, Marine VHF and Air band, with signal-above-noise and number of
detected spots. A small history plot runs along the bottom. The picture uses
15 dB and 8 dB as its own good/fair/weak heuristic, with a note that quiet marine
traffic does not establish antenna failure.

**Build direction:**

- Show present/absent/busy/error, detected model/identity, USB connection, driver
  and application version, backend health, uptime and active task/frequency.
  Keep sensitive host detail appropriate to the logged-in user's permissions.
- Refresh status without restarting hardware. Report data age and actionable
  device/permission/backend failures separately.
- Reception check is an explicit, cancelable survey with progress and an
  interruption notice. Store per-band frequency/time, measured level/noise and
  detected peaks so the summary can be explained.
- Use the gauge as a reception observation, never a guarantee of antenna health
  or coverage. The pictured timing/thresholds need measurement and validation.
  Keep comparisons tied to receiver gain and survey settings.
- Treat Check for updates as a version-information action. Package installation,
  host restart and automatic upgrades are separate operations, not an implied
  side effect. Core status and historical results work offline.

**First visible proof:** unplugged, connected-idle and active-task states can be
distinguished, and a bounded reception check reports honest results/cancellation.

## 2. Marine VHF — first operational priority

**Owner requirement:** useful marine VHF reception on a boat; prioritize this page.

**Visible reference:** [marine VHF picture](../Website-Pictures/02%20RTL-SDR%20Marine%20VHF.jpg).
The title reads VHF Marine Radio; the sample band banner says 156.000–162.025 MHz.
The left panel identifies RTL-SDR USB and NFM, squelch arrows and a listening
state. The main selection is CH 16 with a purpose label, previous/next arrows,
favorite star and **156.800 MHz**. RX/SCAN/NFM badges sit beside a green meter.
The spectrum has channel markers and a SWEEP BAND button; its caption explicitly
says snapshot, gives acquisition time and warns that the roughly ten-second
sweep stops audio. Below is an activity table with channel, frequency, RX/SCAN
and peak values. The right search/list shows channel identifiers, frequencies
and uses, including 16, 9, 13, 6, 22A, 68 and 72. Quick actions are CH 16, CH 9,
SCAN, SEEK and STOP.

**Build direction:** retain this layout, one-tap CH 16/CH 9 shortcuts, channel
search, favorite channels, direct tuning and received browser audio. Use a
verified region-specific channel plan; preserve channel suffixes and distinguish
ship/shore receive frequencies where applicable. Pictured channel uses and band
endpoints are not a complete authoritative voice plan; digital/AIS channels
must not be presented as ordinary voice presets.

Scanning should operate on an explicit selection/favorite list with visible
current channel, hold and resume state. Evaluate a priority-channel/watch option
later, visibly describing any gaps from time-sharing; a shared V3 is not a
continuous second watch receiver while it is tuned elsewhere. Keep channel and
audio selection coherent across plot clicks, quick actions and activity recall.
Expose receive controls only; there is no PTT or transmit/emergency-call button.

**First visible proof:** select a verified marine voice channel, hear its received
audio, change channel/squelch, scan a short list and stop reliably. Demonstrate
how a sweep interrupts and restores listening and how disconnect is shown.

## 3. Marine Weather — first operational priority

**Owner requirement:** weather radio information useful aboard the boat.

**Visible reference:** [weather picture](../Website-Pictures/03%20RTL-SDR%20Weather.jpg).
The NOAA Weather Radio page uses the same receiver/plot/activity/channel layout
and NFM controls as marine VHF. Its banner shows 162.400–162.550 MHz and seven
weather channels. WX6 is selected at **162.500 MHz**, with a favorite star and
continuous-weather description. The pictured list maps WX1–WX7 to 162.550,
162.400, 162.475, 162.425, 162.450, 162.500 and 162.525 MHz respectively.
Quick actions are SCAN, SEEK and STOP, without marine channel shortcuts.

**Build direction:** provide a verified weather channel list, quick recall of
the best usable/favorite channel, scan/seek, manual selection, signal comparison
and continuous audio. Preserve each channel's description without truncating it
beyond usefulness; use expandable details on small screens. Channel numbering
must match the chosen published plan, not an assumed numerical frequency order.
Identify stations/local coverage only from verified metadata, not a signal peak.

Keep this voice-weather page distinct from satellite images. Weather alert or
SAME decoding, if pursued, is an additional feature with explicit status and
separate validation; ordinary audio reception does not mean alerts are monitored
in the background. Show when another radio task has interrupted weather listening.

**First visible proof:** listen to a suitable weather broadcast, compare channels,
save the usable channel and recover after USB or browser-stream interruption.

## 4. Aircraft Voice

**Implementation checkpoint, 2026-12-06:** the first U.S. AM profile now has
DCA/Potomac examples supplied by the owner and checked against dated FAA/AirNav
sources. Direct/25 kHz step selection, presets, scan/seek/stop and live audio use
the shared receiver UI. See [operations](operations/aircraft.md). The screenshot's
generic frequencies are not used as nearby station assignments. At the
2026-12-06 closeout the owner confirms aviation radio is working; remaining
coverage and physical-browser gates stay separate. An FM filter is purchased
and expected this week, with model and evaluation pending.

**Owner requirement:** aircraft-frequency listening for interest and potential
received information during an emergency.

**Visible reference:** [aircraft voice picture](../Website-Pictures/04%20RTL-SDR%20Aircraft.jpg).
The banner shows 118–137 MHz and AM voice. The same three-column layout displays
**124.000 MHz**, a purpose label, AM mode, squelch, scanning state, spectrum and
activity. The searchable frequency list includes examples 118.0, 121.5, 124.0,
126.0 and 132.0 with service descriptions. Quick actions are SCAN, SEEK and STOP.

**Build direction:** use AM audio, local/regional frequency presets, direct
frequency entry, favorites and scan lists. Verify channel spacing, channel-name
to receive-frequency mapping and actual station assignments for the listening
region; the picture's generic descriptions do not identify nearby airport services.
Show the user whether the receiver is scanning or holding on a conversation.
Emergency awareness here means receiving audio; the dongle cannot call aircraft.

Aircraft Voice and Aircraft Map are distinct destinations with distinct outputs.
Switching from voice to ADS-B decoding requires the receiver handover described
above; viewing the map alone should not take a listening session away.

**First visible proof:** a valid AM tune reaches browser speakers, and scanning,
signal holds and frequency/mode changes are reflected consistently in the UI.

### Fine spectrum and PPM refinement — 2026-12-06

The owner's [SDR# screenshots](../PPM%20Photos/README.md) add a calibration
reference: a narrow spectrum around a known weather carrier, a channel-center
line and a stable peak aligned using clock correction. Their generic receiver's
27 ppm is not a target value for the Blog V3.

API/radio 0.6.0 implements shared spectrum/waterfall spans ±1/2.5/6/12/24/48/96
kHz, fine 23.4375 Hz bins within ±24 kHz, a tap/click marker with Hz/ppm readout,
Find peak and a Weather-only marker-to-PPM draft button. White marks the channel;
orange marks the measurement. Existing Apply explicitly tunes and saves the
receiver-wide preference. All local display controls remain independent of RF.
Keep the warning about modulation sidebands, receiver warm-up and a known strong
reference. The [operations guide](operations/calibration.md) explains limitations
and persisted receiver identity. The initial waterfall description below is
historical where its coarse-only limitation is superseded.

### Implemented voice waterfall refinement — 2026-12-06

At the owner's request, API 0.5.3 adds a waterfall to all three live voice pages,
below the existing spectrum. It displays the current carrier neighborhood with
newest snapshots at top, a two-minute time axis, color strength scale, carrier/
receive-filter markers, ±24/48/96 kHz display span, color floor, local Pause and
Clear. A retune/receiver-settings epoch clears incompatible history. Stopped or
stale data is labeled history. This uses existing ~1 Hz FFT snapshots at 1.5 kHz
display spacing, not continuous IQ capture; higher-resolution/denser waterfall
streaming remains a future enhancement. Display controls must not affect RF/audio.

### Converter readout and gain measurement — 2026-12-09

Added in version 0.7.0 and deployed 2026-12-09 in release
`voice-upgrade-20261209` (API/radio 0.9.0). Under the confirmed frequency the three
voice pages add a second row of tiles: **Converter headroom**, **Rail hits ·
last 10 s** and a **Converter** state (OK, Close to limit, Clipping) shown as a
colored dot with its word, never color alone. The existing level tiles gain a
two-second average and the noise floor.

A **Find best gain** panel sits above the waterfall. **Measure gain steps**
starts a bounded measurement on the frequency being heard; the badge reads GAIN
TEST and the page states that audio is paused. The result has a headline
(a suggested gain, or *noise floor only*), one chart on a single dB axis with
two series (signal above noise; noise floor above the converter's own floor),
crosses and shading where steps clipped, marks for the set and suggested gains,
a pointer readout, and a table with one row per step. **Use … as draft** and the
row **Draft** buttons fill the RF gain selector only; Apply receiver settings is
the single control that changes gain. The chart is a display: it does not tune.
See [operations](operations/gain.md).

Version 0.8.0, in the same release, changes how the squelch gate decides,
not how it is set: the slider, the Open/Closed tile and Apply are as before, and
the help text states the 1.5 dB closing margin and 0.4 s hold. See
[squelch operations](operations/squelch.md).

Version 0.9.0, in the same release, adds an **FM de-emphasis** selector
(Off, On · less hiss) to the receiver settings of Marine VHF and Marine Weather,
below frequency calibration. It follows the other settings: a draft until Apply,
with the applied state shown under the Apply button. Aircraft Voice does not
show it. See [de-emphasis operations](operations/deemphasis.md).

## 5. FM Radio

**Owner requirement:** broadcast entertainment and news.

**Visible reference:** [FM picture](../Website-Pictures/05%20RTL-SDR%20FM%20Radio.jpg).
There is an FM/AM switch at the upper left and SCAN, SEEK, SONG, STOP and FIND
buttons at the top. The central **101.9 MHz** display has left/right arrows.
A horizontal ticked tuning ruler beneath it can be dragged or tapped. The
selected frequency has a red marker, cyan triangles mark stations heard in the
last sweep, and the caption identifies orange markers as saved presets.
RX/SCAN/WFM and signal bars appear below. P1–P6 and Save this station form a
preset strip. The lower half is split between Band sweep and Activity panels;
the example sweep spans 88–108 MHz and is explicitly a timestamped snapshot.

**Build direction:** provide manual frequency entry as an accessible alternative
to ruler drag, fine/step tuning arrows, seek, band scan, six initially visible
preset slots and a named saved-station list. Keep the selected marker, numeral
and audio source synchronized; markers need a legend and non-color cues.
Station names or metadata should be shown only when obtained from a supported,
identified source. Retain separate FM and AM presets even if they share a player.

**Ambiguous pictured controls:** propose FIND as station/preset search and SONG
as optional track identification, pending a defined data source. Their actual
behavior is not shown in the image. Do not make internet song recognition a
dependency of listening or silently upload received audio. RDS/stereo indicators
are possible additions only after backend support is verified.

**First visible proof:** tune by ruler, number, arrow and preset; seek a station;
play/mute/adjust local volume; save and restore presets across restart.

## 6. AM Radio — no dedicated screenshot

**Owner requirement:** AM broadcast entertainment and news. The orange AM tile
and FM page's AM switch establish its place, but there is no supplied AM page.

**Proposed design:** reuse FM's central frequency, ruler, step arrows, scan/seek,
presets, signal meter, sweep and activity layout. Label the page AM Radio, use
the orange accent and present broadcast frequencies primarily in **kHz** to
avoid confusing AM with FM's MHz values. Include the shared audio controls and
an explicit AM demodulation indicator. FM/AM switching selects the corresponding
saved page state and requires a deliberate tune/task handover.

Use a region-appropriate verified broadcast range and step size; neither a range
nor 9/10 kHz stepping is selected by the reference. Validate V3 direct-sampling
behavior and the antenna for the intended stations. Don't treat AM as an FM-only
page with different labels. Provide frequency/station-name presets, fine tuning
where supported and clear quiet/noisy/unsupported states. SONG is not needed for
the first proof; news listening and repeatable preset recall are the core.

**First visible proof:** a valid AM broadcast tune, displayed units, audible
output and saved preset all agree, including when returning from FM.

## 7. HAM HF — follow the owner's HF requirement

**Owner requirement:** HF amateur reception using the available V3. The owner
notes that V4 may perform better on HF; a hardware upgrade is not a prerequisite
of this guide, and no comparative boat test has been performed.

**Visible reference:** [ham picture](../Website-Pictures/07%20RTL-SDR%20HF%20Ham%20Radio.jpg).
Despite its filename, this picture shows **2 m / 70 cm**, NFM, a 146.940 MHz
readout, band/channel navigation, favorite star, spectrum, activity and a short
calling/simplex channel list. Preserve those layout ideas. Its frequency ranges
and FM-only controls do not satisfy the requested HF page.

**Build direction:** provide an HF band picker, precise frequency entry, coarse
and fine steps, favorites, spectrum/waterfall and browser audio. Evaluate USB
and LSB demodulation as core HF voice requirements, with AM/CW listening and
appropriate filter/bandwidth controls where the chosen backend supports them.
Show mode, bandwidth and active sampling path. Continuous tuning and fine
adjustment matter more than a fixed VHF-style channel list. A useful SSB scan
strategy/threshold needs testing; do not assume the FM squelch method transfers.

The [manufacturer's V3 guide](https://www.rtl-sdr.com/rtl-sdr-blog-v-3-dongles-user-guide/)
documents direct-sampling HF reception around 500 kHz–28.8 MHz, with driver,
antenna and aliasing considerations. Verify usable bands and mode switching on
this unit. Do not promise every HF frequency or treat a VHF antenna as proven
for HF. The pictured 2 m/70 cm reception may become additional ham band choices,
but it must not replace HF. Regional amateur band tables remain to be verified.

**First visible proof:** tune a supported HF signal, adjust the appropriate
sideband/filter and fine frequency, hear intelligible audio and show the real
sampling/mode state when returning to a VHF listening page.

## 8. Sensor Sniffer — discovery and troubleshooting workspace

**Owner requirement:** find devices even when their radio/frequency/protocol is
unknown, then investigate, decode where feasible and troubleshoot them. This
page needs both a practical device dashboard and an investigation workspace;
a list containing only already-supported sensors would not fulfill the request.

### Visible reference A: discovery dashboard

[Sensor overview](../Website-Pictures/08%20RTL-SDR%20Sensor%20Sniffer.jpg) shows a
SUB-GHZ SNIFFER header, clock, radio/decoder-running status and a large
**868.30 MHz** readout. HOPPING has a next-hop countdown. Large tiles choose 315,
433, 868, 915 or HOP across all four; each fixed-band tile displays a found count.
RX SIGNAL and ANTENNA have separate segmented bars and numeric/qualitative labels.

The device table columns are SIG, DEVICE, ID, BAND, READING, PKTS and AGE. Examples
are F007TH, TX141THBv2 and TPMS, with model/decoder descriptions beneath names,
temperature/humidity or temperature/pressure summaries, packet counts and seconds
since heard. The footer offers STOP, BACK, CLEAR, LOG OFF, SURVEY and KNOWN DEVICES.
Those bands are starting presets, not proof that an unknown device uses one.

### Visible reference B: device and decoded fields

[Device detail](../Website-Pictures/08%20RTL-SDR%20Sensor%20Sniffer%2002.jpg)
has a back-to-device header and an Ecowitt/Fine Offset WS85 model/ID heading.
Its summary gives wind, direction, rain, packet count and age. A scrollable
key/value panel shows time, protocol, model, ID, battery fields, wind direction,
average/maximum wind and flags. A raw JSON area includes additional decoder
fields, raw message data, FSK labeling, frequencies, signal/noise and counters.
The same footer is present, with START indicating that acquisition is stopped.

### Visible reference C: packet history

[Live history](../Website-Pictures/08%20RTL-SDR%20Sensor%20Sniffer%2003.jpg)
uses the same detail layout with a larger packet count, last-heard age, a LIVE
raw-packet strip and a next-packet estimate. A highlighted row compares changing
values. Below it, packet rows pair time and raw payload with decoded wind/direction/
rain and signal values. STOP replaces START while running. This supports viewing
both what the decoder reports and the bytes/events behind it.

### Visible reference D: signal and decoded instrument view

[Signal view](../Website-Pictures/08%20RTL-SDR%20Sensor%20Sniffer%20Signal.jpg)
shows LIVE CAPTURE, **914.959 MHz**, FSK, protocol/model identification and a red
REC indicator. The left upper panel is a blue waterfall with frequency endpoints
and a note identifying two FSK tones. Raw packets with time/model/ID and decoded
values sit below. The right panel turns selected data into large wind speed and
gust figures in knots, direction in degrees and a compass, rain in inches,
sensor battery/supercapacitor voltage, and a packet counter. The pictured Exodus
wind-screen label suggests a downstream use; it does not select our consumer.

### Required workflow and proposed tools

1. **Survey:** select a known band preset or a bounded custom frequency range,
   step/span and dwell. Show which frequencies were actually observed, noise,
   peaks/bursts, timestamps and time spent. A whole-band sweep is sequential;
   intermittent devices can be missed. Allow repetition and a stationary watch.
2. **Find candidates:** list unidentified signals as well as decoded devices.
   Give each candidate a local investigation ID, observed frequency/span, burst
   timing, strength, first/last seen and capture links. Do not invent a device
   model or protocol just because a peak appeared near a common band.
3. **Hold and inspect:** stop hopping on a selected candidate; zoom spectrum/
   waterfall and adjust supported gain, bandwidth, sample rate and trigger
   threshold. Keep the effective settings visible. Proposed pulse/time-domain
   views should help compare repetition, pulse lengths, modulation hypotheses
   and candidate bit/byte patterns where extraction is possible.
4. **Capture and replay:** save a bounded raw IQ/burst recording with acquisition
   settings, UTC times and notes. Replay locally without claiming live reception.
   Link raw samples, pulse/bit results and decoded events; decoded JSON alone
   does not preserve the evidence needed to investigate a failed decoder.
5. **Try and compare decoders:** report which decoder/profile and version were
   used, matched/unknown/invalid results and available integrity checks. Support
   candidate parameter changes and repeatable comparisons on the same capture.
   Structured settings must not become a browser-to-shell command interface.
6. **Troubleshoot with observations:** let the operator annotate a physical
   action they performed on the device and compare before/after captures,
   changed fields, packet intervals and observed readings. Correlation is a
   hypothesis until repeated observations support it. The SDR sends no commands
   to the device; passive replay means software analysis, never retransmission.
7. **Save a known device/profile:** retain a friendly name, protocol/model/ID
   when established, working tune/decoder settings, notes and representative
   captures. A later live view can show decoded fields and age; promoting a
   sensor into shared boat telemetry requires a separate mapping/validation step.

The upstream [rtl_433 documentation](https://github.com/merbanan/rtl_433) describes
supported-device decoding, pulse analysis, flexible decoder specifications,
saving unknown signals and replaying files. These make it a research candidate
for parts of this workflow, not a selected complete backend. Its presence would
not guarantee identification or decoding of arbitrary signals. Unknown,
unsupported, encrypted or out-of-range signals can remain unresolved; preserve
the observation and the reason instead of fabricating a reading.

### Device, logging and analysis behavior

- Detail pages need both original key/value fields and user-friendly units.
  Keep raw m/s separate from displayed knots, and unavailable battery values
  distinct from a real zero. Preserve the decoder's units and field meanings.
- Show measured signal/noise separately from any heuristic ANTENNA assessment.
  The pictured ANTENNA OK label cannot prove that the antenna is suitable.
- PKTS should have an explicit scope, such as current session or saved device
  history. AGE means time since the last valid observation. Next-packet countdown
  is an estimate from observed timing, not a promise of the next transmission.
- START/STOP controls acquisition; BACK changes view; CLEAR clears the selected
  visible/session result set without silently deleting saved captures/profiles.
  Provide a separate explicit action for deleting saved material.
- The meaning of pictured LOG OFF is ambiguous. Proposed UI: **Logging: Off/On**
  for event logging, separate from **Sign out** and from a recording indicator.
  State exactly what is being saved, where, for how long and current size.
- SURVEY opens discovery controls/results; KNOWN DEVICES opens saved profiles.
  Search/filter by band, model/ID, age and identification status. Preserve an
  investigation while viewing another device, and keep raw output bounded.
- Waveform, waterfall, live packet history and friendly instrument cards should
  select the same capture/device and make live versus replay obvious. Preserve
  packet provenance when raw and decoded panels update at different rates.
- Exports/downloads can provide selected captures and structured results with
  metadata. Define retention, size limits and access before recording; never
  enable unlimited continuous IQ storage by default.

**First visible proofs:** decode a supported sample into list/detail/instrument
views; separately discover and save an unidentified burst, annotate it, replay
it and compare a decoder attempt. Demonstrate an unresolved result without
false identification, stop/clear semantics and loss/recovery of the receiver.

## 9. Aircraft Map / ADS-B — no dedicated screenshot

**Owner requirement:** decode aircraft data received near the boat and plot
aircraft on a map relative to the boat's received GPS position. The blue Aircraft
Map/DECODE navigation tile is the only supplied visual reference for this page.

**Proposed layout:** reuse the shared status header, followed by a large map and
a linked aircraft table/details panel. Place the boat marker and aircraft markers
in one geographic view with a legend, selected-target highlight and data age.
Controls should include Start/Stop reception, center/follow boat, zoom, optional
range rings, target search/filter and show/hide recent trails. Keep the map
usable for inspection when reception is stopped, with historical state labeled.

Aircraft rows should expose available identity/address and callsign, altitude
with type/units, speed, track, vertical rate, last seen, position age and signal/
message counts where supplied. Never fill absent fields with plausible values.
Selecting a row selects the map target; selecting a marker opens the same detail.
Aircraft with messages but no valid position stay in the table without an
invented map location. A stale position must not move merely because a fresh
non-position message arrived. Call tracks/course what they are, not heading.

**Boat-relative behavior:**

- Consume the boat's designated GPS/position feed through an agreed integration;
  the hardware/source, transport and endpoint remain open. Do not substitute a
  viewer phone's location or a fixed BOATPI5 installation coordinate.
- Show own-boat fix validity, source, UTC time and age. Recenter/follow as the
  boat moves. Compute horizontal/geographic range and true bearing from fresh
  boat and target positions; label distance units and reference explicitly.
- Use north-up as the initial proposed orientation. A later heading-up view
  needs valid boat heading, or clearly labeled course-up if only COG is used.
  Relative-to-bow bearings must not be calculated from position alone.
- If boat position is missing/stale, keep valid aircraft geographic locations
  visible but mark own position stale/unavailable and suspend live boat-relative
  ranges/bearings. A manually chosen map center is not a live boat fix.
- Plan an onboard-usable basemap/cache with reviewed licensing, storage and
  update behavior. If tiles are absent, retain a clear target list and a simple
  relative plot when a valid boat fix exists. Do not silently require WAN maps.

Research local ADS-B receiver/decoder support and desired coverage, including
whether 1090 MHz reception is sufficient or 978 MHz UAT is also wanted where
applicable; the [FAA's ADS-B resources](https://www.faa.gov/air_traffic/technology/equipadsb/resources)
identify those two systems. Those choices and simultaneous coverage are unproven. Remote feeds
or network-assisted positions, if added later, need distinct provenance and WAN
status. Do not imply every aircraft overhead will be received or positioned.

**First visible proof:** replay known aircraft positions with a moving simulated
boat fix, verify displayed ranges/bearings, then lose GPS/target updates and show
the correct stale behavior. Follow with actual RF and real boat-feed tests later.

## 10. Marine AIS — receive-only backup

**Owner requirement:** the boat will have a dedicated marine AIS transceiver.
SDR AIS is a backup reception capability and may pass data to other displays or
websites on BOATPI5. The existing Digital Yacht AIS-6000/likely AIT6000 model
question remains separate; the owner has not confirmed its exact model here.

**Visible reference:** [AIS picture](../Website-Pictures/10%20RTL-SDR%20Marine%20AIS.jpg).
The green AIS Ships tile opens a compact panel with an empty readout, a
**161.975 / 162.025 MHz** pair, IDLE state and signal placeholder. Controls are
Tune by channel, Tune down/up, Scan, Seek and Stop. A second panel says to press
Scan to start decoding, and a footer reports update time/auto-refresh. The
picture contains no populated target list or map.

**Build direction:** adapt the generic pictured controls to an AIS-specific
**Start AIS reception / Stop** flow, with validated channel settings and visible
decoder/message/target status. The spectrum/channel diagnostic controls can
remain secondary. Do not make a generic seek scan the normal AIS reception
method; verify the backend's ability to receive/decode both selected AIS channels
and report actual coverage. No two-channel performance is claimed by the image.

Proposed results: a target table and detail panel with available MMSI, vessel
name/callsign, position and position age, course/speed, heading if supplied,
navigation status, last message and source. Optional ship map/range/bearing can
reuse the boat-position and offline-map conventions from page 9. Distinguish
fresh position reports from separately updated static vessel fields. Unknown
positions do not get plotted at zero; stale targets age visibly and expire
according to an agreed policy. Collision alerts/CPA are separate future scope.

**Backup and export behavior:**

- Label the source **SDR receive-only backup** and show active, paused/busy,
  device-lost or stopped. Sharing BOATPI5 means this is not an independent backup
  for loss of the Pi itself. There is no transponder transmit/configuration UI.
- Support an explicitly enabled downstream feed once its format, transport,
  destination and authentication are agreed. Candidates include an agreed NMEA
  AIS stream or shared marine-data adapter; no endpoint is selected here.
- Show export enabled/disabled, destination label, connection state, last output
  time and errors. Decoder success and export success are different statuses.
- Preserve source identity and define duplicate/own-vessel/priority handling
  against dedicated AIS and NMEA sources. Exporting to several displays must not
  create forwarding loops or change the dedicated transceiver's operation.
- Decide manual backup activation versus automatic failover with the owner and
  parent integration work. This guide does not select automatic switching or
  allow another page/scheduler to interrupt active backup reception silently.

**First visible proof:** replay valid AIS into a correctly aged target list, then
prove actual reception. Test one isolated downstream consumer, loss/reconnect
and duplicate-source handling before enabling any navigation/display feed.

## 11. Weather Satellites — receive, decode and display images

**Owner requirement:** tune and download weather satellite transmissions, decode
them and display the resulting imagery. Here, downloading the weather data means
receiving it through the SDR; internet retrieval of an existing image is a
different feature and must not masquerade as RF reception.

**Visible reference:** [satellite picture](../Website-Pictures/11%20RTL-SDR%20Satellite.jpg).
The yellow Satellite/PICTURES tile opens an idle Weather satellites panel with
a 137 MHz label. A Weather satellites (Meteor-M) section shows Satellite capture
ON and Turn off, an explanation of automatically recording useful passes and
converting them to cloud pictures, a next-pass calculation placeholder and an
empty Captures gallery. A caption mentions a connected dongle and outside
137 MHz antenna. The lower footer reports update time/auto-refresh.

**Build direction:** distinguish **automatic scheduling enabled**, **waiting for
pass**, **receiver reserved**, **actively recording**, **decoding** and **image
ready**. The picture's ON indicator cannot mean that a capture is happening now.
Provide manual target/tune and capture controls as well as an optional scheduler;
automatic capture starts only when deliberately enabled with receiver priority
and storage limits defined.

Proposed pass list: target satellite, predicted start/peak/end, maximum elevation,
frequency/mode, time zone/countdown, antenna notes and scheduled/conflict status.
Use a fresh boat position/time and dated orbit data for planning; show source age
and unavailable/stale predictions. Save the receiver settings and actual capture
times. Allow bounded manual capture when a supported target is selected, with
progress, signal/lock information where available and an immediate stop.

Capture/decoding workflow: choose or schedule a supported transmission → receive
and store bounded data → queue decoding → show success, partial result or failure
with useful diagnostics → open the produced image. Saved recordings should be
re-decodable without occupying the RF receiver, subject to Pi CPU/storage limits.
Do not promise a full or clean image from every predicted pass.

The gallery should offer timestamped thumbnails, satellite/product labels,
capture duration and decode state. Image detail needs fit-to-window, zoom/pan,
available channel/product selection, capture metadata and image download/save.
Retain partial images with a quality indication and link to their source capture.
Overlay/georeferencing is optional later work requiring its own accuracy checks.
Define retention and explicit deletion for raw captures and derived images.

Meteor-M and 137 MHz are pictured examples, not a verified current mission list.
Research operational satellites/signals, suitable antennas, decoder support,
orbit-data availability and ARM64 capacity at implementation time. Preserve a
working offline image gallery and disclose when fresh orbit data cannot be
obtained; a network outage is different from a radio reception failure.

**First visible proof:** decode a known permitted recording and view/download its
image with provenance, then perform a bounded real capture. Separately verify
schedule conflict, cancellation, stale-position/orbit data and disk-full behavior.

## 12. NAVTEX — maritime text inbox

**Owner requirement, 2026-12-12:** add a separate NAVTEX tab and temporary page;
radio configuration follows later. No supplied picture. Follow the existing navy
panels, colored navigation, clear status labels and accessible controls.

**Current placeholder:** `/navtex`, with a text-bulletin icon, unavailable receiver/
decoder state, disabled Start/Stop and an empty message inbox. Reference frequencies
are labelled as references, never confirmed tuning. No fabricated text bulletins.

**Future build:** station/frequency selection, explicit reception, decoded/raw text,
station/subject/serial, message age and quality; search/filter and saved messages.
Use clear partial/corrupt/duplicate states and retain repeat observations. Reused
station letters and serials must not merge unrelated bulletins. Define critical
categories and serial-00 handling before enabling filters. Downloads/retention are
bounded. MF/HF sampling and the antenna are unverified, especially at 490/518 kHz.

**First proof:** known text recordings, malformed/incomplete envelopes, repeat and
serial reuse, escaping, persistence, stale data and unavailable decoder; then
bounded owner-authorized RF reception. This shared receiver makes no certification
or uninterrupted safety-monitoring claim. See [format research](research/navtex-and-weather-fax.md).

## 13. Weather Fax (HF) — radio chart gallery

**Owner requirement, 2026-12-12:** a separate HF Weather Fax tab and temporary page;
actual radio setup follows later. No supplied picture; reuse the site's panel and
gallery conventions without sample charts suggesting received data.

**Current placeholder:** `/weather-fax`, chart icon, pending receiver/decoder,
disabled capture/Stop and an empty gallery. Station frequencies and schedules are
not configured. The normal shared audio player remains independent.

**Future build:** dated station/UTC schedule selection, published RF frequency and
actual USB/decoder offset shown distinctly, bounded capture and stop/progress.
Show waiting, recording, phasing/decoding, partial image, complete image, interrupted
and failed states. Gallery/detail supports fit/zoom/pan, slant/alignment correction,
download and replay. Preserve original capture and decoder settings, chart issue/
valid time separately from reception time, and each derived image's provenance.

Optional scheduling requires explicit enablement, storage preflight and receiver
conflict policy. Saved charts remain viewable offline; online chart imports must
be labelled separately from received HF products and direct satellite images.
**First proof:** a known recording yields an identifiable chart, including offset,
line-rate/alignment and partial/failure checks, then an authorized real capture.
The [research note](research/navtex-and-weather-fax.md) records format references;
no decoder or live station is selected by this placeholder work.

## Shared data and validation direction

Keep receiver state, audio, spectrum, decoded events, positions and recorded
artifacts as distinct data types. At minimum the UI needs confirmed tune/mode
and task owner; plot time/span/measurement units; event source/observation time/
validity; own-boat and target fix ages; and capture size/settings/decoder version.
Store UTC observation/receipt times and show a clear local-time convention.
Define persistence, limits and stale thresholds with the eventual backend, not
as untested numerical values copied from the pictures.

| Priority / build slice | Visible outcome | Evidence to collect |
| --- | --- | --- |
| Foundation + page 1 | Honest dongle/status states and shared receiver controls | USB identity, ownership, absence/busy/error and bounded survey |
| Pages 2 and 3 first | Marine VHF and weather listening with usable controls | Audio on client devices, channel plans, scan/seek/stop and interruptions |
| Pages 4–6 | Aircraft voice and separate FM/AM experiences | Correct modes/units, presets, regional steps and persistence |
| Page 7 | Actual HF listening rather than a copied VHF ham page | V3 sampling, antenna, sideband/filter and fine-tuning proof |
| Page 8 in stages | Known decoding plus unknown-signal investigation | Reproducible capture/replay, honest unresolved results and bounded storage |
| Page 9 | Aircraft map tied to moving boat GPS | Synthetic/replay geometry, stale GPS/targets, offline view, then RF |
| Page 10 | Backup AIS targets and optional downstream delivery | Actual channel coverage, source/duplicate handling and isolated export |
| Page 11 | Recorded/decoded weather images and optional scheduling | Replay decode, real capture, conflict/storage/failure behavior |
| Page 12 | NAVTEX text inbox and saved bulletins | Envelope, duplicates/filters/age, replay, then verified MF/HF reception |
| Page 13 | HF fax capture, chart gallery and replay | Offset/line rate/alignment, partial images, retention, then RF chart |

This is a proposed delivery sequence after the owner's marine-radio priorities;
the owner may reorder later slices. Test layouts on desktop, tablet, phone and
the intended TV browser. Validate offline operation, stream reconnect, multiple
viewers, invalid input, task cancellation and saved settings alongside each slice.
Do not postpone stale/error states until the end of visual implementation.

## Decisions still open

Backend/framework, build/runtime versions and licenses; exact antenna/filter
setup and V3 performance; published regional band/channel data; audio transport;
receiver/user priority and automatic-task policy; SDR login/TLS bindings; boat
GPS source and heading availability; map data/library/offline packaging; decoder
selection (including NAVTEX and HF fax) and export contracts; recording limits
and retention; supported active satellite signals and orbit-data updates. SONG, FIND, LOG OFF, reception scoring
and update checking need the meanings proposed above reviewed during implementation.

This guide chooses neither runtime packages nor a deployment architecture. See
[requirements](requirements.md), [integration boundaries](integration.md) and
[roadmap](roadmap.md) for the surrounding work. All inputs/exports remain
unconfigured; no BOATPI5 or navigation service changes were made for this review.
