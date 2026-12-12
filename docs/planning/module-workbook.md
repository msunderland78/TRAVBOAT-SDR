# Independent module implementation workbook

**Plan, updated 2026-12-12.** The original eleven shells were built in F0/F1 of the
[implementation plan](../implementation-plan.md). The cards below add real
capabilities afterward. NAVTEX and Weather Fax bring the deployed shell to thirteen
pages in `marine-pages-20261212`; their radio setup is deferred. Numbering
matches navigation, not implementation order.
The cards retain the original plan; dated current milestones record implemented
work and partial acceptance. Remaining gates are not implied complete.
Use the [picture guide](../website-guide.md) for the detailed layouts/controls.

Every card inherits login/roles, server validation, visible receiver ownership,
Stop, bounded data, source/age, offline behavior and the common
[validation gates](validation-and-operations.md). A quiet channel or a successful
USB open is not proof of successful reception. Replay validates software, not
local antenna coverage. Record the difference in each acceptance report.

## Dependency map and delivery choices

| Shared capability | Modules that need it |
| --- | --- |
| F1 website/auth/state/persistence | All pages, including unfinished placeholders |
| R0 USB access and task arbitration | Every live RF task |
| Shared voice demodulation, squelch and browser audio | VHF, Weather, Aircraft Voice, FM, AM, HF |
| IQ survey/capture and spectrum | Home survey, listening plots, Sensor Sniffer, satellite capture, future NAVTEX/fax recordings |
| Native decoder adapter | AIS, ADS-B, known sensors, optional HD Radio, NAVTEX/fax (unselected) |
| Fresh boat-position contract | Boat-relative ADS-B; optional AIS maps/pass planning |
| Offline job/artifact service | Satellite/fax image decoding; sensor and NAVTEX replay |

For example: F0/F1 → R0 + NFM audio → VHF → AIS adapter → AM aircraft voice →
ADS-B/map. AIS does not require Aircraft Voice or FM; ADS-B does not require
AIS exports or a live GPS feed to prove its map with labeled replay positions.
Marine Weather can follow VHF with little additional DSP work. Separate antenna
requirements still apply when changing bands.

## 1. Home / RTL-SDR

**Current milestone, 2026-12-06:** live device identity, exclusive idle ownership,
software/host status, read-only Refresh and stale/error handling are deployed.
See [evidence](../operations/home-status.md). The owner approved Home before Marine
VHF. Home now also shows the active VHF task; shared Stop/control handover are
implemented. Reception surveys remain open.

**Prerequisites:** F1 for application status; R0 for real hardware state; capture
engine for the optional reception survey.

1. Build the reference's device/status and reception-check panels. Show app and
   backend versions, device presence, detected identity, driver, sample loss,
   active task/mode/frequency, operator and last update. Mark unknown facts unknown.
2. Connect capability discovery to all thirteen navigation entries. Expose why a
   module is unfinished, disabled, missing a dependency or waiting for hardware.
3. Add Refresh as a read-only operation. Show existing task progress and provide
   authorized Stop/switch controls independent of the selected page.
4. Add a separately enabled, bounded survey: selected frequency ranges, duration,
   dwell, sample rate and storage estimate. Explain which active task it displaces;
   display progress/cancel and timestamped results/history.
5. Keep update information read-only. Package installation belongs in release
   operations, not the pictured update button.

**Validate:** unplugged/permission-denied/busy/crashed/recovering states; status
refresh does not open/retune USB; survey cancel releases ownership; results age
correctly; no fake antenna score or implied continuous monitoring during sweeps.
**Ready:** basic status can ship at F1; live hardware status and surveys are
separately gated additions. Failure of survey leaves ordinary status available.

## 2. Marine VHF

