# TRAVBOAT-SDR

Receive-only radio and decoding for TRAVBOAT, using an **RTL-SDR Blog V3 USB
dongle connected directly to BOATPI5**. The goal is an interactive website at
**`https://<BOATPI5-host>:9443/`** that follows the supplied
[Website-Pictures](Website-Pictures/README.md), tunes and scans supported radio
bands, plays received audio through the browser device's speakers, and can
eventually share decoded AIS or other data with agreed consumers.

**Status: Marine VHF, Weather and Aircraft listening are deployed on BOATPI5. Current release `marine-pages-20261212`, API 0.10.1/radio 0.10.0, deployed 2026-12-12.**

**Current state — 2026-12-12.** The owner has used the 0.9.0 release on the
air and reports that the converter readout, gain measurement and new squelch
"helped a little", that two gain measurements on DCA ATIS suggested 28.0 and
then 29.7 dB (adjacent steps), and that FM de-emphasis "worked great" on weather
channels. The owner approved recordings for item 3. Release
`recording-20261212` (0.10.0), **deployed 2026-12-12**, adds a **Record** control on Aircraft Voice that saves the last
30 seconds of the tuned channel and up to 60 more, so audio changes can be
compared on identical real input. See
[recording operations](docs/operations/recording.md) and the
[deployment record](docs/testing/2026-12-12-deployment.md). Nothing has been
recorded yet, and no item 3 audio change is written yet.

**Background — 2026-12-09.** The owner confirmed clear weather speech and
working aviation reception on 2026-12-06. Since then the owner reports fitting a
**Flamingo+ FM v2** broadcast-FM filter and ferrite chokes on several cables;
the with/without comparison at matched settings is still owed. Claude reviewed
the receiver design ([CLAUDE REVIEW](CLAUDE%20REVIEW/README.md)) and the owner
selected items 1–4 of its [upgrade plan](CLAUDE%20REVIEW/CLAUDE-UPGRADE.md).
Items 1, 2 and 4 are built and **deployed**: a converter readout with a gain
measurement, a new squelch detector, and an FM de-emphasis setting. Item 3, AM
audio, waits for the owner's decision about recording weak transmissions, and
items 5–7 are to be discussed first.

Still owed: CPU, step timing and dropped samples observed on the device while
listening, the FM-filter with/without comparison, and the owner's decisions on
the default squelch and whether de-emphasis becomes the default. Nothing starts,
retunes or changes gain by itself. Reload the page in the browser once after
each update. See the [session handoff](docs/handoff.md) and the
[deployment record](docs/testing/2026-12-09-deployment.md).

All thirteen pages, login, saved presets/preferences and synthetic audio are
deployed on HTTPS **9443**. **NAVTEX** at `/navtex` and **Weather Fax (HF)** at
`/weather-fax` are temporary pages deployed in `marine-pages-20261212`. Only the
API container was replaced; the receiver stayed idle and unchanged. Reception,
decoding and radio configuration for both are deferred. See the
[website deployment record](docs/testing/2026-12-12-marine-pages-deployment.md),
[format research](docs/research/navtex-and-weather-fax.md) and
[page validation](docs/testing/2026-12-12-marine-bulletins.md).

After approving Home, the owner selected Marine VHF.
The NGINX/API/receiver Compose deployment now supports live NFM tuning, CH 16/CH 9,
U.S. ship/shore channel choices, squelch/gain/PPM, scan/seek/stop, current-passband
spectrum, activity and shared browser audio. Explicit control handover protects
another browser's task. Local mute/volume do not stop the receiver.
The three voice pages now include a **waterfall** below the live spectrum:
frequency horizontally, recent time vertically and strength by color. It keeps
up to two minutes of local snapshot history, with shared spectrum/waterfall zoom
from **±1 to ±96 kHz**, color adjustment, Pause and Clear. These controls do not
tune or change audio. Fine views now use **23.44 Hz FFT bins** and a measurement
marker. A held weather carrier can populate a PPM draft; explicit Apply saves
the correction for this dongle across voice pages and service restarts. The
display still delivers about one snapshot/second and may miss short bursts.
See the [weather calibration workflow](docs/operations/calibration.md); a peak
may be a speech sideband, and someone else’s 27 ppm is not this receiver’s setting.
The current shared baseline remains 0 ppm: WX5 centers more closely at +1, but
WX1 centers more closely at 0; these are practical reference measurements.
An [automated-clock investigation](docs/research/automated-clock-calibration.md)
confirms `rtl_test -p` is installed, but it estimates sample rate against the
Pi clock and cannot by itself establish a sub-ppm RF correction.
Squelch changes require **Apply receiver settings**; when another browser owns
control, **Take control & apply settings** keeps the current frequency and timer.
The applied value and unapplied selection are shown separately (API/radio 0.6.0).

