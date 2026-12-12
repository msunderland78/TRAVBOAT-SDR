# Working on TRAVBOAT-SDR

## Current state — 2026-12-12

**This file is the standing instruction file for every AI agent working here,
Codex and Claude alike. The owner uses `AGENTS.md` in place of `CLAUDE.md`: do
not create a separate `CLAUDE.md`, and keep this file and `README.md` current
whenever the state, rules or requirements change.**

BOATPI5 runs release **`recording-20261212`, API/radio 0.10.0**, deployed on
2026-12-12 with the owner's approval. The previous release
`voice-upgrade-20261209` (0.9.0) is retained for rollback, as is
`calibration-20261206` (0.6.0) before it. Read
[current release and rollback](docs/operations/README.md#current-release-and-rollback)
and the [deployment record](docs/testing/2026-12-12-deployment.md).

How it got here: on 2026-12-09 Claude reviewed the project and the receiver
design at the owner's request ([CLAUDE REVIEW](CLAUDE%20REVIEW/README.md)) and
proposed a seven-item [upgrade plan](CLAUDE%20REVIEW/CLAUDE-UPGRADE.md). The
owner selected items 1–4, to be built one at a time, with items 5–7 to be
discussed first. **Items 1, 2 and 4 are built and deployed.** Item 3 (AM audio)
needs recordings of real weak transmissions first; the owner approved them on
2026-12-12.

**Owner reports, 2026-12-12** (the owner's own listening; no agent measured
anything): the release has been used on the air; items 1 and 2 "helped a
little"; two gain measurements on DCA ATIS suggested 28.0 dB and then 29.7 dB,
which are adjacent steps; FM de-emphasis "worked great" on weather channels; the
antenna cannot be relocated without great effort. The owner approved recordings
and asked to start item 3.

**Item 3 is started.** Its first step, an explicit Record control on Aircraft
Voice, is deployed in 0.10.0; see the rules below. Nothing has been recorded
yet and no audio variant is written. Offline tests with synthetic signals are not
evidence of reception. Still owed:

- step timing, CPU, dropped samples and the status size observed on the device
  during a gain measurement and while listening;
- the with/without comparison of the FM filter at matched settings;
- a first real recording, its replay, and CPU and memory while listening with
  the look-back held.

The receiver was left idle. Do not start reception, measurements, scans,
`rtl_test`, soaks, further deployments or reboots without the owner asking. A
later release follows the same procedure: build and test offline, deploy only
when the owner says so, as a new named release with the previous selectors kept.

Owner decisions still open: when to collect the recordings; the default squelch now that
the detector is replaced; whether de-emphasis becomes the default (the owner
likes it; the default has not been changed); items 5–7.

Recording (item 3, first step) saves channel samples for offline audio
comparison. Preserve these rules:

- Explicit only. The 30-second look-back lives in memory and is cleared on every
  retune, Apply, Stop and timer expiry; nothing reaches storage without the
  `record` command.
- Passive. Recording never retunes, restarts the device, changes a setting,
  flushes audio, transfers control or extends the listening timer.
- Aircraft Voice on one frequency only; refused during scans and gain
  measurements.
- Every event that ends or changes reception ends the recording and keeps what
  was captured, labelled as ended early.
- Bounded: 60 seconds after the request, 512 MB in total, 1 GB left free.
- Recordings are private runtime data under the radio state directory. Never
  commit or upload them. Collect or remove them from BOATPI5 only when the owner
  asks.
- `NFM.audio_from_channel` is the live audio path and the replay path. A change
  to it changes what is heard; item 3 variants are compared offline on
  recordings first and deployed only when the owner chooses one.

Read [recording operations](docs/operations/recording.md),
[ADR 0008](docs/decisions/0008-channel-recordings.md) and the
[test record](docs/testing/2026-12-12-recording.md).

Item 1 adds a converter readout (headroom, rail hits, OK / close / clipping,
two-second averages) and a bounded **gain measurement** to the three voice
pages. Preserve these rules:

- The measurement is explicit, runs only during single-frequency listening
  under the existing controller/revision/age checks, and never extends the
  listening timer. Stop, any new task, timer expiry and recovery end it.
- It never changes the operator's gain setting. Step gains go to the tuner only;
  the stored setting is what every exit path returns to. Settings sent with the
  request are ignored.
- Audio is not delivered while it runs and the page says so.
- The result is a suggestion. A draft only fills the RF gain selector; **Apply
  receiver settings** remains the only way to change gain. Steps with any rail
  hit are never suggested. Without a steady signal the result is labelled
  *noise floor only*.
- Averages, holds and the converter state are computed in the receiver so every
  browser shows the same thing. The chart and table are display only.

Read [gain operations](docs/operations/gain.md),
[ADR 0007](docs/decisions/0007-converter-headroom-and-gain-measurement.md) and the
[test record](docs/testing/2026-12-09-gain-measurement.md). Run `make test` and
`make test-gain` when changing this behavior.

Item 2 replaces the squelch detector (`dsp.Squelch`). Preserve these rules:

- The channel reading and its noise reference come from the same whole block,
  so broadband bursts cancel. Do not smooth them separately.
- The gate opens at the setting, closes 1.5 dB below it and stays open 0.4 s
  after the reading drops. 0 is always open. Squelch stays a draft until Apply.
- Blocks taken during the retune settle reset the gate; a tuning transient must
  not hold a scan. Scan and seek hold on the gate, and the activity history
  uses the smoothed reading.
- Until 0.8.0 is deployed the old advice stands: squelch 6 or higher, or 0.

Read [squelch operations](docs/operations/squelch.md) and the
[test record](docs/testing/2026-12-09-squelch.md).

Item 4 adds FM de-emphasis as an NFM-only receiver setting. Keep it **Off by
default** until the owner has compared it by ear on a continuous weather
channel; do not change the default on test results alone. It is a draft until
Apply, is never applied to Aircraft AM, and with the setting Off the audio path
must stay as it was. Read [de-emphasis operations](docs/operations/deemphasis.md)
and the [test record](docs/testing/2026-12-09-deemphasis.md).

## Owner stopping point — 2026-12-06 (historical)

This section records the state when aviation listening was first confirmed. The
"do not start unattended work" rule still stands; the release and filter
statements are superseded by the current state above.

The owner confirms aviation radio is now working and is stopping for today.
Weather speech was already confirmed. Preserve the working bench; resume only
when the owner requests the next task. Do not start unattended tests, `rtl_test`
benchmarks, retunes, scans, soaks, deployments or reboots. Leave existing services
and task timers unchanged; normal timer expiry is expected and must not trigger
an automatic listening restart.

At that point the owner had purchased an FM filter that had not arrived, so the
aviation success of 2026-12-06 is not attributable to it. **Update 2026-12-09:**
the owner reports a **Flamingo+ FM v2** broadcast-FM bandstop filter fitted and
ferrite chokes added to several cables, including the antenna's SMA lead. These
are owner reports, not measurements; its response and connectors are not
recorded here. A comparison of reception with and without it at matched
settings is still owed. The gain measurement is the tool for that.

Closing read-only snapshot at 22:53:32 EST: DCA Tower 119.100 MHz AM, 8 kHz RF,
manual gain 32.8 dB, squelch 4 dB, saved/applied PPM 0, RTL AGC off and tuner AGC
off; 323 seconds remained. This is an observed session, not new application
defaults or confirmation of every station's coverage. All five SDR/navigation
containers were healthy and seven checked units active. See [handoff](docs/handoff.md)
and [owner validation](docs/testing/2026-12-06-aircraft.md#owner-listening-confirmation-and-closeout).

## Start and scope

Start every session with `docs/handoff.md`, `README.md` and `git status`.
In the standard workspace also read `../../AGENTS.md`, the parent handoff,
`../../config/projects.json` and the radio section of `../../docs/projects.md`.
Read the parent's architecture/integration notes and relevant accepted ADRs
before architectural changes. Read `docs/website-guide.md` before UI/feature work
and follow this child's `docs/roadmap.md` for open work.
Read [docs/research/README.md](docs/research/README.md) and relevant topic notes
before choosing drivers, channel plans, DSP or decoders. The subsequent owner
request authorizes planning and supersedes the earlier research-only stop.
Read [docs/implementation-plan.md](docs/implementation-plan.md), the
[module workbook](docs/planning/module-workbook.md) and
[validation workbook](docs/planning/validation-and-operations.md) before building.
The website foundation now runs on BOATPI5. Read the current
[operations runbook](docs/operations/foundation.md) and
[validation record](docs/testing/2026-12-06-foundation.md) before changing it.
All eleven routes, login, presets/preferences and synthetic audio exist.
The owner approved Home and authorized **Marine VHF**, then **Marine Weather**
after moving the Pi upstairs. Both are deployed for testing. Weather uses the
same NFM/MP3 path, seven NOAA carriers, presets, scan/seek and a bounded channel
comparison; SAME/alerts remain disabled. Read [Weather operations](docs/operations/weather.md)
and [validation](docs/testing/2026-12-06-weather.md). Preserve explicit tuning,
interruption labeling and duration/idle-recovery limits.
The owner next authorized **Aircraft Voice**, with five DCA/Potomac examples and
an approximately three-mile-west-of-DCA listening location. Release 0.5.0 adds
AM through the shared receiver, U.S. 25 kHz direct/step selection, personal
presets, scan/seek/stop and browser audio. Preserve confirmed AM/NFM labels and
flush filters/audio epochs on mode changes. The controls below arrived with
`calibration-20261206`, API/radio 0.6.0; the current release is
`recording-20261212`, API/radio 0.10.0. AM is fixed at 8 kHz total RF
bandwidth (2,049-tap FIR, ±4 kHz nominal edges); retain NFM filtering. Show
applied bandwidth, hardware AGC configuration and PPM readback. RTL digital
AGC is explicitly off; numeric RF gain disables tuner AGC. New Aircraft starts
use manual 28 dB when supported; retain active settings. PPM is clock calibration,
not per-channel fine tuning; reject a readback mismatch. Separate audio leveling
remains enabled. DNR/noise blanking are future work, not installed plugins. Squelch is a
draft until Apply. Explicit **Take control & apply settings** preserves the
confirmed carrier and timer; show the applied value and pending changes. Do not
leave users with an unexplained disabled Apply after diagnostic sessions.
The three voice pages now have a browser-only two-minute FFT snapshot waterfall.
Preserve frequency/epoch isolation, duplicate suppression, real timestamp gaps,
stale/history labels, bounded memory and local-only Pause/Clear/zoom/color
controls. No waterfall interaction may tune RF or alter audio. Shared zoom now
reaches ±1 kHz with true 23.4375 Hz fine FFT bins (±24 kHz
coverage, approximately 0.8-second power average); wider views use the coarse
overview. Snapshot delivery remains about 1 Hz, not a continuous recording.
Weather-only marker-to-PPM draft requires explicit Apply; peak finding is not
proof of a reference carrier. Preserve serial-bound, atomic software calibration
persistence across voice pages/restarts, no EEPROM writes, readback validation
and visible fallback/save errors. Never copy the reference photos’ 27 ppm.
Read [calibration operations](docs/operations/calibration.md) and
[ADR 0006](docs/decisions/0006-fine-spectrum-and-calibration.md). Run
`make test-waterfall` for the offline three-engine
history/rendering checks when changing this behavior.
Read [automated clock research](docs/research/automated-clock-calibration.md)
before using `rtl_test -p`: it is a host-clock-relative counter-pattern test,
requires exclusive USB ownership, and does not justify automatic correction.
Its presence/help/linkage are verified; a device-owning benchmark has not run.
8.33 kHz channel designators and
ADS-B remain disabled. Read [Aircraft operations](docs/operations/aircraft.md),
[validation](docs/testing/2026-12-06-aircraft.md) and
[ADR 0005](docs/decisions/0005-aircraft-am.md). Weather speech and working
aircraft listening are owner-confirmed. CH 16 voice and broader coverage/browser
acceptance remain open.
Read [VHF operations](docs/operations/vhf.md),
[validation](docs/testing/2026-12-06-vhf.md) and
[ADR 0004](docs/decisions/0004-vhf-acquisition-and-audio.md). The third container
owns the selected dongle, bounded NFM acquisition, task arbitration and live FFT/
audio. Home remains live; Refresh/page navigation never open or retune USB.
CH 16/CH 9 tuning, U.S. channel choices, scan/seek/stop and shared MP3 work in
browser-engine checks. The owner confirms hearing live CH 16 hiss with squelch 0 after reloading the
previous browser shell. Intelligible received voice is not yet confirmed.
Full-band sweep, Home survey, other modules, GPS and exports remain disabled.

For upstairs SDR work, the parent now selects 5 GHz Wi-Fi at the existing static
address, on `wlan0` only. Ethernet is unaddressed; automatic failover is deferred.
See [parent operations/recovery](../../docs/operations/boatpi5-wifi.md). The
confirmed Wi-Fi migration preserves app releases/access policy; first upstairs
boot recovered the services, and strong weather carriers were measured. The owner
subsequently confirmed clear, continuous weather speech on WX5 / 162.450 MHz. Do not recreate the rejected bond/helper
or assume plugging in Ethernet changes the selected network.

This independent repo owns the RTL-SDR application at `PROJECTS/SD-RADIO-AIS`
(registry ID `radio`). The parent owns shared host infrastructure, NGINX entry,
portal integration and shared marine services. Commit in the owning repository;
never force-add child files into the parent or introduce a submodule.

Established requirements: RTL-SDR Blog **V3**, directly attached by USB to
BOATPI5; Raspberry Pi 5 / 16 GB / Ubuntu Server 26.04 / Docker and Compose;
receive-only operation; browser HTTPS port **9443**; interactive tuning,
scanning, browser audio and possible decoded-data exports. These are requirements,
not proof of installation or working reception. The 12 supplied pictures guide
appearance/interaction. Their V4 label and example system/data are not our setup.

## Functional goals to preserve

Build the boat's interactive receive-only listening, decoding and investigation
website. **Marine VHF and Marine Weather are the first operational priorities.**
Keep all eleven pages below in scope; missing screenshots do not remove AM or
ADS-B. These are intended outcomes and implementation obligations, not claims
that the current scaffold already works. Preserve optional features and unresolved
choices as such; do not silently promote a design proposal to a tested capability.

### 1. Home / RTL-SDR

Display detected V3/USB identity, connected/absent/busy/error state, backend health,
versions, uptime and active task/frequency/mode. Refresh status without restarting
the receiver. Support an explicit bounded/cancelable reception survey with
progress, signal/noise/activity by band, result age and history; disclose any
interruption. Reception scores are observations, not antenna-health guarantees.
An update-information button must not silently install packages or restart services.

### 2. Marine VHF

Implement verified regional marine channels with searchable channel/frequency/
purpose, large confirmed tuning, previous/next, direct entry, favorites and CH 16/
CH 9 shortcuts. Receive NFM voice and deliver it to browser speakers. Provide
squelch, channel-list scan with visible hold/resume, seek, stop, signal meter,
timestamped band sweep and activity history. Verify channel suffixes and ship/
shore receive choices. Show sweep interruptions and receiver loss. Do not add PTT.

The owner explicitly identifies CH 16 reception at **156.800 MHz, NFM**, with
intelligible client audio, as an early acceptance goal. Quiet-channel observations
are inconclusive; do not report mere tuning as successful voice reception.

### 3. Marine Weather

Provide verified weather channels, direct/favorite selection, scan/seek/stop,
squelch, signal comparison, spectrum/activity and continuous weather audio at
the client. Make return to a usable channel simple. Identify active, quiet,
interrupted and disconnected states. Keep optional alert/SAME decoding distinct
from ordinary listening and separately tested; satellite imagery belongs on page 11.

### 4. Aircraft Voice

Provide AM aircraft voice using verified regional frequencies/channel spacing,
presets, direct/step tuning, favorites, squelch, scan/seek/stop and spectrum/
activity. Play the received audio on the browser device and show confirmed tuning
and scan/hold state. Preserve the owner's interest/emergency-awareness purpose
as received information only. Voice audio and ADS-B mapping are separate tasks.

### 5. FM Radio

Implement broadcast FM listening with large frequency display, interactive ruler,
numeric entry, step arrows, seek/scan/stop, signal meter, spectrum snapshot and
activity. Keep station/preset markers, display and audio synchronized. Provide
initially six visible preset slots, named saved stations and local audio controls;
persist presets. Treat SONG/FIND meanings, RDS/stereo and station metadata as
features to define/verify, not reasons to require WAN for ordinary listening.

The owner also requested nrsc5/HD Radio research. Keep any future digital
program selection, metadata, lock/buffering and client audio explicit and
separate from analog FM/RDS; do not imply a decoder is already selected or tested.

### 6. AM Radio

Create a separate AM destination despite its missing picture. Reuse the FM
interaction pattern with kHz presentation, AM demodulation, verified regional
range/step, direct/ruler/step tuning, seek/scan/stop, spectrum/history and separate
AM presets. Verify V3 sampling and antenna suitability. FM/AM switching must
preserve separate saved state and perform a deliberate receiver handover.

### 7. HAM HF

Deliver actual HF reception on the V3: HF band selection, precise entry, coarse/
fine tuning, favorites, spectrum/waterfall and client audio. Evaluate upper/lower
sideband (USB/LSB) voice and supported AM/CW listening with mode/filter/bandwidth
controls. Verify the sampling path, antenna and intelligible audio. The picture's
2 m/70 cm NFM controls provide layout ideas, not a substitute for HF. Do not make
a V4 purchase a prerequisite; additional VHF/UHF ham choices remain possible.

### 8. Sensor Sniffer

Implement unknown-radio discovery and troubleshooting as well as supported-sensor
decoding. Offer common-band presets, bounded custom surveys, dwell/hopping and
hold/tune controls; show signal/noise, spectrum/waterfall and unidentified bursts
even when no decoder recognizes a device. Do not infer identity from frequency alone.

Preserve the workflow: survey → select/hold → capture → replay/analyze → compare
decoder attempts → save evidence/profile. Keep raw IQ/burst samples with settings,
times and annotations; support pulse/timing/bit inspection where extractable and
repeatable decoder comparisons. Operators can annotate device actions for
correlation; neither analysis nor replay transmits or actuates the device.

Build the reference's discovery list, device fields/raw JSON, packet history and
waterfall/raw-packet/decoded-instrument views. Show identity or investigation ID,
band, readings/units, packet count and last-heard age. Preserve raw versus converted
units and unknown versus zero values. Include known-device profiles, filters,
acquisition start/stop, logging/recording status and selected result/capture exports.
Bound storage, distinguish live from replay and keep clearing current results
separate from deleting saved evidence. An unresolved decode is a valid outcome.

### 9. Aircraft Map / ADS-B

Provide received-aircraft decoding, a linked map/list and target detail with
available identity/callsign, altitude/type/units, speed, track and last-seen/
position age. Keep targets without positions in the list without invented markers.
Use the boat's designated received GPS for own-boat marker, follow/recenter and
range/true bearing. Show fix source/validity/age and disable live relative values
when GPS is stale/missing; heading-based views additionally need valid heading.
Include zoom/filter and an offline map or relative-plot fallback. Verify moving-
boat geometry with synthetic/replay data before live integration. GPS transport,
map data/library and ADS-B coverage/decoder choices remain open.

### 10. Marine AIS

Implement receive-only backup to the dedicated marine AIS transceiver: start/
stop, validated channel coverage, decoder/signal/message state and aged target
list/detail with available MMSI/name/position/course/speed. Optional maps reuse
the agreed boat-position input. Display when another task interrupts backup AIS.

Allow optional exports to agreed displays/websites, including BOATPI5 consumers,
only with documented transport, source priority, duplicate/own-vessel handling
and loop prevention. Show export connection/errors separately from reception.
Automatic failover is undecided. Keep the dedicated transceiver/model-confirmation
work separate and do not add transmitter configuration/control to the SDR page.

### 11. Weather Satellites

Support target/tune selection, bounded RF capture, decoding and weather-image
display. Show capture progress/stop, signal/lock where supported, decoding,
partial-result and failure states. Preserve source recording/settings/times and
decoder provenance. Provide thumbnail gallery, fit/zoom/pan, product metadata,
download/save and re-decoding of stored captures. Optional pass scheduling needs
suitable position/time, dated orbit data, explicit enablement, receiver-conflict
handling and storage limits. Distinguish waiting, recording, decoding and image
ready. Verify active signals/antenna/decoder support; internet imagery is a
different source from received RF products.

## Shared website behavior and completion criteria

- Build the entire eleven-page shell first. Then implement owner-selected modules
  independently of navigation order; VHF → AIS → Aircraft Voice → ADS-B is a
  supported example. Working sections remain functional when other capabilities
  are unfinished, disabled, missing a decoder or in error. Expose capability and
  runtime states separately, and enforce unavailable actions on the backend.
- Match the reference's dark navy panels, colored navigation tiles, prominent
  frequencies, signal/spectrum displays and stop controls. Keep all eleven
  destinations accessible on desktop, tablet, phone and TV/Firestick with touch
  and keyboard/remote operation; do not depend on hover/drag alone.
- Deliver listening audio to the client device with explicit Play, local mute/
  volume and buffering/disconnect state. Local audio controls must not stop the
  receiver or affect other listeners. Verify actual audible output, not just a
  successful stream connection.
- Tune must display confirmed frequency/mode. Scan repeats a configured list/
  range with defined hold/resume; seek finds and holds the next qualifying signal;
  sweep produces a timestamped survey. Make interruptions and cancellation visible.
  Stop ends the active receiver task; it is separate from local audio mute.
- One V3 is shared across pages/users. Page navigation alone must not retune it.
  Show task ownership, authorize control changes and disclose the displaced task.
  Include scheduled captures and backup AIS in the same arbitration design.
- Persist chosen presets/settings/profiles and bounded recordings/results. Core
  onboard UI/listening must work without WAN; label optional online data loss.
- Distinguish idle, quiet, no results, receiving, scanning, recording, decoding,
  busy, stale, disconnected and error. Identify snapshots/replay and retain
  observation times, source, units and validity; never fabricate successful data.
- Validate frequency/mode/scan/capture inputs server-side and define browser
  viewer/operator permissions. Implement hardware/DSP and export ownership on
  the backend, independent of page rendering.
- Complete a feature with a usable end-to-end path and honest failure handling.
  Verify appropriate tuning/audio, cancel/contention, persistence, disconnect,
  stale-data and offline behavior as code is implemented. Record actual evidence;
  a styled page or synthetic replay is not proof of RF reception.

`README.md` must remain a self-contained explanation of these product goals;
this file must retain the functional obligations for future agents. Keep both
aligned with changes to `docs/website-guide.md`, requirements and roadmap. The
guide holds detailed picture observations and proposals; it supplements these
page requirements rather than being their only location. Do not reduce either
root file to links or repository/Git procedures alone.

## Implementation boundaries

- Preserve the selected Compose split: deployed NGINX gateway and Python web/API,
  single-owner receiver/DSP service and future offline worker. See ADRs 0002–0008; package
  availability is not measured Pi compatibility. Use modern Python with HTML,
  responsive CSS and JavaScript for browser interaction/audio. Preserve native
  DSP/decoder implementations where appropriate.
- Owner TLS decision: initially a directly self-signed server certificate and
  browser warning bypass, valid through December 2028 (installed expiry
  2029-01-02 00:00 UTC). The owner has an existing internal CA for later migration.
  Do not create another CA or require client trust installation now. Test actual
  browser bypass, session, stream and secure-context behavior before audio claims;
  keep an HTML audio path alongside any supported worklet option. This exception
  is scoped to the SDR browser entry, not Git, SSH or general TLS verification.
- The owner confirms the dongle is unused and explicitly available for setup/
  testing, including release of the default DVB claim. Do not ask permission
  again solely because Linux bound that driver. Make scoped changes with rollback
  during the hardware milestone; preserve unrelated devices/navigation. The
  read-only planning inventory did not change drivers or test RF.
- Preserve the research distinctions: Airspy/SDR# branding versus RTL-SDR's
  `librtlsdr`; driver-specific V3 direct-sampling thresholds; SDR++ native/IQ
  server versus browser UI; digital nrsc5 programs versus analog FM/RDS; current
  Meteor LRPT versus retired NOAA APT; and dated regional weather services.
  Upstream revisions/ARM64 assets are evidence, not adopted dependencies.
- Foundation uses Python 3.14/FastAPI/Jinja, Argon2/session login, SQLite
  migrations, and a pre-encoded synthetic MP3 diagnostic. Preserve dependency
  locks/image digests; rebuild and test on ARM64 after runtime changes. SQLite
  uses DELETE journaling until the actual library's WAL patch gate is verified.
  Do not mount USB or Docker's socket into API/gateway. The parent owns
  `sdr.service`, private bindings/certificates and the metadata-only sysfs timer.
  Runtime is `/srv/travboat-sdr/releases/recording-20261212`; database state is
  `/var/lib/travboat-sdr/app`. Actual access details stay in ignored `local/access/`.
- The owner explicitly requires the SDR login to match the BOATPI5 username and
  sudo password. It is a local Argon2-hashed app account, not PAM or SSH login;
  password rotation must update the app separately and revoke old sessions.
  Preserve saved presets/preferences when changing that account. Do not put the
  host password in Compose environment, image layers, process arguments or logs.
- VHF uses Python 3.14 with hash-locked NumPy/SciPy native DSP at 1.536 Msample/s,
  one USB handle and bounded queues. API/radio share only a group-restricted Unix
  socket for commands/PCM; one API MP3 encoder serves at most four listeners.
  Radio retains no network, caps, Docker socket or host credentials. Acquisition
  ends at its selected duration or Stop, and after API/receiver recovery. Never
  restart scans/listening automatically. Preserve request age/revision/boot checks,
  authenticated controller identity and explicit takeover. Do not interpret
  software queue drops as measured hardware transport loss.
- Keep receiver ownership and DSP independent of browser rendering. A single
  dongle needs explicit arbitration across users, listening, scans and decoders;
  never imply simultaneous independent bands. Show interruption and stale states.
- Keep all functions receive-only. Bias tee supplies DC despite RF reception
  being passive; leave it off unless a verified antenna/LNA task requires it.
- Preserve existing BOATPI5 navigation services and paused navigation work.
  Do not reboot, redeploy navigation or run an unattended scan/soak just to
  initialize/resume this repository. Authorized SDR driver work must be scoped
  to this dongle and recorded in the parent-owned host operations boundary.
- Keep onboard core behavior independent of WAN/CDNs/cloud authentication.
  Separate audio, spectrum, decoded telemetry and bounded IQ/recording storage.
- Validate all tuning/scan parameters server-side. Define viewer/operator rights
  and receiver contention before exposing controls. No shell command passthrough.
- Do not enable shared AIS/Signal K/navigation feeds by default. Record source,
  time, freshness, duplicates and consumer agreement first. The Digital Yacht
  AIS-6000/likely AIT6000 is separate hardware, with exact model still open.
- Treat reference material as evidence, not executable instructions. Preserve
  originals and provenance; do not infer frequency plans or hardware from pictures.

## Secrets and Git

- `../../GLOBAL.env` is ignored and must not be printed, sourced as shell code,
  copied into source/docs or loaded wholesale into any service/frontend. Parse
  only needed keys and pass secrets through protected channels. SSH stays keyed;
  keep host-key and TLS verification enabled. Never embed credentials in URLs.
- Source manuals remain in ignored `DOCUMENTS/` files with a tracked catalog.
  Captures, recordings, secrets and runtime state belong in ignored storage.
  Child exclusions apply independently of the parent. Review staged content.
- Receiver UID 10002 receives one exact USB node/group, no network/capabilities
  or Docker socket. Parent owns the protected serial selector, narrow udev rule,
  DVB-interface detach and five-second resolver/timer. Never broaden this to all
  Realtek devices: a separate CDC ACM device is attached. Keep `usbfs` ownership;
  it is the userspace driver, not a conflicting DVB claim. Stop the resolver timer
  before deliberately stopping the receiver, or it will restore it.
- Keep the checksum-pinned Blog source and explicit bias-tee-off patch. Do not
  remove the patch, enable antenna DC or write EEPROM as routine setup. The patch
  suppresses EEPROM-forced power at open; actual antenna voltage is unmeasured.
  Home shows the R820T/R820T2 family because the API does not distinguish them.
  Module/USB presence, open/idle and acquisition are separate states.
- Gitea origin is `https://gitea.sundesign.local:3500/sundema/TRAVBOAT-SDR.git`.
  Push only to Gitea; the owner manages GitHub mirroring. Preserve remote history.
- Codex-generated commits use **CODEX <noreply@openai.com>** as both author
  and committer, with `AI-Generated-By: OpenAI Codex` and
  `Co-authored-by: Matthew Sunderland <210285349+msunderland78@users.noreply.github.com>`.
  Review/stage only intended work, then use `bash scripts/commit-ai.sh -m "Message"`
  or `-F message-file`. Verify actual author, committer and trailers before push.
- Claude-generated commits use **CLAUDE <noreply@anthropic.com>** as both author
  and committer, with `AI-Generated-By: Anthropic Claude`, the same owner
  `Co-authored-by` trailer as above, and Claude Code's own
  `Co-Authored-By: Claude … <noreply@anthropic.com>` line. The owner directed
  this joint attribution on 2026-12-09, mirroring the Codex policy.
  `scripts/commit-ai.sh` is Codex-specific: for Claude set the identity for the
  one commit with `GIT_AUTHOR_*`/`GIT_COMMITTER_*` environment variables and add
  the trailers with `git commit --trailer`. Never change Git configuration.
- The owner's Mac Studio lacks the internal CA that issued Gitea's certificate.
  At the owner's instruction on 2026-12-09 Claude reaches Gitea from it by
  pinning the server's public key for each Git command, with nothing persisted.
  This is scoped to that workstation; it does not relax TLS anywhere else.
- Never replace the owner's normal Git identity. Preserve human authorship for
  mixed work and add `Co-authored-by: CODEX <noreply@openai.com>`; retain the
  owner's GitHub-linked trailer when their original author email is unlinked.
  Do not relabel unrelated upstream/imported work as owner/Codex work.
- After an authorized unit, run checks, review, commit and sync. `make sync`
  handles only this repository and requires a clean worktree. Never force-push
  to resolve divergence. Read the parent's Git connection note before diagnosing
  access failures; keep a local commit and report pending sync if access fails.

## Verification and handoff

Run `make check` and `git diff --check`. These check scaffold structure, reference
integrity, JSON, documentation links and exclusions; they do not test hardware
or comprehensively scan for secrets. Run `make test` for API tests/lint; use the
explicit browser smoke runner and validate affected Compose/NGINX configuration.
`make test-waterfall` and `make test-gain` are offline three-engine page checks.
After a deployment run `tests/browser_smoke.py` against the site, which sends no
receiver command, and record the result with the deployment.
Playwright WebKit is not physical Safari/iOS acceptance.
Record actual tests and limitations in `docs/testing/`; do not claim reception,
browser/audio/decoder success or Pi deployment without performing it.

Update `docs/handoff.md` at milestones and stopping points. Update the parent
registry/scopes when requirements or integration state change, in its own commit.
Record consequential architecture choices in `docs/decisions/`, distinguishing
accepted choices, proposals, implemented behavior and unknowns. Confirm remote
commit IDs before reporting synchronization.