**Current milestone, 2026-12-06:** NFM tuning/audio, U.S. channel pack, controls,
scan/seek/stop, current-passband FFT and activity are deployed. Browser-engine,
ownership and scoped recovery checks pass. Voice/coverage acceptance, full-band
sweep and remaining operational gates are open. See
[validation](../testing/2026-12-06-vhf.md) and [operations](../operations/vhf.md).

**Prerequisites:** R0, common NFM/audio/FFT engine, selected regional channel pack.
Research: [marine channels](../research/marine-vhf-and-weather.md).

1. Convert researched regional records into a versioned data pack with channel
   label/aliases, ship-transmit and shore-transmit carriers, purpose, voice/data
   flag and provenance. Do not blindly turn disputed source-table rows into code.
2. Build searchable list, prominent confirmed channel/frequency, CH 16/CH 9,
   previous/next, direct entry and favorites. Make duplex ship/shore listening
   choices explicit. Exclude CH 70 DSC and AIS from ordinary voice scanning.
3. Add NFM filtering, gain/PPM settings, squelch and client audio. Start CH 16 at
   **156.800 MHz**; accept a tune acknowledgment separately from audible reception.
4. Add scan list, dwell, signal-open threshold, hang time and resume; distinguish
   repeated scan from one-result seek. Stop must work while holding or sweeping.
5. Add bounded sweep/history and spectrum labels. A sweep outside the current
   capture passband interrupts listening and must say so.

**Validate:** replay voice/squelch thresholds and scan transitions; CH 16/9
frequencies and duplex selections; competing clients; stop while holding; old
audio flushed after retune; persistence. On BOATPI5, hear intelligible received
voice through actual client speakers with timestamp/settings evidence. If CH 16
is quiet, retain its live-audio gate as inconclusive and use a receivable weather
broadcast to diagnose the common NFM path. Do not transmit to create a test.
**Ready:** live tune/audio, scan/seek/stop and failure handling pass; separately
track CH 16 reception if no traffic is heard during the bounded observation.

## 3. Marine Weather

**Current milestone:** seven-channel NFM listening, scan/seek/stop, presets,
comparison with strongest-carrier tuning, spectrum/activity are deployed.
Upstairs RF comparison passes; the owner confirms clear continuous WX5 speech.
Broader coverage/physical-browser and operational gates remain open.
See [Weather evidence](../testing/2026-12-06-weather.md).

**Prerequisites:** common NFM/audio engine; no dependency on completing every
VHF control. Research: [regional weather](../research/marine-vhf-and-weather.md).

1. Provide the seven NOAA frequencies **162.400, 162.425, 162.450, 162.475,
   162.500, 162.525, 162.550 MHz**, with frequency-first labels and sourced station
   information. Keep channel-number conventions explicit.
2. Implement channel comparison/list, direct/favorite tune, scan/seek/stop,
   squelch, spectrum/activity and continuous client audio.
3. Save a preferred weather station and make returning to it simple without
   silently retuning when the page is opened.
4. Add other regions through dated packs. Canada's retired Weatheradio service
   is not a presumed available station; Coast Guard marine bulletins are separate.
5. Treat optional SAME alerts as a separate decoder/capability with raw event,
   area/event/time validation, duplicates, expiry and tested notification behavior.

**Validate:** all seven carrier mappings, unavailable station state, stable
audible continuous reception where coverage exists, local mute, task interruption,
restart and WAN loss. For SAME, replay known headers and malformed/duplicate/
expired alerts before any live claim. Browser notifications cannot promise a
background emergency alarm on a suspended phone.
**Ready:** ordinary weather listening can ship without SAME or online station data.

## 4. Aircraft Voice

**Current milestone:** U.S. 25 kHz AM listening, the five owner-selected DCA
examples, direct/step selection, presets, scan/seek/stop, spectrum/activity and
shared browser audio are deployed. The owner confirms aviation reception is
working at the 2026-12-06 closeout. The current fixed AM bandwidth is 8 kHz;
broader coverage/physical-browser/operational acceptance is still open. An FM
filter is purchased and expected this week, with model/installation/evaluation
pending. Work is paused until the owner resumes. 8.33 kHz mapping and adjustable
filters remain open and are not claimed by this profile. See
[Aircraft evidence](../testing/2026-12-06-aircraft.md).