**Added in release `voice-upgrade-20261209` (API/radio 0.9.0), deployed
2026-12-09.** The three voice pages have a **converter readout**: headroom in dB,
rail hits (clipping) over the last 10 seconds and an OK / Close to limit /
Clipping state, with two-second averages beside the level and above-noise
figures. Clipping means reduce RF gain. A **Find best gain** panel measures
every tuner gain step on the frequency being heard, for about a minute with
audio paused, then returns to the gain that was set. It shows a chart and a
table and suggests a gain. Nothing changes until you choose a draft and press
Apply receiver settings. It works best on a station that transmits
continuously, such as ATIS or a weather channel, and needs about 69 seconds of
listening time left. It has been tested with synthetic signals only; no
measurement had been run on the real dongle when it was deployed; the owner has
since run it on ATIS (see above). See
[gain operations](docs/operations/gain.md) and the
[test record](docs/testing/2026-12-09-gain-measurement.md).

The same release replaces the **squelch detector**. The earlier one read 1.3 ms
of every 21 ms and opened a 3 dB gate on noise about a hundred times a minute.
The new one reads the whole block, smooths over about 100 ms, closes 1.5 dB
below the setting and stays open 0.4 seconds after a signal ends. In offline
tests noise alone never opened a gate set from 1 to 6 dB and weak steady
carriers were no longer chopped, so low settings such as 3 should now be usable.
0 still means always open, and squelch is still a draft until Apply. The owner's
listening check is still owed. See [squelch operations](docs/operations/squelch.md)
and the [test record](docs/testing/2026-12-09-squelch.md).

It also adds **FM de-emphasis** for Marine VHF and Marine Weather as a receiver
setting that is **Off by default**. Those transmitters boost the higher voice
frequencies; reversing it lowers hiss and makes voices slightly less bright. In
offline tests the noise fell 5.7 dB for the same 1 kHz level. The owner reports
it works well on weather channels; it stays Off by default until the owner
decides otherwise. Aircraft AM is unaffected. See
[de-emphasis operations](docs/operations/deemphasis.md) and the
[test record](docs/testing/2026-12-09-deemphasis.md).

Weather now adds all seven NOAA carriers, direct/preset listening, scan/seek,
open-squelch diagnosis and a bounded comparison that tunes the strongest measured
carrier. The first upstairs comparison favors **162.450 MHz (WX5)**, followed by
**162.550 MHz (WX1)**. SAME/alerts remain unimplemented. See
[Weather operations](docs/operations/weather.md) and
[validation](docs/testing/2026-12-06-weather.md).

Aircraft Voice now adds **AM** reception with your DCA Tower **119.100**, Potomac
Approach **119.850** (west/south), Final Approach **124.700**, ATIS **132.650** and
Departure **118.950 MHz** (west). Direct/25 kHz step selection, personal presets,
scan/seek/stop and the shared player are available. AM and NFM changes flush the
old audio stream; ADS-B remains separate and unfinished. Aircraft now uses an
**8 kHz total RF filter**, with applied bandwidth shown on screen. New Aircraft
selections start at manual **28 dB** gain; numeric gain disables tuner AGC and
RTL digital AGC is explicitly off. PPM calibration reaches the driver, is checked
against its readback and is shown separately from draft changes. It calibrates
the receiver clock, not a per-channel fine-tuning step. Audio leveling remains
active; DNR and noise blanking are proposed, not implemented. See
[Aircraft operations](docs/operations/aircraft.md) and
[validation](docs/testing/2026-12-06-aircraft.md). The owner reports a location
about three miles west of DCA and now confirms aviation reception is working.
This establishes the owner listening milestone; broader coverage and remaining
physical-browser/operational gates remain open. The closing snapshot was DCA
Tower **119.100 MHz AM**, manual **32.8 dB** gain, squelch **4 dB**, **0 ppm**,
8 kHz RF bandwidth and both RTL/tuner AGC off. These are observed session
settings, not a change to the new-page 28 dB starting default.

