# Integration boundaries

Status: website foundation deployed; receiver/decoder services remain proposed in
the [implementation plan](implementation-plan.md). No marine feeds are enabled.

| Owner | Responsibility |
| --- | --- |
| TRAVBOAT-SDR | USB receiver control/arbitration, DSP and decoders, browser UI/audio, application settings, tests and runtime storage |
| TRAVBOAT-OVERALL | Shared host/network/NGINX integration, portal route, shared marine service deployment and cross-project acceptance |
| NMEA2000-ESP32 / shared Signal K | Agreed marine ingestion/mapping and source coordination |
| Navigation and radar | Explicitly configured consumption of agreed AIS/boat data |

## Boat position and page-specific data

The owner requires the ADS-B aircraft map to relate received aircraft positions
to the boat's GPS position. A designated boat-position feed is a planned input;
its device, producer, transport and endpoint are not selected. Coordinate the
source through the parent and relevant marine-data project. Do not use browser
geolocation or assume a fixed BOATPI5 position. Carry fix validity, source and
observation/receipt time; use fresh fixes for range/bearing and show missing/stale
states. Heading-up/relative-to-bow display additionally needs valid heading;
position alone does not provide it. Synthetic/replay input can prove UI geometry
before real feeds are enabled. Optional AIS maps and satellite pass planning can
reuse this agreed input without inventing independent GPS sources.

SDR AIS is the owner's requested **receive-only backup** to the dedicated AIS
transceiver. Optional delivery to displays/websites on BOATPI5 requires an agreed
transport, source-priority/duplicate policy and explicit enablement. Automatic
failover is undecided, and receiver use by another task must be visible. Keep
local decoding and downstream connection health separate.

Sensor discovery/capture results are diagnostic evidence until a device's fields,
units and mapping are verified. The pictured wind dashboard does not choose a
production consumer or authorize electrical/control actions. Satellite raw data
and derived images stay in bounded application-owned storage; internet imagery
and actual RF-derived products must retain different provenance.

See the [website guide](website-guide.md) for detailed pages and failure states.

## NAVTEX and HF Weather Fax

Pages 12–13 are deployed child-owned placeholders with disabled controls; RF configuration
is deferred. Future text bulletins, raw recordings and decoded charts stay in
bounded child storage behind existing authentication. Both share the same exclusive
receiver and any future offline worker; they add no host service or published port.
No NAVTEX warning enters shared alarms and no fax chart enters navigation by default.
Any later consumer/export requires a separate source/time/freshness and duplicate
contract through the parent. Local reception/viewing must work without WAN; online
bulletins/charts have distinct provenance. See [format research](research/navtex-and-weather-fax.md).

## Service and export boundaries

Required application entry: `https://<BOATPI5-host>:9443/`. Proposed parent
route: `/radio/` remains undeployed. The dedicated SDR NGINX gateway on 9443 now
runs with parent-owned private bind, certificate files and startup override;
the child owns its application images/Compose and route template. API/radio are
unpublished on a same-host private Docker network; the proposal terminates TLS
at the gateway. Do not alter navigation's NGINX/backend-TLS configuration.

The owner chooses an initial self-signed server certificate with browser bypass,
valid through December 2028 (installed 2029-01-02 00:00 UTC expiry), then a later
certificate from their existing internal CA. No new CA/client trust installation
is planned. Preserve verification for Git/SSH and use explicit certificate trust
for automated HTTPS checks. Resolve SANs, login, stream proxy behavior and
private/routed bindings in the [foundation runbook](operations/foundation.md). Existing dedicated
Tailscale/DMVPN hardware remains external to BOATPI5.

The parent also owns narrow host udev/driver/device-resolution changes. The owner
authorizes SDR setup/testing on the unused dongle; the observed default DVB claim
does not require another permission question. The child owns the receiver process
and exclusive adapter contract. No host changes occurred in planning. Recovery
must keep the website available and avoid restarting navigation.

Keep receiver acquisition independent of a browser connection. Separate audio
and spectrum from structured decoded telemetry and large IQ recordings. Define
backpressure, reconnection, timestamp/age and retention for each. Persist only
chosen bounded state; do not automatically publish raw captures.

Potential AIS exports need source identity, observation/receipt times, validity,
freshness, duplicate and own-vessel handling, plus an agreed consumer transport.
Do not invent Signal K, TCP/UDP or NMEA endpoint addresses/ports. SDR exports
remain disabled until a specific integration task configures and tests them.

The parent retains a separate Digital Yacht **AIS-6000** owner label, with likely
**AIT6000** match pending confirmation. Do not assume it is this USB dongle,
connected, configured or receive-only. Keep transponder installation/control
outside the RTL-SDR listening/scanning workflow. Preserve all currently disabled
navigation feeds and the paused OpenCPN bench.