**Prerequisites:** common engine with AM; sourced regional aircraft channel pack.
Research: [aircraft tuning](../research/aircraft-and-broadcast.md).

1. Add airband AM filters/demodulation and regional frequency limits, beginning
   with the researched civil VHF voice band. Exclude navigation/data services
   from an unqualified voice-channel list.
2. Store airport/service labels, publication date and carrier separately from
   displayed channel designator. Implement exact 25 kHz and regional 8.33 kHz
   channel-to-carrier tables; avoid accumulating floating-point step error.
3. Build presets, direct/step tune, squelch, favorite/list scanning, seek/stop,
   signal/spectrum/activity and the shared audio player.
4. Display confirmed mode/frequency and current scan/hold state; treat changing
   from AIS or marine audio as an explicit receiver handover.

**Validate:** AM replay intelligibility, 8.33 designator/carrier edge cases,
invalid channels, list boundaries and scan cancellation. Use a dated nearby
published ATIS/voice frequency for bounded reception when available; save evidence
of actual audible output. Unknown local coverage is not a software pass/failure.
**Ready:** AM voice workflow and common browser/failure gates pass; never label
this page's activity as ADS-B decoding.

## 5. FM Radio

**Prerequisites:** common engine with WFM; separate nrsc5 adapter for optional HD.
Research: [FM/HD](../research/aircraft-and-broadcast.md).

1. Implement regional band/step/de-emphasis records, WFM filtering/demodulation
   and mono audio first. Add the ruler, large readout, direct entry and arrows.
2. Implement six visible preset slots, named station storage, markers, seek,
   bounded band scan/sweep and signal/activity views; synchronize ruler/audio.
3. Add stereo and RDS as separate capabilities, preserving mono when unsupported
   or weak. Keep station identification and program text tied to actual decoder
   events; define the picture's SONG/FIND behavior before enabling it.
4. For HD Radio, stop the analog owner, launch pinned nrsc5, show sync/quality,
   programs/subchannels, metadata and buffering, and deliver decoded audio.
   Keep analog return explicit; no unexplained retune on digital lock loss.

**Validate:** known replay frequency/level, grid/de-emphasis selection, preset
restart, seek boundaries, quiet/overload handling and actual analog client audio.
Test RDS/stereo against suitable fixtures/signals; test HD acquisition/program
switch/loss of lock separately with known recordings and then a local service.
**Ready:** analog FM independent of RDS/stereo/HD; no digital-ready claim without
successful decoded audio. HD availability depends on actual local broadcasting.

## 6. AM Radio

**Prerequisites:** common AM engine plus verified V3 HF/direct-sampling path;
not dependent on FM implementation. Research: [AM](../research/aircraft-and-broadcast.md).

1. Create the missing-picture page from shared broadcast controls, using kHz
   readouts, AM-specific presets and selected 9/10 kHz regional spacing/range.
2. Verify the loaded driver's Q-branch selection and return to tuner mode on
   VHF/UHF. Account for aliases and medium-wave sensitivity/antenna limitations;
   do not treat tuning acknowledgment as proof of usable AM coverage.
3. Add AM filtering, tuning/ruler/arrows, seek/scan/stop, squelch if useful,
   signal/history and local audio. Keep AM/FM saved state separate.
4. Optional HD AM uses its own nrsc5 profile and acceptance, not the FM IQ rate
   copied into the AM path.

**Validate:** sample-mode transitions, frequency units/grid boundaries, replay
AM audio, preset isolation, strong-signal overload and actual medium-wave audio
with the installed antenna. Record antenna/filter changes and remaining limits.
**Ready:** usable AM reception is a distinct gate; a styled page or successful FM
radio does not complete it. HD AM remains optional.