Home continues to show actual dongle/tuner identity, current task/frequency,
service freshness and host health without reopening USB. Acquisition starts only
on an explicit command, has a visible duration and returns idle after service
recovery. The owner reports supplied telescopic antennas and a location about
five miles inland. Live sampling/streaming pass, and the owner confirms hearing live hiss with
squelch open. Intelligible CH 16 voice and
local coverage still need listening validation. Full-band sweep, Home reception
survey, other radio/decoder modules, GPS and exports remain unfinished.
See [VHF operations](docs/operations/vhf.md),
[validation](docs/testing/2026-12-06-vhf.md) and
[ADR 0004](docs/decisions/0004-vhf-acquisition-and-audio.md).

BOATPI5 now uses the replacement **5 GHz Wi-Fi at the same static address** for
upstairs SDR work. Fresh website/navigation access passes. Ethernet is unaddressed
and automatic switching is deferred at the owner's direction; the parent retains
the original wired recovery configuration. See [network operations](../../docs/operations/boatpi5-wifi.md).
The owner moved it upstairs; Wi-Fi boot recovery and strong weather carriers now pass.
The owner confirms clear, continuous weather speech on WX5 / 162.450 MHz.

The URL is saved in ignored `local/access/website-url.txt`, with login details in
`local/access/SDR-login.txt` on this workstation. Per owner instruction, the SDR
username/password match BOATPI5's username/sudo password. The application stores
its own Argon2 password hash; future password changes must update both accounts.
See [operations](docs/operations/foundation.md) and the
[validation record](docs/testing/2026-12-06-foundation.md) for executed checks and
remaining device/browser gates. Existing navigation services remain active.

The [research collection](docs/research/README.md) now covers Linux/V3 drivers,
SDR++, marine voice/weather channels, aircraft AM, broadcast AM/FM/HD Radio,
AIS/OpenCPN, boat-relative ADS-B, Meteor weather images, NAVTEX text and HF
weather fax, with dated sources and upstream revisions. The owner subsequently requested the
[implementation plan](docs/implementation-plan.md), with a
[step-by-step module workbook](docs/planning/module-workbook.md) and
[testing/deployment workbook](docs/planning/validation-and-operations.md).

The architecture is **Docker Compose with NGINX, a Python web/API service,
one receiver service, and an optional future offline decoding worker**. Use FastAPI,
HTML templates, responsive CSS and small JavaScript modules; native DSP/decoders
run under Python control. Build the entire thirteen-page shell first, including
login, persistence, status and browser audio tests. Then select modules in any
supported order—for example VHF → AIS → Aircraft Voice → ADS-B. Working pages
remain usable while unfinished capabilities are clearly marked and disabled.

**Initial HTTPS uses a self-signed server certificate with browser warning
bypass**, as the owner requests, expiring no earlier than the end of December
2028; the installed leaf expires **2029-01-02 00:00 UTC**. The owner already has an internal
CA for later migration. Do not create a new CA or require client trust installation
now. Real-browser bypass and audible playback are separate acceptance checks
from automation. The first NFM path uses native NumPy/SciPy operations under Python 3.14;
AM aircraft reception now uses the same native array/filter libraries; further
DSP modes/decoders remain planned.

Gitea: <https://gitea.sundesign.local:3500/sundema/TRAVBOAT-SDR.git>

This is an independent repository at `PROJECTS/SD-RADIO-AIS`, registry ID `radio`,
inside `TRAVBOAT-OVERALL` two directories above. Gitea is authoritative and the
owner manages its GitHub mirror. The parent ignores `PROJECTS/`; this is not a
submodule. Proposed parent portal route: `/radio/`; that route is not deployed.

## Website goals and the thirteen pages

The website is the boat's interactive receiver, listening station and radio
investigation workspace. **Marine VHF and Marine Weather are the first
operational priorities.** The following sections describe the intended product,
not features already implemented. All thirteen destinations are in scope.
AM Radio and Aircraft Map have no dedicated reference pictures; NAVTEX and Weather Fax were added by the owner on
2026-12-12 and use the same visual language without new reference images.

### 1. Home / RTL-SDR — dongle and service status

Show whether the V3 is connected, idle, in use or unavailable; identify the
receiver, USB connection, software/backend health, uptime and current task,
frequency and mode. Refresh must update information without restarting the radio.
Explain device, permission and backend failures separately.

