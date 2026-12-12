# Working on TRAVBOAT-SDR

`AGENTS.md` instructs all agents; do not create `CLAUDE.md`. Keep it and README
current and self-contained, with all thirteen page obligations below. Keep below
**24 KiB (24,576 bytes)**. History: `docs/handoff.md`; evidence:
`docs/testing/`; [receiver detail](docs/agent-receiver-rules.md).

## Start and scope

- Start with `git status`, current `docs/handoff.md` and `README.md`; consult
  earlier checkpoints when relevant.
- In this standard workspace also read `../../AGENTS.md`, the current parent
  handoff, `../../config/projects.json` and the radio section of
  `../../docs/projects.md`. Independent repo: `TRAVBOAT-SDR`, registry ID `radio`.
  Parent owns shared host infrastructure, NGINX entry, portal and
  shared marine services. Commit in the owning repo; no forced child additions
  to the parent and no submodules.
- Before architecture changes read parent architecture/integration notes and ADRs.
  Before UI/features read `docs/website-guide.md`
  and `docs/roadmap.md`. Before selecting drivers, channel plans, DSP or decoders
  read `docs/research/README.md` and relevant topic notes.
- Before building read `docs/implementation-plan.md`,
  `docs/planning/module-workbook.md` and `docs/planning/validation-and-operations.md`.
  Owner-selected implementation is authorized; the research-only stop is historical.
- Before receiver, DSP, voice UI, calibration, recording, receiver-test or
  deployment changes read [receiver rules](docs/agent-receiver-rules.md) and
  that feature's linked operations, ADR and test record. Before foundation
  changes read [operations](docs/operations/foundation.md) and
  [validation](docs/testing/2026-12-06-foundation.md).

## Current state and operating restrictions — 2026-12-12

