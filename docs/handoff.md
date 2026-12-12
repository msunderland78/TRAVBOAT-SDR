# Session handoff

## Deployed: `marine-pages-20261212`, API 0.10.1/radio 0.10.0 — 2026-12-12

The owner requested deployment of the NAVTEX/fax website update. **All thirteen
pages now run on BOATPI5**, from pushed child source `90e7100`. Both new pages
remain disabled previews; radio setup/decoding is deferred. The API patch version
gives static assets distinct cache URLs. The release includes the recording
storage zero-display correction. Read the
[deployment record](testing/2026-12-12-marine-pages-deployment.md).

Only API was recreated. The radio, gateway and navigation containers retained
their IDs/start times/images/restart counts; all five are healthy. Receiver stayed
idle with unchanged boot ID/revision; no RF command was sent. Parent settings,
certificate, units/timers and saved users/presets/preferences are unchanged.
Native ARM64 image smoke and verified HTTPS passed. The deployed thirteen-route
browser runner passed Chromium/Firefox/WebKit, including phone/tablet layouts,
disabled previews and zero receiver commands. The Record panel shows zero storage
correctly in all three engines. No RF, actual audio, reboot or physical-browser
acceptance was attempted.

Rollback selectors `.before-marine-pages`, online SQLite backup and previous
release/images are retained. Immediate rollback replaces API only under the
resolver lock; do not remove the receiver signature. Local source checks pass:
87 tests, lint, structural/link and whitespace checks; parent checks pass too.
Next: reload the website, then owner-selected MF/HF sampling/antenna, decoder and
reception work when requested. Existing voice/recording acceptance remains open.

## NAVTEX and Weather Fax pages added in source — 2026-12-12

The owner requested two additional technologies and confirmed the spelling
**NAVTEX**. Project scope is now thirteen pages: the original eleven plus
`/navtex` and `/weather-fax`. Both have purpose-specific empty inbox/gallery
layouts, navigation/Home cards and preferred-start-page support. Reception,
capture and decoding remain disabled, including at the API boundary even when
the voice receiver is configured. Radio configuration is explicitly deferred.

Child README/AGENTS, requirements, website guide, research, implementation/module/
validation plans, roadmap and supporting indexes are aligned. The original eleven
page obligations were verified unchanged; `AGENTS.md` is 24,455 bytes. Parent
README/AGENTS, registry, scopes, roadmap and integration notes are updated in its
own repository. Dated deployment/testing and Claude review evidence remain historical.
Read [format research](research/navtex-and-weather-fax.md) and
[placeholder validation](testing/2026-12-12-marine-bulletins.md).

Validation: `make test` passes (87 tests); Chromium/Firefox/WebKit pass all thirteen
routes, phone/desktop layouts and new-page tablet/direct/keyboard/history checks.
External browser requests were blocked, no JS errors occurred and no receiver
command was sent. Child `make check`/`git diff --check` and parent `make check`
(14 tests)/`git diff --check` pass.

**Not deployed.** BOATPI5 was not contacted; its eleven-page release remains
`recording-20261212`, API/radio 0.10.0. No dependencies, Compose/NGINX, database,
receiver/DSP, services, timers, navigation or hardware configuration changed.
Physical browser/audio and MF/HF reception remain untested. No recordings exist.
The existing Aircraft recording collection and upgrade work below remain open.
Next: deploy the new page shells only when requested; select actual NAVTEX/fax
sampling, station, decoder and acceptance work later with the owner.


## Agent instruction size cleanup — 2026-12-12

The owner reported Codex's oversized `AGENTS.md` warning. The file was 35,104
bytes, exceeding the default 32 KiB budget; the supplied instructions ended
mid-sentence in the Claude attribution rule, before verification and handoff.

Standing operating restrictions, Git attribution, verification and all eleven
page obligations remain in `AGENTS.md`; the page requirements and shared website
criteria are unchanged. Detailed receiver rules moved to
[agent receiver rules](agent-receiver-rules.md), with explicit reading triggers
in the root instructions and README. Historical observations remain in this
handoff and existing testing/operations records. The obsolete pre-0.8.0 squelch
advice was removed from standing instructions; the Off-by-default de-emphasis
rule now explicitly waits for the owner's decision after favorable listening.

Keep `AGENTS.md` below 24 KiB. This is a documentation-only change: no Codex
configuration, parent repository, application code, BOATPI5 connection, RF task,
service or deployment change. The deployed state and next receiver work below
remain current.

Validation: `make check` and `git diff --check` pass. `AGENTS.md` is now 24,235
bytes (31% smaller; 8,533 bytes below 32 KiB). A text comparison verified that
all eleven page requirements and shared website criteria are unchanged. No
application, browser or hardware tests were needed for this documentation edit.

## Deployed: `recording-20261212`, API/radio 0.10.0 — 2026-12-12