Follow the reference's status panel and reception-check panel: an explicit,
cancelable check surveys selected bands, displays progress, measured signal/noise,
detected activity, result age and history. Make any interruption of listening
visible. A reception gauge describes observed signals, not guaranteed antenna
health. The pictured update button may check version information; installing
updates is a separate operation.

### 2. Marine VHF — priority marine voice listening

Provide a searchable regional marine channel list with channel number, receive
frequency and purpose, a large selected-channel/frequency display, previous/next
channel controls, direct frequency entry and favorites. Include quick access to
CH 16 and CH 9 using the verified channel plan. Receiving **CH 16 at 156.800 MHz
in NFM**, with intelligible browser audio, remains an early acceptance goal.
Receive NFM voice and send its audio to the listening browser's speakers.

Offer squelch, channel-list scanning, seek, stop, a signal meter, timestamped
band sweeps and activity history. The user must see when a scan is moving,
holding on a signal or resuming, and when a sweep temporarily interrupts audio.
Validate channel suffixes and ship/shore receive frequencies for the region.
Every control is for reception; the SDR has no push-to-talk or transmit action.

### 3. Marine Weather — priority weather radio listening

Provide the weather-radio channel list, frequency/description, direct tuning,
favorites, scan/seek/stop, squelch and continuous browser audio. Use the reference's
weather channel selector, signal comparison, spectrum and activity panels so the
operator can find and return to a usable broadcast as the boat moves.

Show whether weather reception is active, quiet, interrupted by another task or
disconnected. The initial NOAA-style channel plan must be verified for the
operating region. Weather-alert/SAME decoding is a possible later addition with
its own acceptance checks; voice listening and satellite imagery are separate
features.

### 4. Aircraft Voice — aircraft-frequency listening

Receive aircraft AM voice for interest and potentially useful information during
an emergency. Provide verified local/regional frequency presets, direct entry,
fine/step tuning, favorites, squelch, scanning, seek and stop, with spectrum,
signal and activity displays and audio on the browser device.

Show the actual confirmed frequency/mode and scan/hold state. Aircraft voice
audio is separate from page 9's ADS-B data/map; switching receiver tasks must be
explicit. This page receives conversations and cannot call an aircraft.

### 5. FM Radio — entertainment and news

Receive broadcast FM audio with the reference's large frequency readout, draggable
or tappable tuning ruler, tuning arrows, numeric entry, station seek and band
scan. Display current tuning, discovered station markers, signal level, band-sweep
snapshot and activity history. Provide initially six visible preset slots and
named saved stations, with local play/mute/volume controls.

Keep the ruler, frequency and audio synchronized. Save and recall FM presets
across restarts. Station metadata, stereo/RDS and the pictured SONG/FIND actions
need supported data sources and defined behavior; they must not make normal
listening depend on an internet service.

Research also covers optional HD Radio through nrsc5: distinguish analog audio,
digital lock and program/subchannel selection, show buffering/loss of lock and
play decoded audio at the client. This remains an evaluated extension, not an
installed feature; ordinary FM listening must remain available independently.

### 6. AM Radio — entertainment and news

Provide its own AM destination using the FM page's player, ruler, arrows,
direct-entry, seek/scan/stop, presets, spectrum and history ideas. Display
broadcast AM frequencies clearly in kHz, use AM demodulation and keep AM presets
separate from FM. The FM/AM switch should return to the selected band's saved
state and deliberately change the receiver when the user starts listening.

Verify the regional range/step size and the V3's sampling/antenna setup for AM.
This is a real AM reception feature, not just an AM label on the FM page.

### 7. HAM HF — amateur HF reception on the V3

Support actual HF tuning, band selection, precise frequency entry, coarse/fine
steps, favorites, spectrum/waterfall and received browser audio. Provide
appropriate mode and filter/bandwidth controls, evaluating upper/lower sideband
(USB/LSB) for HF voice and AM/CW listening where supported by the selected backend.
Display the actual mode and sampling path, and verify intelligible reception
with a suitable antenna and the V3's HF sampling configuration.

The supplied ham picture shows 2 m/70 cm NFM; it guides the layout but does not
replace the owner's HF requirement. VHF/UHF amateur choices may be added later.
The available V3 remains the target; no V4 upgrade or all-band performance is
assumed.