## 7. HAM HF

**Prerequisites:** common engine, V3 HF path, SSB/filter support and suitable antenna.
Research: [V3 sampling](../research/drivers-and-software.md).

1. Define HF receive-band presets and precise integer-Hz tuning with coarse/fine
   steps; include band/mode suggestions while permitting supported receive choices.
2. Implement USB/LSB demodulation, selectable filters/bandwidth, gain, fine tune,
   spectrum/waterfall and audio. Evaluate AM and CW listening as distinct modes;
   CW listening does not imply automatic Morse decoding.
3. Expose actual sampling path and verify behavior across the selected driver's
   threshold. Document alias images and overload rather than disguising them as
   multiple real stations.
4. Add favorites, filter/mode persistence and task switching. The picture's
   2 m/70 cm NFM choices may be added separately; they do not complete HF.

**Validate:** synthetic/off-air replay USB versus LSB, filter widths and fine
tuning; AM/HF↔VHF path restoration; intelligible live SSB where propagation and
antenna permit. Record receiver settings, frequency error and reception limits.
**Ready:** actual HF sideband workflow passes; no V4 purchase prerequisite or
claim that one antenna receives all bands equally well.

## 8. Sensor Sniffer

**Prerequisites:** IQ/spectrum/capture, rtl_433 adapter, optional offline worker.
The [four reference views](../website-guide.md) remain the UI guide. Deliver this
large module in separately visible increments.

1. **Discovery:** implement common-band presets and bounded custom survey with
   frequency/span/dwell, visible hopping/hold, noise/signal and unidentified bursts.
   State the limitation that brief transmissions may be missed while sweeping.
2. **Known devices:** integrate rtl_433 structured output. Build device list,
   packet count/last-heard, fields/units, raw JSON and history; distinguish unknown
   fields from zero. Never infer identity solely from a frequency or decoder guess.
3. **Evidence capture:** on hold, record bounded IQ/bursts with center frequency,
   sample rate, sample format, gain, PPM, time and notes. Assign stable capture and
   investigation IDs; allow annotations of observed device actions.
4. **Offline investigation:** replay the same sample through selected decoders;
   expose spectrum/waterfall, envelope/pulse timing and candidate bits/bytes where
   extractable. Compare parameters/results with decoder revisions and errors.
   Work from saved data without interrupting current RF acquisition.
5. **Profiles and detail:** save hypotheses/settings/annotations; build raw packet,
   waterfall and decoded instrument views. Preserve original units alongside
   converted values and the reason for identifying a device.
6. **Retention/export:** separate Clear current view from Delete saved evidence;
   allow selected safe downloads. Apply capture/job limits and cancellation.
   Untrusted capture files are processed by the constrained worker.

**Validate:** known protocol fixtures, malformed/unknown bursts, repeated replay
with identical inputs, decoder timeout/crash, disk-full capture, hopping misses,
unit conversions and disappearing devices. Use an owned nearby device for
bounded live observations; the SDR never transmits or actuates it. No automatic
control-system mapping follows from a decoded value.
**Ready:** report discovery, known-device decoding and investigation separately.
An unknown protocol is a valid result; completing known rtl_433 views alone does
not satisfy the full unknown-device troubleshooting requirement.

## 9. Aircraft Map / ADS-B

**Prerequisites:** R0, readsb adapter, target store and map widgets; designated
GPS contract for live relative values. Research: [ADS-B](../research/ais-and-adsb.md).

1. Integrate receive-only 1090 MHz decoding with local structured output, no
   automatic third-party feeds. Normalize aircraft identity, position, altitude
   type/units, velocity/track, message and position ages separately.
2. Build linked map/list/detail, filters and selection. Keep no-position targets
   in the list; expire stale markers/trails with a documented configurable policy.
