# Requirements and acceptance direction

Status: owner requirements and planned acceptance; no runtime is implemented.
Source: owner request, 2026-12-06, and the supplied design pictures.

## Confirmed

Use the RTL-SDR.com Blog V3 dongle directly attached to BOATPI5 by USB. Provide
an interactive browser website on HTTPS TCP 9443, visually and functionally
guided by `Website-Pictures/`. Allow tuning and scanning supported frequencies,
and play received audio through the device using the website. Explore exporting
AIS and other decoded data. All SDR operation is receive-only.

The parent already establishes local/offline use plus routed WAN access, PCs,
tablets, phones and TV/Firestick browsers. Use responsive layouts, accessible
focus/touch controls and clear connection/age state. TLS trust, login mechanism,
bind address, users/roles and endpoint firewall policy are still open for SDR;
navigation's existing credentials/access policy do not automatically apply.

## Interface behavior to implement

| Area | Intended behavior | Evidence needed later |
| --- | --- | --- |
| Status | Actual V3 identity, USB/backend state and active task | Disconnect/reconnect and busy/error handling |
| Tuning | Numeric frequency, channel/preset selection and band navigation | Server rejects unsupported mode/range and confirms actual tune |
| Scan/seek | Configured range/list, step/dwell, squelch and stop | Bounded scan, usable stop and clear receiver ownership |
| Audio | Explicit play/mute/volume and current received stream | Sound from client speakers; reconnect, latency and mobile playback |
| Spectrum | Display measured signal and timestamped sweeps | Distinguish live data from snapshots and show sweep interruption |
| Decoding | Supported AIS/sensor/aircraft/satellite views | Verified decoder output, source identity, units and freshness |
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
examples. The supplied file named `HF Ham Radio` actually shows 2 m / 70 cm;
HF needs its own V3 direct-sampling and antenna evaluation.

AM Radio and Aircraft Map appear as tabs without dedicated supplied screenshots.
Sensor panels show list/detail/raw-packet/waterfall concepts. Satellite/AIS
screens include idle states, not evidence of working decoders. Buttons such as
song identification, updates and antenna scoring are reference ideas whose
implementation/dependencies need evaluation. Do not equate quiet RF with a bad
antenna or copy an uncalibrated score as a reliable measurement.

## Open choices

USB identity/driver binding, antenna/filter/LNA and DC-power suitability; usable
sample rates and modes; regional channel plans; software/framework/licenses;
audio codec/transport; device access and container design; resource budgets;
multi-user arbitration; storage retention; TLS/login policy; source priorities
and downstream endpoints. No actual AIS/navigation export is enabled.