### 8. Sensor Sniffer — discover, decode and troubleshoot devices

Help investigate a device even when its frequency, radio behavior or protocol
is unknown. Provide common-band presets and bounded custom surveys with visible
frequency/span, dwell/hopping status, signal/noise, spectrum/waterfall and found
activity. Show unidentified signals alongside devices recognized by a decoder.

The workflow is **survey → select a signal → hold/tune → capture → replay and
analyze → try decoders → save findings/profile**. Allow bounded raw IQ/burst
capture with receiver settings, timestamps and operator notes. Inspect pulse/
timing and candidate bit/byte patterns where extractable, compare decoder
attempts on the same recording, and correlate observed device actions with
changes in received data. Preserve unknown/unsupported results honestly.

Implement the four reference views: discovery/device list; device fields and raw
JSON; timestamped live packet history; and waterfall/raw-packet/decoded-instrument
detail. Lists show identity or investigation ID, band, readings, packet counts
and last-heard age. Detail can show supported temperature, humidity, pressure,
wind, direction, rain and battery values with explicit units and provenance.

Provide acquisition start/stop, survey controls, known-device profiles, filtering,
logging/recording status and result/capture export. Clearing current results must
not silently delete saved evidence. Bound recording size/retention and distinguish
live reception from replay. Saving or decoding a signal is not a promise that
every device can be identified, and it does not transmit to or control that device.

### 9. Aircraft Map / ADS-B — aircraft relative to the boat

Decode received aircraft data and present a linked map, target list and selected
aircraft details. Show available identity/callsign, altitude and type/units,
speed, track, position age and last-heard information. Selecting a map marker or
table row should select the same aircraft. Messages without a valid position
remain visible in the list without inventing a map location.

Use the boat's designated received GPS position for its marker, follow/recenter
controls and aircraft range/true bearing. Show GPS source, validity and age;
when the boat fix is stale or missing, mark relative information unavailable.
Heading-up/bow-relative views additionally need valid heading information.
Provide zoom, target filtering and an onboard-usable map or relative-plot fallback.
GPS transport, map data/library and ADS-B coverage/decoder choices remain open.

### 10. Marine AIS — receive-only backup and optional data sharing

The boat will have a dedicated AIS transceiver; the SDR provides **backup AIS
reception**. Offer start/stop, channel/decoder status, signal/message activity and
a target list/detail view with available MMSI, vessel name, position, course/speed
and observation age. Verify the selected AIS channel coverage. An optional map
can reuse the boat-position behavior from page 9.

Clearly show whether backup reception is active, stopped, lost or interrupted
because another task owns the dongle. Optionally send decoded AIS to agreed
displays or websites on BOATPI5, showing export state and errors separately from
reception. Agree transport, source priority, duplicates and loop prevention before
enabling exports. Automatic failover is undecided. The separate Digital Yacht
`AIS-6000` / likely `AIT6000` model remains to be confirmed; there is no SDR
transponder configuration or transmit control.

### 11. Weather Satellites — receive data and display decoded imagery

Let the operator select/tune a supported satellite transmission, record its RF
data, run the appropriate decoder and view the resulting weather image. Provide
capture progress, signal/lock where available, stop/cancel, decode status and
clear partial-result/failure information. Preserve capture settings, timestamps
and the relationship between source recordings and derived images.

Provide a thumbnail gallery and image detail with fit/zoom/pan, satellite/product
metadata and image download/save. Support re-decoding stored recordings without
retuning the receiver. Optional pass scheduling uses suitable position/time and
dated orbit data, shows conflicts and only runs when enabled. Distinguish
scheduling enabled, waiting, recording, decoding and image ready; impose storage
limits. Active satellite signals, antennas and decoders still need verification.
Receiving data by radio and fetching an internet image are different sources.

### 12. NAVTEX — maritime text bulletins

Receive and decode NAVTEX navigation warnings, weather forecasts, ice and safety
bulletins into a readable inbox. Provide verified regional station/frequency
selection, explicit start/stop, decoder/signal state and station/subject filters.
Show message identity, reception time/age, raw text, repeat status and incomplete
or damaged text; save selected messages and allow downloads with bounded retention.
Keep critical-message filtering and duplicate/expiry policy explicit.