3. Use locally served Leaflet assets with an initial relative range plot/graticule
   that works without map tiles. Add licensed onboard basemap packs afterward;
   do not bulk-cache a public tile service without permission.
4. Define boat-position input with source, fix validity, UTC observation/receipt
   time and age. Test moving boat, antimeridian and known range/true-bearing cases
   with labeled replay. No browser geolocation or silent fixed-home assumption.
5. Connect the designated real boat feed only in the agreed integration task.
   Show missing/stale GPS and suppress current relative values. Heading-up needs
   separate fresh heading. Refresh decoder receiver-position assistance if used.

**Validate:** known frames/JSON, non-position targets, age expiry, moving/frozen/
missing GPS, map/list consistency and WAN loss. Verify actual live aircraft
messages and positions separately from UI replay. Record antenna/coverage/load;
do not imply 1090 reception covers all aircraft or every surveillance service.
**Ready:** live decoding/map can ship with explicit GPS unavailable state;
boat-relative functionality remains a separate pending gate until its input passes.

## 10. Marine AIS

**Prerequisites:** R0, AIS-catcher adapter; no dependency on voice or ADS-B page.
Research: [AIS/OpenCPN](../research/ais-and-adsb.md).

1. Build a pinned minimal AIS-catcher runtime, explicitly disabling public
   sharing/feeds. Prove reception coverage of both AIS channels **161.975 and
   162.025 MHz** in one supported capture; do not launch competing USB processes.
2. Normalize messages/targets with MMSI, available name/type, position, COG/SOG,
   validity, source and field age. Keep static and dynamic field ages separate.
3. Build start/stop, decoder/channel/message health, target list/detail and
   prominent interrupted-backup state when another module owns the receiver.
   Optional map reuses the ADS-B map/GPS components without requiring that page.
4. First prove local reception with all exports disabled. Then implement a
   configurable export adapter with source identity, bounded queues and separate
   consumer status; no hard-coded Signal K/OpenCPN endpoint.
5. In a separately selected integration increment, agree NMEA transport, fragment
   handling, checksums, source priority, duplicate/own-vessel policy and loop
   prevention. Test an isolated consumer before touching the paused navigation
   bench. Never create automatic failover merely because SDR messages are present.

**Validate:** known AIS fixtures, fragmented/invalid messages, both-channel
coverage, stale targets, duplicate data, export loss and receiver handover. Live
RF evidence needs actual decoded AIS, not just a running process. Export tests
must prove consumer display and absence of loops without feeding other consumers.
**Ready:** backup reception independent of optional map/exports. The dedicated
Digital Yacht transceiver remains separate, with exact model still unresolved.

## 11. Weather Satellites

**Prerequisites:** IQ capture; SatDump offline worker; gallery/artifact API.
Research: [current satellite candidates](../research/weather-satellites.md).

1. Define dated Meteor M2-3/M2-4 profiles with NORAD ID, observed frequency,
   modulation/rate and SatDump pipeline. Recheck current transmissions before
   reception; retired NOAA APT examples are historical fixtures only.
2. Implement manual bounded capture with duration/size estimate, progress/stop,
   signal and lock where available, and complete IQ metadata. Confirm sample
   format/rate against the decoder; do not guess from filename extensions.
3. Queue an offline decode, release the dongle, then show waiting/running/progress/
   failure/cancel. Preserve partial captures/results with their condition recorded.
4. Build gallery thumbnails and image detail fit/zoom/pan, satellite/product/time,
   decoder provenance and download. Support repeat decoding with another profile
   while retaining the original recording and previous product provenance.
5. Add optional pass prediction/scheduling only after manual capture/decode passes:
   use boat position/time, dated orbital elements, stale-orbit warnings, explicit
   enablement, receiver reservations/conflict policy and disk preflight.

