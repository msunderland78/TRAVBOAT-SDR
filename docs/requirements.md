# Requirements and acceptance direction

Status: owner requirements and acceptance direction. The original eleven-page website
foundation and VHF/Weather/Aircraft listening are deployed. The scope now includes
thirteen deployed destinations; NAVTEX and Weather Fax are disabled placeholders
in `marine-pages-20261212`, with radio configuration deferred. The owner confirms
weather speech and working aviation reception; broader acceptance remains open.
See the [current handoff](handoff.md) and module validation records for implemented
behavior; the remaining page goals below are still requirements.
Source: owner initialization and page-by-page clarification, 2026-12-06, and the
supplied design pictures. The detailed [website guide](website-guide.md) is the
primary page/interaction reference; it distinguishes observed details from
proposed behavior and covers the original 12 images across eleven destinations,
plus the two owner-requested pages added on 2026-12-12 without new pictures.

## Confirmed

Use the RTL-SDR.com Blog V3 dongle directly attached to BOATPI5 by USB. Provide
an interactive browser website on HTTPS TCP 9443, visually and functionally
guided by `Website-Pictures/`. Allow tuning and scanning supported frequencies,
and play received audio through the device using the website. Explore exporting
AIS and other decoded data. All SDR operation is receive-only.

Preserve these thirteen destinations: dongle status; Marine VHF; Marine Weather;
Aircraft Voice; FM Radio; AM Radio; HAM HF; Sensor Sniffer; ADS-B Aircraft Map;
Marine AIS; Weather Satellites; NAVTEX; Weather Fax (HF). Marine VHF and weather are the first operational
priorities. The sensor page must help discover and troubleshoot unknown devices,
including capture/replay and decoder investigation. ADS-B maps received aircraft
relative to received boat GPS, with stale/missing-fix behavior. AIS provides
receive-only backup to the planned dedicated transceiver and possible delivery
to other displays/websites. Weather Satellites receives, records and decodes RF
data into viewable images. These are requested outcomes, not working features.

NAVTEX adds a maritime text inbox with station/subject/serial, raw text, reception
age, duplicates and incomplete-message handling, plus bounded saved bulletins.
Weather Fax adds HF capture/decode, image progress/partial results, a chart gallery,
view/correction/download and replay with source/settings/time provenance. Both
need explicit start/stop and shared-receiver arbitration. Research references
and V3 low-frequency limitations are in [NAVTEX/fax research](research/navtex-and-weather-fax.md).
This increment supplies temporary pages only; MF/HF sampling, antennas, local
station packs, decoders, scheduling and any exports remain later work.

The subsequent research request explicitly makes CH 16 (156.800 MHz, NFM)
reception an early future goal and adds investigation of optional nrsc5 HD Radio
and current Meteor LRPT imagery. The [research collection](research/README.md)
documents the evidence, tuning/driver distinctions and software candidates.
The owner subsequently requested the [implementation plan](implementation-plan.md).
The later runtime decisions and actual evidence are recorded in the current
ADRs and operations notes; unimplemented research candidates remain proposals.

Build the whole thirteen-page structure before individual radio modules. Support
independent selection of sections (for example VHF, AIS, Aircraft Voice, ADS-B),
keeping working sections available with honest under-construction states elsewhere.
Prefer Docker Compose and modern Python/HTML/CSS/JavaScript; recommend container
boundaries and NGINX rather than assuming one container per page. Validate real
Mac/PC/tablet/iPhone use across Chrome, Safari and Firefox.

Start with a **self-signed server certificate and browser warning bypass**, valid
through at least the end of December 2028. Proposed expiry is 2029-01-02 00:00 UTC.
The owner already has an internal CA for a later switch; creating a new CA or
requiring client trust installation is not the initial requirement. The owner
also confirms the dongle is unused and authorizes its SDR setup/testing.

The parent already establishes local/offline use plus routed WAN access, PCs,
tablets, phones and TV/Firestick browsers. Use responsive layouts, accessible
focus/touch controls and clear connection/age state. Exact SANs, login accounts,
bind address, role assignments and endpoint firewall policy remain deployment inputs;
navigation's existing credentials/access policy do not automatically apply.

## Interface behavior to implement

| Area | Intended behavior | Evidence needed later |
| --- | --- | --- |
| Status | Actual V3 identity, USB/backend state and active task | Disconnect/reconnect and busy/error handling |
| Tuning | Numeric frequency, channel/preset selection and band navigation | Server rejects unsupported mode/range and confirms actual tune |
| Scan/seek | Configured range/list, step/dwell, squelch and stop | Bounded scan, usable stop and clear receiver ownership |
| Audio | Explicit play/mute/volume and current received stream | Sound from client speakers; reconnect, latency and mobile playback |
| Spectrum | Display measured signal and timestamped sweeps | Distinguish live data from snapshots and show sweep interruption |
| Decoding | AIS backup, sensors, ADS-B, satellite images, NAVTEX text and HF fax charts | Verified output, capture provenance, source identity, units and freshness |
| Boat position | Aircraft plotted relative to fresh boat GPS; optional reuse for AIS/pass planning | Known moving-position geometry and missing/stale-fix handling |
| Export | Optional agreed downstream AIS/other telemetry | Consumer contract, duplicate policy and loss/recovery tests |
| Persistence | Presets/settings and bounded chosen recordings | Restart, retention and restore tests |

A single receiver is shared. Changing its frequency or running a broad sweep can
interrupt the active listening/decoding task. Design an explicit control-owner
policy and user-visible switching before supporting multiple clients. Any
multiple-channel decoding within one sampled passband requires separate proof;
no concurrent all-band promise is made.

## Reference interpretation

Preserve the dark navy panels, cyan accents, colored active tabs, prominent
frequency readout, signal bars, channel list, spectrum and activity panels.
Adapt to small screens instead of copying fixed screenshot dimensions.
The V4 identifier, IP addresses, versions and sensor values in pictures are
examples. The supplied file named `HF Ham Radio` actually shows 2 m / 70 cm.
The owner's HF requirement takes precedence over those pictured band choices;
HF needs its own V3 sampling, sideband/audio and antenna evaluation.

AM Radio and Aircraft Map appear as tabs without dedicated supplied screenshots;
both remain required destinations with proposed designs in the website guide.
Sensor panels show list/detail/raw-packet/waterfall concepts. Satellite/AIS
screens include idle states, not evidence of working decoders. Buttons such as
song identification, updates and antenna scoring are reference ideas whose
implementation/dependencies need evaluation. Do not equate quiet RF with a bad
antenna or copy an uncalibrated score as a reliable measurement.

## Open choices

The read-only inventory found an RTL2838 descriptor, DVB binding and current
permission limitation; full V3/tuner identity, antenna/filter/LNA and DC-power
suitability remain unverified. Other open implementation inputs: usable sample
rates and modes; regional channel plans; exact versions/licenses; measured audio
transport/browser behavior; device hotplug and resource budgets; storage retention;
private TLS/login deployment values; source priorities
and downstream endpoints; boat GPS source/transport, map/offline data and target
freshness; unknown-signal analysis tools; current satellite signals/decoders and
scheduling. No actual AIS/navigation export or boat-position input is enabled.