The international 518 kHz service and regional 490/4209.5 kHz services are
research references, not verified boat coverage. NAVTEX is mainly medium wave;
verify the V3 sampling path and antenna, especially at its low-frequency limit.
The current page is a disabled placeholder. A shared experimental receiver does
not establish certified or uninterrupted safety monitoring.

### 13. Weather Fax (HF) — radio weather charts

Receive HF radiofacsimile from verified coastal stations, with dated UTC schedules,
explicit bounded capture/stop, decoding progress and clearly marked partial images.
Distinguish the published RF frequency from any USB dial offset. Preserve source
recordings, receiver settings, chart issue/valid time, reception time and decoder
provenance; verify line rate, phasing and alignment for the selected station.

Provide a saved-chart gallery, fit/zoom/pan, slant/alignment correction, downloads
and offline re-decoding. Apply storage limits and the same receiver arbitration
as other pages. Optional scheduling requires explicit enablement and conflict
handling. HF fax is separate from spoken weather, NAVTEX and satellite imagery;
internet-fetched charts must never appear as RF captures. The current page is a
placeholder; receiver setup, decoder selection and actual chart reception wait.

## How the whole website should work

- **Consistent interface:** follow the pictures' dark navy panels, colored band
  tiles, large frequency displays, readable signal/spectrum views and prominent
  stop controls. Adapt the same thirteen destinations to PCs, tablets, phones and
  TV/Firestick browsers, with touch and keyboard/remote navigation.
- **Listening controls:** tune selects a valid frequency/mode; scan repeatedly
  checks a chosen list/range; seek finds the next qualifying signal and holds;
  sweep produces a timestamped spectrum survey. Show confirmed results and task
  state. Define dwell/hold/resume details with the backend.
- **Audio on the user's device:** explicit Play, mute and volume affect that
  browser. Show buffering, playback and stream-loss states. Muting one client
  does not stop acquisition or silence other listeners.
- **One shared receiver:** viewing a page must not silently retune the dongle.
  Show the task using it and what a new operation will interrupt. Stop cancels
  the receiver task; local mute is separate. Multiple clients can share the same
  output, subject to access/control ownership. Widely separated bands cannot be
  promised as independent simultaneous reception on this single dongle.
- **Honest state:** distinguish quiet/no results, idle, receiving, scanning,
  recording, decoding, busy, stale, disconnected and error. Label live data,
  snapshots and replay; retain observation times and never fabricate readings.
- **Persistence and offline use:** retain chosen presets/profiles/settings and
  bounded recordings/results. Serve core UI and listening locally without WAN;
  show when optional maps, orbit updates or other online information is unavailable.
- **Shared integration:** keep tuning/DSP on the server, validate controls and
  agree login/permissions. Consume boat GPS and export decoded data only through
  documented interfaces. Receiver work must coexist with existing BOATPI5 services.

The [website feature guide](docs/website-guide.md) adds the close screenshot
inventory, detailed interactions and per-page validation goals to this product
definition. [AGENTS.md](AGENTS.md) repeats the functional obligations as development
instructions. Keep those documents aligned when behavior or scope changes;
links to supporting detail must not replace the page requirements above.