**Validate:** known LRPT recording to expected product, decoder error/cancel,
missing metadata, bounded disk use and reproducible reprocessing. For live proof,
record an actual suitable pass and produce an identifiable image; catalog status
alone is not reception evidence. Test missed/conflicting passes without retuning
another task silently. Offline decoding must coexist with a selected audio task
within the measured Pi resource budget.
**Ready:** manual capture→decode→gallery is the first end-to-end gate; scheduling
is a separate extension. Internet-fetched imagery is never labeled received RF.

## 12. NAVTEX

**Current milestone, 2026-12-12:** `/navtex` has an inbox placeholder and disabled
reception controls deployed in `marine-pages-20261212`. Radio setup/decoding is deferred.
Research: [NAVTEX and HF fax](../research/navtex-and-weather-fax.md).

**Prerequisites:** verified V3 MF/HF sampling and antenna/filter path, R0 ownership,
selected SITOR-B/FEC decoder and dated regional station pack. 490 kHz is below the
manufacturer's nominal direct-sampling range; 518 kHz is near its lower edge.

1. Select and pin a decoder only after license/ARM64/input-format review. Prove
   known text recordings offline before changing receiver configuration.
2. Add station/frequency selection and bounded start/stop with decoder health;
   preserve current-task handover, timer expiry and idle recovery.
3. Parse message envelopes into raw text plus station, subject and serial. Keep
   incomplete/garbled messages visible; do not identify a station by letter alone.
4. Add inbox/detail, search and explicit station/subject filters, reception age,
   duplicate grouping, serial reuse/00 handling and documented critical categories.
5. Save selected bulletins with bounded retention and downloads. Keep broadcast
   issue time separate from capture time; never invent validity or completeness.

**Validate:** complete/truncated/garbled fixtures, duplicate and reused serials,
station-letter collisions, filtering, text escaping, age, restart and retention;
then owner-authorized bounded RF evidence. Include unavailable decoder, Stop,
contention and MF/HF→VHF restoration. Browser suspension is not continuous monitoring.
**Ready:** decoded, aged, saved messages and failure handling on a verified signal;
no GMDSS certification claim. Website placeholder completion does not meet this gate.

## 13. Weather Fax (HF)

**Current milestone, 2026-12-12:** `/weather-fax` has a chart-gallery placeholder
and disabled capture controls deployed in `marine-pages-20261212`; radio/decoder work waits.
Research: [NAVTEX and HF fax](../research/navtex-and-weather-fax.md).

**Prerequisites:** verified HF/USB or decoder-specific IQ input, suitable antenna,
R0 bounded capture, selected decoder and local artifact/job storage.

1. Verify station availability and dated UTC schedules. Store published frequency
   and actual dial/decoder offset separately; validate units and apply offset once.
2. Establish line rate/IOC, phasing, black/white mapping and sample-rate accuracy
   on a known recording; pin the adapter and measure ARM64 resource cost.
3. Add bounded manual capture with progress/stop, signal/decoder state, interruption
   labels and partial products; preserve originals and receiver/decoder provenance.
4. Build gallery, fit/zoom/pan, slant/alignment correction, downloads and replay.
   Preserve chart issue/valid time separately from reception and decode time.
5. Add scheduling only later with explicit enablement, current station data,
   storage preflight, conflicts and no implicit resumption after recovery.

**Validate:** known chart replay, line rate/offset/polarity/alignment, truncated
capture, decoder failure, cancellation, quotas, original preservation and offline
viewing. Then produce an identifiable chart from a bounded authorized HF capture;
measure coexistence and sampling-mode restoration. Internet imagery is a different source.
**Ready:** capture→decode→view/save and honest partial/failure handling pass;
scheduling and external consumers remain separate gates.

## Per-increment closeout

Record implemented capabilities, remaining controls, exact versions and fixtures,
browser/device results, live observations, load/limits and rollback. Update the
module manifest, root documentation when behavior changes, roadmap and handoff;
commit/synchronize the owning repository. Keep all unaffected ready modules
available. The owner can choose the next card without completing the rows between.