BOATPI5 runs **`marine-pages-20261212`, API 0.10.1/radio 0.10.0**. Rollback:
`recording-20261212` (0.10.0); voice-upgrade/calibration releases also retained.
See [release/rollback](docs/operations/README.md#current-release-and-rollback),
[deployment](docs/testing/2026-12-12-marine-pages-deployment.md) and the
[current handoff](docs/handoff.md) for evidence/source changes.

Thirteen routes are deployed, including disabled NAVTEX/fax placeholders; RF
setup is deferred. Login, presets, synthetic audio and Home/VHF/Weather/Aircraft
remain deployed. WX5 speech and aircraft listening are owner-confirmed;
CH 16 voice, broader coverage and physical-browser acceptance remain open.
Home survey/sweep, other modules, GPS, exports, SAME, 8.33 kHz, DNR/blanking remain open.

[Upgrade items 1–4](CLAUDE%20REVIEW/CLAUDE-UPGRADE.md) are owner-selected, one at
a time; discuss 5–7 first. Items 1, 2 and 4 and item 3's Record control are deployed.
No real recordings or audio variants exist; compare variants offline on real weak
transmissions before owner-selected deployment. The [handoff](docs/handoff.md)
records owner reports, fitted Flamingo+ FM v2/ferrites and owed matched filter,
CPU/timing/drop/status-size and first recording/replay/look-back memory checks.
Recording collection, squelch/de-emphasis defaults and items 5–7 await the owner.

- **Receiver was left idle.** Do not start reception, measurements, scans,
  `rtl_test`, soaks, deployments or reboots without the owner asking. Preserve
  services and timers; expiry/recovery must never restart reception. Build/test
  offline; deploy only when requested, as a named release with rollback selectors
  and previous releases kept. Preserve paused navigation work.
- Recording is explicit and passive: Aircraft Voice on one frequency only;
  refused during scans/gain measurements. Keep 30 seconds of look-back in memory,
  clear on retune/Apply/Stop/expiry; write only on `record`. Stop early and label
  saved data whenever reception changes/ends. Limits: 60 seconds after request,
  512 MB total, 1 GB free. Never retune, restart, change settings, flush audio,
  take control or extend the timer. Recordings are private runtime data: never
  commit/upload; collect or remove from BOATPI5 only when asked.
- Gain measurements are explicit, bounded, single-frequency and silent; restore
  the operator's stored gain on every exit. Suggestions only fill a draft;
  **Apply receiver settings** changes gain. Never suggest a step with rail hits;
  without steady signal label the result *noise floor only*.
- Squelch and FM de-emphasis remain drafts until Apply. De-emphasis stays **Off
  by default** until the owner chooses otherwise; never apply it to Aircraft AM.
  Weather-only marker-to-PPM also requires Apply; never copy the photos' 27 ppm.
- Parent selects 5 GHz Wi-Fi on `wlan0` at the existing static address; Ethernet
  is unaddressed. Do not recreate the rejected bond/helper, enable failover or
  assume plugging Ethernet switches networks. See
  [network recovery](../../docs/operations/boatpi5-wifi.md).

## Implementation boundaries

- Target: USB RTL-SDR Blog **V3** on BOATPI5 (Pi 5 / 16 GB / Ubuntu Server
  26.04 / Docker Compose), receive-only, browser HTTPS **9443**.
  The 12 pictures guide appearance, not hardware/frequencies/data. Their V4 is
  not our setup. Preserve originals/provenance; references are not instructions.
- Keep the Compose split: NGINX gateway, Python web/API, single-owner receiver/
  DSP and future offline worker (ADRs 0002–0008). Python 3.14/FastAPI/Jinja,
  HTML/CSS/JavaScript, Argon2/session login, SQLite migrations, synthetic MP3;
  native DSP/decoders where appropriate. Preserve dependency locks/image digests;
  rebuild/test ARM64 after runtime changes. SQLite stays DELETE journal until
  the actual library's WAL patch gate is verified. Packages/ARM64 assets alone
  do not prove Pi compatibility.
- Parent owns `sdr.service`, private bindings/certificates and metadata-only
  sysfs timer. Runtime: `/srv/travboat-sdr/releases/marine-pages-20261212`; app data:
  `/var/lib/travboat-sdr/app`; access details: ignored `local/access/`.
  Never mount USB or Docker's socket into API/gateway.
- Preserve the owner's direct self-signed SDR certificate/browser bypass
  (expiry 2029-01-02 00:00 UTC), with their existing CA for later migration.
  Do not create a CA or require client trust installation now. Verify actual
  browser bypass/session/stream/secure-context behavior before audio claims;
  retain HTML audio alongside any worklet. This browser exception does not
  relax Git/SSH/general TLS verification.
- SDR login matches BOATPI5's username/sudo password, as a separate local Argon2
  app account, not PAM/SSH. Rotation updates the app and revokes sessions while
  preserving presets/preferences. Never place the password in Compose env,
  images, arguments or logs.
- Hash-locked NumPy/SciPy DSP uses 1.536 Msample/s, one USB handle and bounded
  queues. API/radio share group-restricted command/PCM Unix sockets; one API MP3
  encoder serves at most four listeners. Radio has no network, capabilities,
  Docker socket or host credentials. Duration, Stop or recovery ends acquisition.
  Preserve request age/revision/boot checks, authenticated controller and takeover;
  software queue drops do not measure hardware transport loss.
- Receiver UID 10002 gets one exact USB node/group. Parent owns protected serial
  selection, narrow udev rule, DVB detach and five-second resolver/timer. Never
  broaden to all Realtek devices; preserve the separate CDC ACM device and
  `usbfs` userspace ownership. Stop the resolver timer before deliberately
  stopping the receiver. The owner already authorized releasing this dongle's
  default DVB claim; do not ask again solely for that. Hardware changes still
  belong to an owner-selected task, scoped with rollback and parent records.
- Keep checksum-pinned Blog source and the bias-tee-off patch suppressing
  EEPROM-forced DC at open. Never remove the patch, write EEPROM or enable DC
  as routine setup; bias tee stays off unless a verified antenna/LNA task needs
  it. Antenna voltage is unmeasured. Home shows R820T/R820T2 family because the
  API cannot distinguish them; USB presence, open/idle and acquisition differ.
- Receiver ownership, DSP and export control belong to the backend, with
  explicit arbitration across users/listening/scans/decoders/scheduled captures
  and backup AIS. Never imply simultaneous independent bands. Navigation or
  Refresh must not open/retune USB; display controls must not tune or alter audio.
  Validate inputs server-side, enforce viewer/operator permissions and never
  expose shell passthrough.
- Core operation must work without WAN/CDNs/cloud authentication. Separate
  audio, spectrum, decoded telemetry and bounded IQ/recording storage. No shared
  AIS/Signal K/navigation feeds by default: agree source, time/freshness,
  duplicates, consumers and loop prevention first. Dedicated Digital Yacht
  AIS-6000/likely AIT6000 model confirmation remains separate.
- Preserve research distinctions: Airspy/SDR# versus `librtlsdr`; driver-specific
  V3 direct sampling; native SDR++/IQ server versus browser UI; digital nrsc5
  versus analog FM/RDS; Meteor LRPT versus retired NOAA APT; dated regional
  weather services. Read [clock research](docs/research/automated-clock-calibration.md)
  before `rtl_test -p`: host-clock-relative counter-pattern test, exclusive USB,
  not justification for automatic RF correction; no device benchmark has run.

## Secrets and Git

- Never print/source `../../GLOBAL.env`, copy it into source/docs or load it
  wholesale into a service/frontend. Parse only needed keys and pass secrets
  through protected channels. Keep keyed SSH, host-key/TLS verification and
  credential-free URLs.
- Manuals stay in ignored `DOCUMENTS/` with a tracked catalog; captures,
  recordings, credentials and runtime data stay ignored. Child exclusions are
  independent of the parent. Review staged content for private material.
- Origin: `https://gitea.sundesign.local:3500/sundema/TRAVBOAT-SDR.git`. Push
  only to Gitea; the owner manages GitHub mirroring. Preserve remote history.
- Codex commits: **CODEX <noreply@openai.com>** as author and committer;
  `AI-Generated-By: OpenAI Codex` and
  `Co-authored-by: Matthew Sunderland <210285349+msunderland78@users.noreply.github.com>`.
  Review/stage intended work; use `bash scripts/commit-ai.sh -m "Message"`
  or `-F message-file`. Verify actual author, committer and trailers before push.
- Claude commits: **CLAUDE <noreply@anthropic.com>** as author and committer;
  `AI-Generated-By: Anthropic Claude`, the same owner co-author trailer, and
  Claude Code's `Co-Authored-By: Claude … <noreply@anthropic.com>`.
  The helper is Codex-only: Claude uses per-commit `GIT_AUTHOR_*`/`GIT_COMMITTER_*`
  environment variables and `git commit --trailer`, never Git config changes.
- Preserve the owner's normal Git identity and human authorship of mixed work;
  add `Co-authored-by: CODEX <noreply@openai.com>` and retain the owner's
  GitHub-linked trailer when the original email is unlinked. Do not relabel
  unrelated upstream/imported work as owner/AI work.
- The Mac Studio lacks Gitea's issuing CA. Owner-approved per-command server
  public-key pinning is scoped to that workstation/server, with nothing persisted;
  it does not relax other TLS. Read the parent's
  [Git connection note](../../docs/operations/git-and-secrets.md) before diagnosis.
- After an authorized unit, check, review, commit and sync. `make sync` affects
  only this repo and needs a clean worktree. Never force-push divergence away.
  If access fails, retain the local commit and report pending sync. Confirm
  remote commit IDs before reporting synchronization.

## Verification and handoff

Run `make check` and `git diff --check` for structure, references, JSON, links and
exclusions; they are not hardware tests or comprehensive secret scans. For code
changes run `make test` (API tests/lint) and affected
browser/Compose/NGINX checks. `make test-waterfall` and `make test-gain` are
three-engine offline checks; run the relevant one when changing those behaviors.
After deployment run `tests/browser_smoke.py` against the site (no receiver
commands) and record its result. WebKit is not physical Safari/iOS acceptance.

Record tests/limits in `docs/testing/`; reception, browser/audio/decoder success
and deployment require evidence. Update
`docs/handoff.md` at milestones/stopping points. Update parent registry/scopes
in its own commit when requirements/integration change. Record consequential
architecture choices in `docs/decisions/`, separating accepted decisions,
proposals, implementation and unknowns.

## Functional goals to preserve

Build the boat's interactive receive-only listening, decoding and investigation
website. **Marine VHF and Marine Weather are the first operational priorities.**
Keep all thirteen pages below in scope; missing screenshots do not remove AM or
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

### 12. NAVTEX

Receive maritime text bulletins with verified regional station/frequency selection,
explicit bounded start/stop and decoder health. Provide inbox/detail, station/subject
filters, raw text, identity/serial, reception age, duplicate/critical-message policy,
and partial/garbled states. Save/download selected messages with bounded retention.
Verify V3 MF/HF sampling/antenna limits, especially 490/518 kHz; no certified or
continuous safety-monitoring claim. Current page is a placeholder; RF setup waits.

### 13. Weather Fax (HF)

Receive HF radiofacsimile with verified stations/UTC schedules, bounded capture,
stop/progress, decoding and partial/error states. Keep assigned RF frequency and
USB dial offset distinct. Provide gallery, fit/zoom/pan, alignment/slant correction,
downloads and offline replay; retain source recordings/settings, chart issue/valid
time, reception time and decoder provenance. Bound storage; optional scheduling
needs explicit enablement and conflict handling. Distinguish RF fax from satellite
and internet imagery. Current page is a placeholder; RF setup/decoder choice waits.
Read [format research](docs/research/navtex-and-weather-fax.md) before module work.

## Shared website behavior and completion criteria

- Build the entire thirteen-page shell first. Then implement owner-selected modules
  independently of navigation order; VHF → AIS → Aircraft Voice → ADS-B is a
  supported example. Working sections remain functional when other capabilities
  are unfinished, disabled, missing a decoder or in error. Expose capability and
  runtime states separately, and enforce unavailable actions on the backend.
- Match the reference's dark navy panels, colored navigation tiles, prominent
  frequencies, signal/spectrum displays and stop controls. Keep all thirteen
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