The owner approved deploying 0.10.0. **BOATPI5 now runs `recording-20261212`,
API/radio 0.10.0**, built from child commit `6076353`. Read the
[deployment record](testing/2026-12-12-deployment.md) and
[current release and rollback](operations/README.md#current-release-and-rollback).

- Only the API and radio containers were recreated. The gateway and both
  navigation containers kept their IDs. No host unit, USB rule, network, TLS,
  login or database change.
- The receiver was idle before and was left idle. **No receiver command was
  sent and nothing has been recorded.**
- Previous selectors are kept as `.before-recording`; the `voice-upgrade-20261209`
  images and directory are retained; an online database backup was taken.
  Rollback is written down and not exercised.
- Checks: on-device smoke test of both images, container health and limits,
  receiver open and idle, the eleven-page smoke runner and a read-only check of
  the Record panel in three engines.
- A display fault found on the deployed site (empty storage shown as "1 kB") is
  fixed in source after the release commit and is not deployed.

**Next, by the owner:** reload the page once, then on Aircraft Voice record
about ten clips over normal listening: weak aircraft, aircraft on the ground,
one strong Tower call, 30 seconds of an empty channel. Storage holds roughly 15
to 22. **Then, when the owner asks:** collect the clips over SSH into ignored
`local/recordings/`, and build and compare the item 3 audio variants offline.

The section below was written earlier the same day, before deployment.

## Owner listening results; item 3 started with the Record control — 2026-12-12

At this point BOATPI5 still ran `voice-upgrade-20261209`, API/radio 0.9.0, and
had not been contacted. Source was 0.10.0, not yet deployed.

Owner reports, 2026-12-12 (reports, not measurements made by an agent):

- The owner has used the 0.9.0 release on the air.
- Items 1 and 2 "helped a little".
- The gain measurement was run on DCA ATIS 132.650 on two occasions and suggested
  **28.0 dB**, then **29.7 dB**. These are adjacent tuner steps, so the two runs
  agree. The owner used the result for DCA Tower. Whether rail hits appear at
  that gain while Tower transmits has not been reported.
- Item 4, FM de-emphasis, "worked great" on the weather channels tested. Making
  it the default is still the owner's decision and has not been asked for.
- The antenna cannot be moved without a great deal of effort, so improvements
  have to come from the receiver.
- The owner approved recordings and asked to start item 3.

Built in source: an explicit **Record** control on Aircraft Voice that saves the
last 30 seconds of the tuned channel and up to 60 more, for replaying identical
input through each item 3 audio variant. Read
[recording operations](operations/recording.md),
[ADR 0008](decisions/0008-channel-recordings.md) and the
[test record](testing/2026-12-12-recording.md). The demodulator was split at the
channel so a recording replays through the live audio path
(`scripts/replay_recording.py`); its output was verified identical to the
deployed code.

Checks on the workstation: `make test` (84 tests), `make test-gain`,
`make test-waterfall`, `make check` and whitespace checks pass.

**Next:** the owner decides when to deploy 0.10.0 as a new named release, by the
same procedure as before. Then the owner records about ten clips (weak aircraft,
aircraft on the ground, a strong tower call, an empty channel), they are
collected from BOATPI5 over SSH into ignored `local/recordings/`, and the item 3
variants are built and compared offline on them. No variant is written yet.

**Still owed from 0.9.0:** step timing, CPU and dropped samples observed on the
device while listening; the FM-filter with/without comparison; a decision on the
default squelch and on the de-emphasis default; items 5–7.


## Deployed: `voice-upgrade-20261209`, API/radio 0.9.0 — 2026-12-09

Earlier checkpoint. Its "nobody has listened" statements were true then; the
owner has since used the release (see above).

The owner approved deployment and asked that the whole project's records,
`AGENTS.md` and the README in particular, capture the current state. The owner
uses `AGENTS.md` in place of `CLAUDE.md`.

**BOATPI5 now runs `voice-upgrade-20261209`, API/radio 0.9.0**, built from child
commit `2051ba6`. It carries upgrade items 1, 2 and 4. Read the
[deployment record](testing/2026-12-09-deployment.md) and
[current release and rollback](operations/README.md#current-release-and-rollback).

- Only the API and radio containers were recreated. The gateway and both
  navigation containers kept their container IDs and start times. Parent units
  are active. No host unit, USB rule, network, TLS, login or database change.
- The receiver was idle before and was left idle. **No receiver command was
  sent, no measurement was run and nobody has listened to this release.**
- Previous selectors are kept as `.before-voice-upgrade`, the `calibration-20261206`
  images and directory are retained, and an online database backup was taken.
  Rollback is written down and not exercised.
- Checks: container health and limits, receiver open and idle with the saved
  calibration, the site through the gateway with TLS verified, a read-only check
  of the three voice pages and the eleven-page smoke runner in three browser
  engines. The smoke runner needed two corrections for pages added since the
  foundation.
- Measured on BOATPI5 in throwaway containers: one AM block now takes 13.0 ms
  against 11.4 ms before (61 % against 54 % of one core), NFM 8.9 ms against
  7.3 ms. Inside real time, but CPU and dropped samples while listening are not
  yet observed.

**Owed, with the owner present:** a gain measurement on ATIS 132.650 and on a
weather channel; listening on DCA Tower at squelch 3 and 6; an A/B of
de-emphasis on a weather channel; the FM-filter with/without comparison. The
owner should reload the page once in each browser.

**Waiting on the owner:** whether recordings may be captured for item 3 (AM
audio); the default squelch; whether de-emphasis becomes the default; items 5–7.

Unrelated to this work and not touched: `navigation-smb.service` on BOATPI5 has
been failed (`start-limit-hit`) since 06:37 EST on 2026-12-09. It is in the
parent handoff.

The sections below are earlier checkpoints of the same day. Where they say "not
deployed", that was true when they were written.

## Upgrade item 4 in source: FM de-emphasis; item 3 waiting — 2026-12-09

**Item 4 is implemented in source as API/radio 0.9.0, in its own commit after
items 1 and 2. It is not deployed**, and BOATPI5 was not contacted.

**Item 3 (AM audio) was not started.** The plan requires short recordings of
real weak aircraft transmissions first, so that each audio variant is judged on
identical input, and capturing them is a decision the owner has not yet made.
Item 4 does not depend on it and was built out of order for that reason.

What item 4 adds: a 750-microsecond de-emphasis stage after the FM
discriminator, with unity gain at 1 kHz, and a receiver setting **FM
de-emphasis** on the Marine VHF and Marine Weather pages. It is **Off by
default**; with it Off the audio path is unchanged. It is a draft until Apply
receiver settings, belongs to the receiver so both FM pages show it, lasts until
changed or the radio service restarts, and is never applied to Aircraft AM. New
optional command field `deemphasis` and status field `deemphasis`.

Read [operations](operations/deemphasis.md) and the
[test record](testing/2026-12-09-deemphasis.md). On synthetic FM the stage
measured +8.9 dB at 300 Hz and −9.3 dB at 3 kHz relative to 1 kHz, and lowered
noise by 5.7 dB for the same 1 kHz level. **Nobody has listened to it.** The
plan calls for the owner's A/B comparison on a continuous weather channel before
it becomes the default.

Checks on the workstation: `make test` (71 tests), `make test-gain` (now also
the de-emphasis setting), `make test-waterfall`, `make check` and whitespace
checks pass.

Waiting on the owner: when to deploy; whether recordings may be captured for
item 3; the default squelch once the new detector is in use; whether de-emphasis
becomes the default after listening. Items 5–7 are to be discussed first.

## Upgrade item 2 in source: squelch detector — 2026-12-09

**Item 2 is implemented in source as API/radio 0.8.0, in its own commit after
item 1. It is not deployed**, and BOATPI5 was not contacted. Item 1 alone is the
preceding commit, version 0.7.0, should the owner want to try them separately.

What changed, in the radio service only: the squelch reading now covers the
whole 21 ms block instead of its last 1.3 ms; it is smoothed over about 100 ms
with clear changes followed at once; the gate closes 1.5 dB below the setting
and stays open 0.4 s after a signal ends; blocks taken during a retune settle
cannot open it. Scan and seek hold on the gate, and Recent activity uses the
smoothed reading. The published **Above local noise** figure is the whole-block
reading, and a new `squelch_level_db` metric carries the smoothed one. The page
gains one sentence of help text. 0 remains always open; squelch remains a draft
until Apply; defaults are unchanged.

Read [operations](operations/squelch.md) and the
[test record](testing/2026-12-09-squelch.md). On synthetic noise the old detector
opened a 3 dB gate 93 times a minute in AM and the new one never did; weak
steady carriers that the old detector muted for 8–46 % of the time were not
muted at all. Two existing tests were changed on purpose for the hang time.

Checks on the workstation: `make test` (65 tests), `make test-gain`,
`make test-waterfall`, `make check` and whitespace checks pass.

Not done: anything on BOATPI5, real noise or interference, and the owner's
listening on DCA Tower at squelch 3 and 6. The advice for the deployed 0.6.0
stays squelch 6 or higher, or 0.

Next at that point: item 3 (AM audio), which needs the owner's decision about
IQ recordings, then item 4 (FM de-emphasis). Item 4 has since been built; see
above.

## Upgrade item 1 in source: converter readout and gain measurement — 2026-12-09

After the review below, the owner selected items 1–4 of the
[upgrade plan](../CLAUDE%20REVIEW/CLAUDE-UPGRADE.md), to be built one at a time
starting with item 1; items 5–7 await discussion.

**Item 1 is implemented in source as API/radio 0.7.0. It is not deployed.**
BOATPI5 was not contacted for this work and still runs `calibration-20261206`,
API/radio 0.6.0. No receiver was opened, tuned or measured.

What was built:

- The receiver measures the converter on every block (peak, wideband level,
  exact rail-hit count) and a noise floor on the channel's own scale. It
  publishes two-second averages, ten-second worst-case holds and a converter
  state: ok, close (under 6 dB of headroom) or clipping (any rail hit).
- The three voice pages show Converter headroom, Rail hits · last 10 s and the
  state, with the averages under the existing level tiles.
- A **Find best gain** panel starts a bounded measurement of every tuner gain
  step on the frequency being heard (29 steps, about a minute, audio paused),
  returns to the gain that was set, and shows a chart, a table and a suggestion.
  Drafts fill the RF gain selector only; Apply receiver settings is unchanged.
- New receiver action `gain_sweep`; new module `services/radio/sdr_radio/measure.py`;
  new page script `web/static/gain.js`. No new container, permission, dependency,
  stored file or database change.

Read [operations](operations/gain.md),
[ADR 0007](decisions/0007-converter-headroom-and-gain-measurement.md) and the
[test record](testing/2026-12-09-gain-measurement.md).

Checks, all on the workstation with synthetic data: `make test` (lint and 54
tests), `make test-gain` and `make test-waterfall` in Chromium, Firefox and
WebKit, `make check` and whitespace checks pass. A replay through the real AM
DSP with a modelled front end returned the gain its parameters predict. The
software tests now run here: Python 3.14 was installed for this user with uv,
and the matching Playwright browsers were downloaded. Nothing else on the
workstation was changed.

Not done, and not to be assumed: the ARM64 image build; step timing, CPU use and
status size on BOATPI5; any measurement on a real signal; physical Safari, iPhone
or TV browsers. The plan calls for one measurement on ATIS and one on a weather
channel **with the owner present**.

Next: the owner decides when to deploy 0.7.0. Then item 2 (squelch detector),
item 3 (AM audio) and item 4 (FM de-emphasis), one at a time. The parent
repository's summary was not changed, because the deployed state is unchanged.

## Claude review and proposed upgrade plan — 2026-12-09

The owner asked Claude to review the project and the receiver design, and to
explain RF gain, clipping and static on the aircraft band. The findings, the
evidence and a proposed plan are in
[CLAUDE REVIEW](../CLAUDE%20REVIEW/README.md): read
[REVIEW.md](../CLAUDE%20REVIEW/REVIEW.md) and
[CLAUDE-UPGRADE.md](../CLAUDE%20REVIEW/CLAUDE-UPGRADE.md). At the time of the
review nothing in that plan was implemented; item 1 has since been built in
source, as recorded above. The recommended first release is the
converter-headroom readout with a gain sweep, plus the squelch detector fix.

This was a review only. No application code, image, deployment, receiver
setting, host configuration or service was changed. BOATPI5 was read over SSH:
the receiver was idle, stopped by the operator at 16:25 EST, and was left that
way. No RF command, scan, sweep or restart was issued. The release remains
`calibration-20261206`, API/radio 0.6.0.

Owner reports that supersede the stopping point below: a **Flamingo+ FM v2**
broadcast-FM bandstop filter is now fitted, and ferrite chokes have been added
to several cables including the antenna's SMA lead. These are owner reports,
not measurements; the with/without comparison at matched settings is still
owed. The owner's last applied settings were 119.100 MHz AM, manual gain
19.7 dB, squelch 3 dB.

Main findings: speaker loudness does not indicate RF gain, because the audio
leveler brings noise and signal to the same volume; the page does not display
converter clipping although the receiver measures it; squelch below about 6 dB
opens on noise because the detector reads only 1.3 ms of each block; NFM has no
de-emphasis. The estimated useful gain window of 20–33 dB is extrapolated from
recorded snapshots, not a measured sweep.

`RSP1B SDRplay/` holds owner-supplied SDRplay documents and the vendor API
installer for an optional future SDR. At the owner's direction on 2026-12-09
they are tracked, except the 159 MB SDRconnect archive, which is Git-ignored and
stays local because it exceeds GitHub's per-file limit. See the
[catalog](../RSP1B%20SDRplay/README.md); sizes and hashes are in the reference
manifest. The files were scanned for credentials and private addresses before
publishing and were not otherwise reviewed. No SDRplay hardware is selected,
installed or tested; do not run the installer or deploy SDRconnect outside an
owner-selected task.

Checks: child `make check` and whitespace checks pass. The software tests were
not run, because this workstation's `.venv` points at a Python 3.14 that is not
installed here. This workstation also lacks the internal CA that issued Gitea's
certificate; at the owner's instruction the Gitea server is trusted by pinning
its public key for each Git command, without changing Git or keychain settings.
Claude's commits use the joint attribution described in the review folder's
README. Compare `git rev-parse HEAD` with Gitea `main` for synchronization.
Earlier checkpoints below are historical where superseded.

## Owner stopping point: aviation working — 2026-12-06

**Stop work for today after this documentation closeout.** The owner confirms
aviation radio is now working. This supersedes the earlier pending owner-listening
status; weather speech was already confirmed. Resume only the next owner-selected
task. No unattended testing, scans, retuning, `rtl_test` run, soak, deployment or
reboot is requested. Leave the working services and existing timers alone; normal
timer expiry is expected, and RF must not restart automatically.

The owner has purchased an **FM filter**, expected this week. Model, pass/reject
bands, connectors and measured performance are not yet recorded. It has not
arrived, been fitted or been tested, so today's success precedes that filter.
If the owner selects this next, identify the filter when available and compare
with/without it using matched frequency, gain, squelch and antenna placement.
Do not install or infer a specific product as part of this stopping point.

Current source/images remain **`calibration-20261206`, API/radio 0.6.0** on HTTPS
9443. The exact selectors were read and confirmed. Closing observation at
**22:53:32 EST / 03:53:32 UTC December 7**:

- Aircraft Voice, **DCA Tower 119.100 MHz AM**, 8 kHz total RF bandwidth.
- Manual RF gain **32.8 dB**, squelch **4 dB**, saved/applied **0 ppm**.
- RTL AGC **off**, tuner AGC **off**; separate audio leveling remains implemented.
- **323 seconds** remained on the existing task; zero software queue drops in
  this snapshot. This is not a long-duration/USB-loss acceptance result.
- All five SDR/navigation containers healthy, with zero automatic restart counts;
  all seven checked parent units active. No service, host, RF or timer mutation
  was made by this closeout. Raw observation is ignored under
  `local/validation/closeout-20261206/`.

These are current session settings, not new defaults or a claim that this exact
carrier was the only one heard. New Aircraft forms still start at manual 28 dB
when supported; active settings are retained and saved PPM is shared. Preserve
the direct-USB arrangement, existing Wi-Fi, self-signed HTTPS/login and navigation.
Fine FFT/waterfall and explicit calibration workflow remain deployed. DNR,
noise blanker, 8.33 kHz mapping, ADS-B and other unfinished modules remain open;
CH 16 intelligible voice, broader coverage and remaining physical-browser/
recovery/load gates are not closed by the owner's aviation confirmation.

Updated README/AGENTS, Aircraft operations/validation, roadmap/module status and
parent summaries. Child `make check` and parent `make check` pass; only documents
changed, so no new RF/browser benchmark or software-test campaign was run.
Existing 40-test/three-engine evidence belongs to the prior calibration milestone.
The `rtl_test` procedure remains research-only and unscheduled. See
[owner validation](testing/2026-12-06-aircraft.md#owner-listening-confirmation-and-closeout).
Earlier checkpoints below are historical where superseded.

## Automated clock-tool investigation — 2026-12-06

The owner asked about `rtl_test -p`. [Research and a concrete bounded trial](research/automated-clock-calibration.md)
now document its sample-count-versus-host-clock method, integer current/cumulative
PPM, optional `-p60` reporting interval, USB timing/loss limitations and possible
GSM/LTE reference alternatives. Do not treat a reported integer as an automatic
new correction, especially when deciding 0 versus +1 ppm.

Read-only BOATPI5 checks verify `/opt/rtlsdr/bin/rtl_test -h`, expected library
linkage and matching archived pinned source. NTP/chrony were synchronized; skew
was 1.032 ppm in the snapshot, not a measurement of the SDR. Archived-source
review also found a suspected inverted startup-discard condition; no patch was
made. No packages/images/source runtime, time service or device owner changed.
WX5 remained active at 162.450 MHz, manual 28 dB, open squelch and saved PPM 0.
No benchmark, RF command, restart or new calibration occurred. The existing
`calibration-20261206` API/radio 0.6.0 release remains selected.

README, AGENTS and calibration operations link the findings. Child scaffold/
link/hash and whitespace checks pass; application code is unchanged. Raw native
observations are ignored in `local/validation/rtl-test/`. The prepared next
experiment is a roughly ten-minute, 60-second-report test with exclusive USB,
reference-clock observations and guaranteed receiver/resolver cleanup. It will
interrupt live SDR audio; it is not started or scheduled by this investigation.
A more accurate RF reference would be needed for stronger calibration claims.
Continue the owner's selected next task; preserve their current listening.

## Fine spectrum and weather PPM inspection — 2026-12-06

Selected release: **`calibration-20261206`, API/radio 0.6.0**. The owner supplied
two SDR# photos and requested fine calibration zoom. Both original images are
preserved/cataloged in `PPM Photos/`; their generic receiver's 27 ppm is not this
Blog V3's measured correction.

All three voice pages now share spectrum/waterfall zoom down to ±1 kHz, genuine
23.4375 Hz FFT bins (±24 kHz fine coverage), a Hz/ppm marker and peak positioning.
A held Weather signal can populate a PPM draft, but only explicit Start/Apply
changes RF. Successfully applied correction persists in a protected serial-bound
software file across voice modules and restarts. No EEPROM writes. Read
[operations](operations/calibration.md), [ADR 0006](decisions/0006-fine-spectrum-and-calibration.md)
and [evidence](testing/2026-12-06-calibration.md) before further calibration.

Measured WX5 at 0 ppm peaked about −141 Hz, and at +1 about −23 Hz; returning to
zero reproduced the offset. WX1 was near zero at 0 ppm and about +211 Hz at +1.
**Final shared baseline remains 0 ppm**: station-dependent differences are
unresolved, and there is no evidence for a 27 ppm error. +1 is a useful explicit
WX5 experiment, not an established absolute dongle calibration. Longer controlled
warm-up and a more precise reference would be needed for stronger accuracy claims.

40 software tests, offline and actual-live Chromium/Firefox/WebKit checks pass,
including fine plots, marker/draft, live audio media clocks and phone layout.
39-file deployed source audit, Compose/NGINX, resource/state-size and health
checks pass. Radio used about 31–55% of one core/73–74 MiB with zero software
queue drops in short observations; USB loss and sustained load remain unmeasured.
Scoped receiver restart proved saved +1 recovery to idle and explicit subsequent
inheritance/readback; final 0 was saved/read back and backed up. Only API/radio
were deployed; radio had one deliberate persistence restart. Gateway/navigation
IDs/start times/restarts, host network/TLS/login/USB and marine feeds are unchanged.
Parent checks pass 14 tests. Protected `.before-calibration` selectors and an
online database backup retain the previous runtime. Raw evidence is ignored.

Final task: **WX5 162.450 MHz NFM, manual 28 dB, open squelch, PPM 0**, bounded
30-minute timer. Diagnostic client logged out. Owner should reload Weather,
Listen live, choose ±2.5/±1 kHz and Find peak; **Take control & apply settings**
claims the current task if desired. Start WX5 again if its timer expired. Do not
run further automatic retunes while the owner inspects/listens. No unattended
scan, soak or reboot. Future decoder integrations must explicitly reuse saved
PPM; currently only the three voice modules are implemented. Earlier checkpoints
below are historical where superseded.

## Voice waterfall — 2026-12-06

Selected release is **`waterfall-20261206`, API 0.5.3 / unchanged radio 0.5.2**.
The owner requested a waterfall for the tuned frequency. Aircraft, Marine VHF
and Weather now display a two-minute local history of existing FFT snapshots,
with ±24/48/96 kHz display span, color floor, Pause/Resume and Clear. White/cyan
markers show carrier/filter edges. These controls never tune RF or alter audio.
The display uses ~1 Hz snapshots / 1.5 kHz spacing; it is not continuous capture
or fine PPM measurement. History is cleared on tuning/settings epochs and labeled
historical when stopped/stale. No RF/DSP/image changes were made to the receiver.

33 software tests and offline three-engine waterfall behavior checks pass.
Deployed three-engine UI/390-pixel layout checks pass without RF commands;
initial deployed checks saw an idle receiver, so live-row acceptance is pending.
Source audit (38 files), Compose/NGINX and service health pass. Only API was
recreated; radio/gateway/navigation runtimes are preserved. The API recovery rule
stopped reception as designed. Prior selectors/database backup retain rollback.
See [waterfall validation](testing/2026-12-06-waterfall.md) and
[operations](operations/aircraft.md#waterfall).

The owner was most recently on WX1 / 162.550 MHz, automatic tuner gain, squelch 0,
PPM 0, and was asked to reload Weather and Start again. No diagnostic client owns
the radio. A live-waterfall feedback question is pending; do not automatically
retune for tests. Continue with their listening feedback or selected next work.
Earlier checkpoints below are historical.

## Aircraft 8 kHz / PPM / manual gain — 2026-12-06

Selected release is **`aircraft-filter-20261206`, API/radio 0.5.2**. The owner
requested 8 kHz AM bandwidth and PPM verification, then raised DNR and manual
RF gain. AM now has a 2,049-tap ±4 kHz channel filter; NFM remains unchanged.
The UI shows applied total bandwidth, PPM and hardware AGC configuration. RTL
AGC is explicitly disabled; new Aircraft selections start at manual 28 dB when
supported, squelch 0 and PPM 0. Numeric gain disables tuner AGC. Active settings
are retained. Audio leveling remains enabled; DNR/noise blanking are future work.

33 software tests, native ARM64 builds, source/Compose/NGINX checks and three
browser-engine playback/layout checks pass. Live UI PPM **0 → +1 → 0** at
119.100 MHz preserves carrier/timer and resumes MP3. This proves configuration,
not absolute RF calibration. Zero software drops in the short live snapshot;
receiver used about half of one CPU core and 70 MiB. All containers/units healthy;
only API/radio were recreated. Prior selectors/database backup retain rollback.
See [filter validation](testing/2026-12-06-aircraft-filter.md) for evidence,
limitations and the two private test-harness fixes.

The diagnostic task is **stopped/unclaimed**, PPM restored to **0**. Owner should
reload Aircraft, select DCA Tower 119.100, then Start reception to own the trial.
Do not resume automated tuning while they listen. Keep direct USB and current
antenna placement; human comparison of speech quality is pending. DNR/blanker
research and future evaluation are recorded; neither feature was enabled.
Earlier checkpoints below are historical.

## Direct USB restores aircraft audio capture — 2026-12-06

The owner removed the USB extension, plugged the SDR directly into BOATPI5 and
moved the Pi closer to the antenna. The SMA extension remains removed. The
requested same-setting test at 119.100 MHz AM / gain 28 dB / squelch 0 no longer
shows the dominant 1,634/2,451 Hz whine. Sample-rail readings returned to zero,
with zero software queue drops. Prior gain reduction and receiver restart had
not cleared it with the USB extension. See [incident evidence](testing/2026-12-06-usb-extension.md).

Keep the direct USB arrangement for current bench listening. Pi placement and
USB connection changed together, so the cable alone is not proven defective.
The physical reconnection was detected by the resolver; no driver, image,
account, network or navigation change was made. Current release remains
`aircraft-controls-20261206`, API 0.5.1 / radio 0.5.0.

DCA Tower is now left receiving at 119.100 MHz AM, 28 dB gain, open squelch, on
a 30-minute timer for owner listening. The owner was asked to confirm whine-free
browser audio; capture recovery is verified, human feedback is pending. Do not
run more automated tuning while they listen. Horizontal antenna positioning
was reported clearer than vertical in this room; final rod length after the
suggested longer-length test remains unconfirmed.

## Squelch Apply control handoff — 2026-12-06

Current release: `aircraft-controls-20261206`, API **0.5.1**, unchanged radio
**0.5.0**. The owner hears aircraft-page audio but reported a nonworking slider/
Apply button. The diagnostic session still owned the receiver, leaving Apply
silently disabled while the slider remained editable. The shared VHF/Weather/
Aircraft UI now offers **Take control & apply settings** for that case, preserves
the confirmed carrier/timer and shows applied squelch versus unapplied changes.
The slider remains selection-only until Apply. Reload the browser shell once.

Thirty software tests pass. Chromium verified actual squelch 30 closes the gate,
0 opens it, MP3 resumes and 119.850 MHz AM/timer are retained despite a different
selected carrier. Firefox/WebKit verified enabled handoff, draft feedback,
wrong-section disabling and 390-pixel layout without RF commands. Source audit
(37 files), Compose/NGINX and all service health checks pass. Only the API
container was recreated; radio/gateway/navigation runtime IDs remain unchanged.
Protected `.before-controls` selectors and a database backup preserve rollback.

119.850 MHz AM was explicitly restored after API recovery, open squelch, with a
30-minute timer; no further automated retuning is needed. The owner can take
control with Apply after reloading. Hearing audio is owner-reported; clear,
intelligible aircraft voice remains a distinct acceptance question. See
[Aircraft operations](operations/aircraft.md) and the
[controls evidence](testing/2026-12-06-aircraft.md#squelch-control-handoff-fix).
Earlier release checkpoints below are historical.

## Aircraft AM / DCA test channels — 2026-12-06

The owner selected Aircraft Radio next and reports a location about three miles
west of DCA. Their five frequencies are built-in dated choices: Tower 119.100,
Potomac Approach west/south 119.850, Final Approach 124.700, D-ATIS 132.650 and
Potomac Departure west 118.950 MHz. Aircraft uses real AM envelope demodulation;
Weather/VHF retain NFM. Release is `aircraft-20261206`, API/radio 0.5.0.
See [operations](operations/aircraft.md), [ADR 0005](decisions/0005-aircraft-am.md)
and [evidence](testing/2026-12-06-aircraft.md).

Direct/25 kHz step selection, presets, scanning/seek/Stop, spectrum/activity and
shared MP3 are available. Page navigation/selection never tunes; mode changes
reset filter/audio epochs. Tests pass (27); native ARM64 builds and initial
Compose/NGINX/source checks pass. Five actual carriers were tuned; brief activity
appeared on 119.850/124.700, while ATIS was weak. Actual understandable aircraft
speech remains to confirm. ADS-B, 8.33 kHz labels, adjustable filters and exports
remain disabled/unimplemented as described in the runbook.

Only API/radio changed; navigation, gateway, USB/driver policy, Wi-Fi, TLS/login
and database schema are preserved. Protected before-aircraft selectors and an
online database backup retain Weather rollback. No reboot or network changes.
Chromium control/AM↔NFM/navigation/Stop/mobile and Firefox/WebKit listener-only
checks pass. Personal presets can add other valid carriers to the scan list;
a real custom-list scan/Stop passes after an initial UI probe timeout, recorded
in the evidence file. Final 37-file/Compose/NGINX audit passes; all services are
healthy and gateway/navigation runtimes unchanged. Potomac Approach 119.850 MHz
was left receiving in AM, squelch open, on a 30-minute timer for owner feedback.
Do not restart/re-tune it solely for another routine test. Earlier checkpoints
below are historical; the Aircraft task supersedes the request to leave Weather
listening undisturbed.

## Weather Radio upstairs — 2026-12-06

The owner moved BOATPI5 upstairs and requested weather listening. Wi-Fi default
route and boot recovery are verified; SDR/navigation services are healthy.
The selected release is `/srv/travboat-sdr/releases/weather-20261206`, API/radio
0.4.0. Only API/radio were replaced; navigation, gateway, host/USB/network policy,
certificates, accounts and SQLite schema are unchanged. Before-weather selectors
and an online database backup retain the VHF rollback path.

Weather now has seven NOAA carriers, direct/preset selection, scan/seek/stop,
shared MP3, spectrum/activity and a bounded compare-and-listen action. Strongest
measured upstairs was **162.450 MHz (WX5)** at 36.9 dB above estimated local noise;
162.550 MHz (WX1) followed at 35.3 dB. These do not identify stations or forecasts.
See [operations](operations/weather.md) and [validation](testing/2026-12-06-weather.md).
Twenty-four tests and scaffold checks pass; Compose/NGINX and 36 deployed file
hashes pass. Chromium control/audio/navigation/mobile checks pass. The next
control test was interrupted when the owner reported a brief audible burst.
Firefox/WebKit subsequently passed listener-only audio/navigation/mute/mobile
checks without RF commands. Final services remain healthy and gateway/navigation
runtimes unchanged. Automated tuning ended; WX5 was left running with squelch 0
and a 30-minute limit.
The owner subsequently confirmed **clear, continuous weather speech** on WX5.
This establishes the first end-to-end weather voice reception/browser-speaker
proof. Do not interrupt owner listening to rerun tests. Next useful work is
the owner-selected radio task; CH 16 voice remains a separate open goal. SAME/alerts, other decoders and all marine exports remain disabled.
Earlier network/release checkpoints below are historical.

## Wi-Fi selected for upstairs SDR — 2026-12-06

The owner clarified that dependable Wi-Fi for third-floor SDR work with USB-C
power is the immediate need; fast automatic switching is unnecessary.
The parent now selects `wlan0` only for the existing static management address,
default route and unchanged DNS. The replacement SSID uses 5 GHz WPA2-Personal.
Ethernet is unaddressed; no bond or failover helper remains. Read
[parent operations/recovery](../../../docs/operations/boatpi5-wifi.md) and
[ADR 0013](../../../docs/decisions/0013-boatpi5-selected-wifi.md).

Fresh SSH, verified SDR login/Home/state, navigation HTTPS/native VNC login and
SMB TCP reachability pass over Wi-Fi. All five app/navigation containers retain
IDs/start times/images, are healthy and have zero restarts. No RF task, app
release, certificate, account or navigation feed changed. The final transaction
is confirmed and test/rollback timers are inactive. Earlier bond failback trials
were unreliable; their host/controller changes were removed or restored.
Do not resume automatic failover or assume a cable selects wired management.

The URL/login files remain under ignored `local/access/` and keep the same
address. Raw evidence is ignored under `local/validation/wifi/`, with final
`selected-wifi-*` and `access-selected-wifi.json` records. No host reboot or
physical move occurred; first upstairs/Wi-Fi-only boot, signal/coverage and
recognizable CH 16 voice remain open. Use a clean shutdown before removing power,
then verify website/receiver after the owner moves it. No unattended work is
scheduled. Earlier networking checkpoints below are historical.


## Replacement Wi-Fi connection validated — 2026-12-06

The owner supplied a replacement SSID. It advertises WPA2-Personal/CCMP and
successfully associates on 5 GHz channel 36 at about −46 dBm. Isolated DHCP
and gateway connectivity pass, including a separate probe with `wlan0` as the
only member of an active/backup bond. All four gateway pings pass in each
namespace test. This is not a WPA3, full failover or throughput acceptance.
Read the [parent assessment](../../../docs/operations/boatpi5-wifi.md).

Temporary test networks/leases were cleaned up and the radio restored to the
host. The Pi still uses its original Ethernet address/routes; persistent Wi-Fi
and the production bond/address migration are not installed. All app/navigation
container IDs/start times remain unchanged and healthy with zero restarts.
Credentials and raw `boatpi-*` evidence stay ignored under `local/`. No SDR
retune or navigation restart occurred. Next is the parent-owned recoverable
address migration and actual wired/Wi-Fi/application validation before moving.
The initial Wi-Fi findings below remain historical context.

## Upstairs reception / Wi-Fi assessment — 2026-12-06

The owner reports the receiver is in the basement and wants to move BOATPI5
upstairs using a VLAN 5, 5 GHz WPA3-Personal/802.11r SSID, retaining its existing
IP. Host networking belongs to the parent; read its
[assessment and migration gates](../../../docs/operations/boatpi5-wifi.md).
The Pi sees a strong channel-36 signal, but two bounded, address-free tests
reject FT-SAE before password verification. Ordinary WPA3-SAE compatibility is
still unproved; an AP comparison has been requested. A proposed Ethernet/Wi-Fi
active/backup bond passes isolated Netplan generation, not live failover.
No persistent host configuration, package, app release, Ethernet route or
address changed. All five app/navigation containers remain healthy. Temporary
probe units/configuration were removed. Private evidence/helpers and the
mode-0600 Wi-Fi credential remain under ignored `local/`; never commit them.
Keep the current wired connection until association and the migration are
validated. No RF retune, navigation restart or physical move was performed.

## Marine VHF deployed for listening validation — 2026-12-06

The owner approved Home and authorized VHF next. Selected release is
`/srv/travboat-sdr/releases/vhf-20261206`, API/radio **0.3.0**. Read
[operations](operations/vhf.md), [ADR 0004](decisions/0004-vhf-acquisition-and-audio.md)
and [validation](testing/2026-12-06-vhf.md). Earlier Home/foundation entries below
are historical. Website/login/TLS/database policy and navigation are unchanged.

Marine VHF now tunes the real receiver and sends NFM audio to the browser.
U.S. ship/shore channels, CH 16/9, direct carrier entry, favorites, squelch/gain/
PPM, bounded listening, scan/seek/stop, current-passband FFT and activity work.
Another browser can listen; task changes require explicit takeover. Stop receiver
is shared; local audio controls are independent. Home reports actual active
state. The receiver starts idle and returns idle on API/receiver recovery.

The existing pinned bias-tee-off Blog library owns one USB handle. Native
NumPy/SciPy DSP under Python 3.14 processes 1.536 Msample/s IQ to 24 kHz mono PCM.
A protected Unix socket connects API/radio; one FFmpeg MP3 encoder fans out to at
most four listeners. Radio remains non-root/networkless with exact USB access,
read-only root and no capabilities. Its limits are now 1.5 CPUs/256 MiB/48 PIDs.
Parent provisions `/var/lib/travboat-sdr/ipc` root:10001 mode 2770; socket 0660.
Command audit is bounded; received IQ/audio is not recorded automatically.

Twenty-one tests pass. Actual sampling, stream bytes, retune/epoch invalidation,
Stop, controller conflict/takeover, scan progression, API restart to idle and
receiver kill/recovery to idle pass. Chromium/Firefox/WebKit play live streams
across Home/VHF navigation and retuning, with desktop/390-pixel checks. These
checks do not prove voice through the owner's speakers. CH 16 was quiet in the
short observation. A bounded weather comparison found stronger carriers at
162.450 and 162.550 MHz; the Weather page remains unfinished.

The first owner VHF Start attempt was silent because their open Firefox retained
old Home scripts while loading the new VHF panel. Reloading the tab restored
controls; an explicit CH 16/squelch-0 start now shows Playing live NFM. The owner confirms **hearing hiss**, establishing real receiver-to-speaker audio
with squelch open; recognizable voice is still unconfirmed. Leave that owner browser task alone while they test;
its selected 30-minute duration still applies. Reload after website upgrades;
section navigation alone does not replace scripts. No further RF mutations are
needed for closeout.

The owner reports supplied telescopic elements, about 3–4 feet extended each,
and a location about five miles from water. Those estimates are not a measured
antenna installation. Next useful work is reception/UI refinement and recognizable CH 16 voice, or
the next owner-selected module.
Full-band sweep/Home survey, voice/coverage acceptance, physical Safari/iOS,
physical USB hotplug, host boot/power loss, full release rollback, sustained load
and transport-loss measurement remain open. GPS/AIS/navigation exports stay off.
No unattended scan, soak or reboot is scheduled. Parent records the verified
child commit after separate synchronization.

## Live Home receiver status — 2026-12-06

The owner selected Home status before moving to Marine VHF. Home now reports
actual USB identity/serial, detected tuner family, supported gains, clock values,
sampling/PPM configuration, access/owner state, versions, service heartbeat/uptime
and BOATPI5 uptime, memory, CPU load/temperature and kernel. The receiver is open
and idle; no samples are acquired. Refresh and page navigation read cached state
without reopening or tuning USB. Reception survey and all live modules remain
unimplemented, clearly labeled separately.

Read [ADR 0003](decisions/0003-receiver-status-service.md) and
[operations/evidence](operations/home-status.md). Selected source release is
`/srv/travboat-sdr/releases/home-status-20261206`; API/backend version 0.2.0.
The third container, `travboat-sdr-radio-1`, uses non-root UID 10002, one exact USB
node/group, no network/capabilities/Docker socket and a read-only root. It uses
the checksum-pinned Blog driver plus an explicit bias-tee-off patch that also
suppresses EEPROM-forced power on open. No EEPROM was changed. Voltage is not
physically measured; do not claim otherwise or remove that patch as cleanup.

The actual driver reports the R820T/R820T2 family, 29 gains (0.0–49.6 dB), and
28.8 MHz RTL/tuner clocks. USB is 480 Mbit/s; it does not measure IQ throughput.
V3 remains owner-supplied model identity. Serial/private paths are excluded from
Git. A separate Realtek CDC ACM device is attached and was left untouched.
The parent now owns a narrow udev rule, exact serial selector and five-second
resolver/timer that releases only this dongle's DVB interface and maps/recreates
only its receiver container. `usbfs` is expected userspace ownership. Stop the
resolver timer before deliberately stopping the receiver or it will restore it.
The parent records ADR 0011 and rollback; prior foundation selectors/images remain.

Fourteen child tests and eight parent tests pass; Home checks pass in Chromium,
Firefox and WebKit at desktop/390-pixel widths. Repeated Refresh keeps one open.
An actual competing open is rejected busy. Controlled process suspension produces
stale API state and clears identity while other pages work; unpause restores idle
without reopening. Browser connection loss also clears live identity and recovers. Cached page
navigation preserves the original observation age and cannot restore stale identity.
All five app/navigation containers are healthy; navigation IDs/start times and
zero restart counts are preserved. No navigation feeds or shared exports changed.
The website/login/certificate/database/synthetic tone policy is unchanged.

Current scope is hardware identity/readiness, not full R0 acceptance: actual
acquisition, loss measurement, antenna suitability, physical hotplug, controlled
host boot/recovery, surveys and voice/audio DSP remain open. Next useful work is
owner Home feedback, then the remaining receiver/acquisition work for the selected
live module. Keep Home working as acquisition and later Marine VHF are added.
Commit/synchronize child and parent separately with CODEX/Matthew attribution;
parent closeout records the verified child commit. Earlier checkpoints below are
historical. No unattended scan, soak or reboot is scheduled.

## Website foundation deployed — 2026-12-06

The owner authorized starting the implementation plan. F0/F1 now runs on BOATPI5
HTTPS 9443: all eleven responsive page shells, login, saved presets/preferences,
USB-presence metadata, WSS state and synthetic browser audio. Live tuning/scans,
receiver/DSP/decoders, GPS and exports remain disabled. Frequency choices are
clearly labeled selected/not tuned. All original page goals remain in README,
AGENTS and the detailed picture guide.

Read the [operations runbook](operations/foundation.md) and
[dated validation](testing/2026-12-06-foundation.md) before changing the deployment.
Selected release is `/srv/travboat-sdr/releases/foundation-20261206`, Compose
project `travboat-sdr`, with NGINX/API only. The parent owns enabled `sdr.service`,
private IPv4 9443 binding/source policy, certificate/settings files and the
30-second metadata-only sysfs timer. Both containers are healthy, run as fixed
non-root users with read-only roots and have no USB/Docker socket. Navigation
containers retain original IDs/start times and zero restarts; all observed
navigation units remain active. The default DVB claim was not changed.

Owner decisions and feedback applied:

- Direct self-signed leaf/browser bypass, expiring **2029-01-02 00:00 UTC**.
  No new CA/trust-store installation; owner internal CA later. Automated HTTPS
  trusts the exact leaf with SAN verification; Git/SSH verification preserved.
- **SDR login must match BOATPI5 username/sudo password.** The generated initial
  account was renamed in place, its Argon2 hash replaced, saved settings retained
  and old sessions revoked. This is an independent app account requiring
  coordinated future rotation, not PAM/host authentication. There is one account.
- URL copied to the workstation clipboard and saved in ignored
  `local/access/website-url.txt`; actual credentials/instructions are in
  `local/access/SDR-login.txt`. Never commit those files or GLOBAL.env values.
- Owner reported a malformed page: actual Firefox showed a raw stale-login JSON
  response. The form was reopened; the code now returns a styled retry form with
  a fresh nonce. Focused regression and deployed verified login pass.
- Owner hears the synthetic tone. Initial encoding was too quiet; raised gain
  about 18.4 dB, measured −18.5 dBFS peak. Owner now reports it is pretty loud,
  with slightly more volume desirable as a reference for later live-radio work.
  No further gain change was requested. Physical Safari/iOS and other gates remain.

Validation includes ten passing API tests, three browser engines across all
11 pages and desktop/phone widths, saved preset roundtrips, audio/media-clock
continuity, isolated two-client local controls, verified TLS, Compose/NGINX
syntax, healthy containers, 7.5-second scoped API replacement with session/preset
persistence, SQLite online backup/isolated restore, and observed navigation
coexistence. Exact versions, limits, resolved failures and limitations are in the
record. No real RF, full load/thermal, USB, host reboot or power-loss acceptance
is claimed. SQLite 3.46.1 uses DELETE journaling pending the WAL patch gate.

Next useful work: remaining owner browser feedback, then R0 shared receiver
setup/ownership and the selected live section. Marine VHF CH 16 at 156.800 MHz
NFM remains the early listening goal; Marine Weather is also a priority. The
owner already authorizes setup/releasing the default DVB claim. Keep all eleven
pages usable and work on chosen modules independently. No unattended work or
marine feed enablement is scheduled. Parent ADR 0010/operations track the host
boundary; commit/synchronize each repository separately and verify Gitea HEAD.
Earlier planning-only stopping points below are historical.

## Implementation plan completed — 2026-12-06

The owner requested implementation planning, superseding the earlier research-only
stop below. This milestone delivers the [implementation plan](implementation-plan.md),
[eleven-module workbook](planning/module-workbook.md),
[validation/operations workbook](planning/validation-and-operations.md),
[architecture evidence](research/web-and-container-architecture.md) and proposed
[ADR 0002](decisions/0002-container-website-architecture.md). No application code,
Compose runtime, certificate, package install, driver change or RF test was made.

Preserve these new owner decisions:

- Build the **whole eleven-page website structure first**, then work on selected
  sections in any supported order. VHF → AIS → Aircraft Voice → ADS-B is an
  example, not mandatory sequencing. Working capabilities stay available while
  unfinished ones are clearly marked and disabled. Marine Weather remains a priority.
- Prefer Compose and modern Python/HTML, with responsive Mac/PC/tablet/iPhone
  behavior across Chrome/Safari/Firefox. The recommended split is NGINX, Python
  API, single-owner receiver supervisor, and an optional offline worker.
- **Self-signed server certificate with browser warning bypass initially.** The
  owner has an existing internal CA for a later switch. Do not create a new CA or
  require trust-store installation now. Certificate must cover the full end of
  December 2028; proposed expiry is **2029-01-02 00:00 UTC**. This browser exception
  does not disable Git/SSH/automated verification. Test physical-browser session,
  stream and secure-context behavior early; HTML audio is the compatibility
  baseline, PCM/worklet an independently verified lower-latency option.
- The owner explicitly confirms the dongle is unused and authorizes SDR setup/
  testing, including releasing its default DVB claim. No further permission is
  needed solely because Linux bound that driver. Preserve navigation and scope
  device changes with rollback when implementing the hardware milestone.

The [read-only SSH observation](operations/2026-12-06-planning-observation.md)
found aarch64/Ubuntu 26.04, an RTL2838 descriptor bound to `dvb_usb_rtl28xxu`,
current USB access limitations and no listener on 9443. Only connection host/user
keys were parsed from GLOBAL.env; no secret values were printed. USB was not
claimed/opened for reception. The descriptor does not independently prove V3
tuner/antenna/bias-tee status. Fresh Docker inventory was unavailable without
sudo authentication; no password was read for that attempt. The note excludes
an incorrectly named native-VNC unit probe from service conclusions. No host
configuration, running service or navigation feed was changed.

The proposed API uses Python 3.14/FastAPI/Jinja; the GNU Radio container uses
Debian-compatible Python 3.13 bindings. Typed module states, exclusive ownership,
bounded storage, offline UI/map fallback, recoverability and per-module gates
are documented. Exact runtime builds, RF performance and browser compatibility
remain unvalidated. Additional research records ARM64/package/license evidence
and a SQLite WAL patch-level gate. None is a dependency lock or acceptance proof.

README and AGENTS retain all eleven functional page sections and now summarize
the plan and owner corrections. Requirements, roadmap, integration, research
index and folder guides are aligned. Parent metadata/scopes are updated in their
own repository; the child tree remains ignored there. Child `make check` and
whitespace checks pass, including local links and all 13 reference hashes;
focused checks confirm eleven root page sections and eleven module cards with
validation/readiness gates. Parent `make check` passes for six registered projects
and four existing tests. No
browser/audio/RF/deployment validation is claimed by these documentation checks.

Next useful implementation task: **F0/F1, the complete website foundation**,
including synthetic audio and requested self-signed bypass tests. Then R0 shared
receiver access and independently selected module cards. Antenna, actual channel
region, private SANs/accounts, GPS producer and export endpoints are resolved at
the relevant milestone. SDR exports and navigation inputs remain disabled; no
unattended scan, soak or reboot is scheduled. Commit/push this unit with the
CODEX/Matthew helper and confirm HEAD against Gitea; parent closeout records the
verified child commit. Earlier “next work” directions below are historical.

## SDR research completed; planning deferred — 2026-12-06

**Owner stopping point:** this task was research/documentation only. Do not
begin the implementation plan, SSH inventory, software installation, driver
changes or RF tests until the owner requests the next task. Earlier “next work”
paragraphs below are superseded by this checkpoint; roadmap phases are backlog.

[research/README.md](research/README.md) indexes five detailed topic notes and
a nine-repository upstream snapshot: Linux/V3 drivers and SDR++; marine VHF and
weather; aircraft voice and AM/FM/HD Radio; AIS/ADS-B; weather satellites.
The owner clarified “airplay” to mean **Airspy / SDR#**. The supplied duplicate
NOAA link was corrected for AIS. All requested starting sources were reviewed;
current government/upstream evidence and source revisions are linked in context.

Preserve these findings:

- CH 16 **156.800 MHz NFM**, with intelligible client audio, is an early future
  goal. The research contains all 51 rows of the published U.S. USCG table and
  seven NOAA weather carriers. Duplex ship/shore choices, aliases, digital-only
  channels, regional differences and source inconsistencies remain explicit.
- RTL-SDR uses `librtlsdr`, distinct from Airspy/SDRplay device drivers. The
  Blog source's 24 MHz automatic direct-sampling threshold differs from the V3
  guide's 28.8 MHz description. Actual libraries/modes must be verified later.
- SDR++ publishes an Ubuntu resolute ARM64 asset, but its native/IQ server is
  not the requested multi-user website. Its inspected server permits one client.
  Package availability, source capabilities and successful deployment are separate.
- Aircraft 8.33 channel labels can differ from carrier frequency. FM is WFM;
  medium-wave AM needs suitable V3 HF sampling/antenna. nrsc5 supports digital
  FM and AM in the reviewed source; local HD service and decoding are untested.
- AIS-catcher/OpenCPN NMEA and readsb/tar1090 aircraft mapping are candidates.
  Moving GPS, stale data, offline maps and optional exports retain existing
  integration boundaries. No marine consumer was connected.
- NOAA 18/19/15 actual retirement dates are documented. Meteor M2-3/M2-4 LRPT
  has SatDump 72k/80k profiles, but catalog entries do not confirm live settings.
  Canada's Weatheradio ended in March 2026; Coast Guard marine broadcasts remain
  a separate regional source. Neither historical service is a presumed live test.

README and AGENTS still describe all eleven pages directly; they now include the
research checkpoint, CH 16 goal and HD Radio extension. Requirements, reference
catalog, picture guide and roadmap link to the findings. No runtime framework,
package/image, channel pack, endpoint, antenna or integration architecture was
selected. No new ADR is needed for this research-only checkpoint; the parent's
shared scope/registry and services are unchanged.

Validation: `make check` and whitespace checks pass, including local links,
JSON, exclusions and all 13 original reference hashes. Focused documentation
checks confirm eleven numbered page sections in each root document, the 51-row
U.S. table, seven NOAA carriers and nine full upstream commit IDs. Research
downloads are ignored in `local/research/2026-12-06/`; no upstream code was
installed, built or executed. No GLOBAL.env access, SSH, USB, Pi, browser, audio
or decoder tests occurred. External sources that blocked direct retrieval are
identified where relevant; the local manufacturer PDF was not newly parsed.

Commit/synchronize this documentation in the child using the established
CODEX/Matthew attribution. Confirm local HEAD against Gitea `main` at closeout;
GitHub mirroring remains owner-managed. Next useful work is owner review of the
research, followed by implementation planning only when requested.

## Self-contained README and agent requirements — 2026-12-06

The owner pointed out that README/AGENTS did not spell out the website's
functional goals sufficiently. Both root documents now contain dedicated
numbered sections for all eleven pages, including purpose, controls, displayed
data, listening/decoding workflows and relevant open choices. README puts the
product behavior before development procedures; AGENTS records the same scope
as implementation obligations and completion criteria for future agents.

Shared sections cover visual/responsive behavior, scan/seek/stop, client audio,
one-receiver ownership, persistence, offline operation, stale/error states and
integration boundaries. Marine VHF/weather remain first priorities; HF,
unknown-device investigation, boat-relative ADS-B, backup AIS and satellite
capture/imagery retain the previously documented intent. The detailed picture
guide supplements these root requirements and must not become their only home.
Keep README, AGENTS and the guide aligned when functionality changes.

`make check` and whitespace checks pass, including all original reference hashes.
A focused review verifies exactly eleven numbered page sections in each root
document. This changes documentation only; no host/radio/service work occurred,
and the parent scope/registry require no change. The intended three-file change
is committed/synchronized in this child using the CODEX/Matthew policy; compare
HEAD with Gitea `main` for current synchronization. Next implementation work
remains receiver inventory/backend selection and the marine listening proof.

## Detailed website guide — 2026-12-06

The owner clarified the purpose of all eleven website pages and requested a
close image review/high-level build guide. [docs/website-guide.md](website-guide.md)
now records every supplied picture's layout, controls, fields and visible state,
plus proposed behavior where pictures are incomplete. All 12 JPEGs were viewed
again, including all four sensor views; the originals remain unchanged.

Preserve the owner's priorities and additions: Marine VHF and Marine Weather
first; Aircraft Voice plus separate FM/AM; actual HAM **HF** despite the picture's
VHF/UHF content; unknown-device discovery/troubleshooting as well as known-sensor
decoding; ADS-B mapping relative to received boat GPS; receive-only SDR AIS
backup to the dedicated transceiver and possible display/web exports; satellite
RF capture, decoding and imagery. AM and ADS-B lack dedicated pictures but are
fully included as proposed designs, not omitted features.

The guide distinguishes owner requirements, observed reference detail and build
proposals. It includes shared audio/receiver ownership, snapshot/live/stale/error
states, sensor capture/replay, GPS loss, offline maps, AIS duplicate/export policy
and satellite scheduling/storage questions. The V3 guide and rtl_433 upstream
documentation support limited feasibility notes; no backend/version is selected.
README, requirements, roadmap, instructions and integration notes point to the
guide. Parent scope/handoff are updated independently for GPS/AIS/priorities.

This is documentation-only work. No SSH, USB/radio tests, installations, running
website, host changes or feed enablement occurred. Child `make check` and
whitespace checks pass, including local links and all 13 original reference
hashes. A separate coverage check confirms exactly 11 numbered page sections
and direct image links to all 12 JPEGs. Parent `make check` passes, including its
four existing tests. No UI or hardware acceptance should be inferred.

The reviewed documentation is committed/pushed through the shared attribution
helper. Compare local HEAD with Gitea `main` for current synchronization; the
parent closeout records the verified child commit. GitHub mirroring is unchanged.

Next useful work remains the bounded host/receiver inventory and backend
comparison, now guided by the marine listening priorities and the complete page
requirements. This review does not start an automatic scan or test campaign.

## Initialization — 2026-12-06

The owner requested `/init`, README and folder/file structure for a new SDR
sub-project, with Git synchronization to `TRAVBOAT-SDR`. This milestone is a
source/documentation scaffold only. No website, receiver backend, decoder,
HTTPS 9443 listener or export exists yet. BOATPI5 was not accessed or changed.

The owner's hardware is an RTL-SDR Blog **V3**, directly attached to BOATPI5 by
USB. The parent previously verified Pi 5/ARM64, Ubuntu 26.04.1 and Docker/Compose;
the receiver's identity, driver, antenna and reception remain unverified here.
Preserve the working navigation bench and its paused task status.

## Repository and references

Independent branch `main`, Gitea origin:
`https://gitea.sundesign.local:3500/sundema/TRAVBOAT-SDR.git`.
The supplied remote advertised no refs before initialization. The parent retains
the same six project paths and ignores this whole tree; its radio metadata and
scope are updated separately. Owner-managed GitHub mirroring is unchanged.

Added README/AGENTS, requirements, integration boundaries, research sources,
scope ADR, roadmap, operations/testing locations, web/services/deployment/config
folders, exclusions, checks and attribution/sync helpers. The copied commit
helper retains CODEX author/committer, AI disclosure and Matthew co-author credit.

All 12 existing JPEGs were visually reviewed and preserved byte-for-byte for
tracking as owner-supplied references. Their V4 label/example hosts/readings do
not describe this V3 installation. The existing V3 PDF remains unchanged and
ignored, with a tracked catalog and checksum; it was not parsed/rendered.
`docs/reference-manifest.json` records all 13 source-file hashes.

## Validation and synchronization

Child `make check` passes: scaffold structure, JSON, local documentation links,
Git exclusions, all 13 reference hashes, shell syntax and whitespace. Parent
`make check` passes for all six registry entries plus its four existing tests.
No credentials were read or included in the source. These results do not imply
hardware/software acceptance.

The initialization commit is pushed after these checks and attribution review.
For the current synchronization state, compare `git rev-parse HEAD` with
`git ls-remote origin refs/heads/main`; the parent closeout also records the
verified child commit. Pushes target Gitea only.

## Next useful work

1. Re-read this handoff, README/AGENTS, parent handoff and Git status.
2. Perform a bounded read-only host/USB inventory, including whether port 9443
   is available; record antenna/filter/LNA arrangement and required radio bands.
3. Research current ARM64 backend/driver/audio options and licenses; document
   receiver arbitration and SDR TLS/access design with the parent.
4. Build and validate one receive-to-browser-audio path, then expand the UI and
   scanning/decoder features against the supplied pictures.

Runtime/framework, audio transport, authentication, device permissions, regional
plans, retention, decoder support and downstream transports remain open. No
automatic test campaign is scheduled. SDR exports and navigation inputs remain
disabled; the Digital Yacht hardware is a separate unresolved model/integration.