Keep `AGENTS.md` below 24 KiB so it fits within Codex's default 32 KiB
instruction budget. It retains operating restrictions and all thirteen page
obligations; [receiver rules for agents](docs/agent-receiver-rules.md) hold the
detailed recording, gain, squelch, de-emphasis and calibration requirements.
Read those rules before changing the affected receiver code, controls, tests or
deployment. Keep chronological history in the handoff and evidence in test
records rather than growing the automatically loaded instructions. Codex's
[instruction discovery guide](https://learn.chatgpt.com/docs/agent-configuration/agents-md)
describes the combined size limit; additional automatically loaded instruction
files also consume that budget.

## Development starting point

Read [AGENTS.md](AGENTS.md), the [handoff](docs/handoff.md),
[requirements](docs/requirements.md), [research](docs/research/README.md) and
[roadmap](docs/roadmap.md). F0/F1 and live Home identity/readiness are deployed.
Finish Home feedback, then shared acquisition and the selected live module.
Receiver access is implemented; physical hotplug, RF acquisition, antenna and
sample-loss gates remain open. [ADR 0003](docs/decisions/0003-receiver-status-service.md)
records the selected driver, bias-tee-off patch and exclusive status service.
[ADR 0002](docs/decisions/0002-container-website-architecture.md) separates the
selected website stack from the remaining acquisition/decoder work. Python dependencies
are locked and base images have exact digests. Antennas, regional packs and live
integration endpoints remain inputs to their respective milestones.

Local development uses Python 3.14 and uv. Account creation prompts for a password:

```sh
uv sync --frozen --python 3.14
PYTHONPATH=services/api uv run python -m sdrapp.admin create-user --username developer
PYTHONPATH=services/api uv run uvicorn sdrapp.main:create_app --factory --host 127.0.0.1 --port 9080
make test
make test-waterfall   # offline browser check of the waterfall, three engines
make test-gain        # offline browser check of the converter readout, gain measurement and recording
```

The default development origin is `http://127.0.0.1:9080`; HTTP is permitted only
for loopback development. Local audio needs a configured diagnostic fixture; the
production image generates one at build time. See [deployment](deployment/README.md)
for the Pi Compose procedure. Local accounts/state are separate from BOATPI5.

Research findings to carry forward: the owner's Airspy/SDR# guidance does not
replace the V3's Linux `librtlsdr` path; SDR++ has ARM64 packaging but its native
GUI/remote-IQ server is not the thirteen-page website. Marine duplex channels need
ship/shore receive choices; aircraft 8.33 kHz labels can differ from RF carriers.
Optional nrsc5 HD decoding needs its own lock/program/audio states. NOAA APT
targets are retired; Meteor LRPT needs current frequency/rate evidence. Canadian
Weatheradio retirement also makes dated regional station information essential.
The linked research notes provide evidence and distinguish these facts from
untested BOATPI5 compatibility.

Git, Python 3.9+ and Bash are sufficient for the scaffold checks; Make is optional.

```sh
make check
# Equivalent without Make:
python3 scripts/check.py
bash -n scripts/commit-ai.sh scripts/sync.sh
```

These checks do not establish RF, browser or deployment acceptance. Verify each
implemented page with the appropriate software/replay and then hardware evidence.
Do not turn the pictures' sample hosts, V4 label, frequencies, decoder readings
or installed versions into live boat configuration. See
[integration](docs/integration.md) for cross-project responsibilities.

## Layout

```text
AGENTS.md               Instructions, ownership and Git attribution
config/                 Placeholder settings; no live credentials
deployment/             ARM64 Dockerfile, Compose, NGINX and hashed dependencies
docs/                   Requirements, sources, roadmap and session handoff
  decisions/            Accepted scope and future architecture decisions
  operations/           Inventory, deployment and recovery records
  planning/             Per-module steps, validation and operations workbook
  research/             Dated radio/driver/decoder findings and upstream snapshot
  testing/              Validation evidence and acceptance boundaries
services/               Python API and live NFM receiver; future offline worker
web/                    Thirteen-page HTML templates, responsive CSS and JavaScript
tests/                  API tests and explicit browser smoke runner
scripts/                Scaffold checks, commit and sync helpers
Website-Pictures/       12 unchanged owner-supplied design references
DOCUMENTS/              Local manufacturer manuals; tracked catalog only
local/ secrets/ certs/   Ignored installation details and credentials
data/ logs/ backups/    Ignored captures, runtime state and backups
```

## Git and private material

Track source, documentation, safe configuration examples and the supplied design
pictures. Keep credentials, private configuration, certificates, captures,
recordings, logs and source manuals out of Git. The local V3 PDF is preserved
and cataloged with its checksum; it is not included in the GitHub-bound source.
Reference images remain owner-supplied material, not Codex-generated artwork.
No project license has been selected; upstream material retains its own terms.

Never source or print `../../GLOBAL.env`, or pass it wholesale to a container
or browser build. Read only needed keys as data through protected tooling.
Preserve SSH host-key and TLS certificate verification.

After reviewing and staging intended work:

```sh
bash scripts/commit-ai.sh -m "Describe the completed change"
git log -1 --format=fuller
make sync
git ls-remote origin refs/heads/main
```

Codex work uses `CODEX <noreply@openai.com>` as author and committer,
`AI-Generated-By: OpenAI Codex`, and
`Co-authored-by: Matthew Sunderland <210285349+msunderland78@users.noreply.github.com>`.
The helper preserves the owner's Git configuration. Sync requires a clean
worktree and independently supplied Gitea credentials; it never force-pushes.
Consult the parent's `docs/operations/git-and-secrets.md` if access fails.
