# Integration boundaries

Status: scope and constraints; transports and runtime are undecided.

| Owner | Responsibility |
| --- | --- |
| TRAVBOAT-SDR | USB receiver control/arbitration, DSP and decoders, browser UI/audio, application settings, tests and runtime storage |
| TRAVBOAT-OVERALL | Shared host/network/NGINX integration, portal route, shared marine service deployment and cross-project acceptance |
| NMEA2000-ESP32 / shared Signal K | Agreed marine ingestion/mapping and source coordination |
| Navigation and radar | Explicitly configured consumption of agreed AIS/boat data |

Required application entry: `https://<BOATPI5-host>:9443/`. Proposed parent
route: `/radio/`. Neither is installed by initialization. Agree TLS termination,
verified backend transport if applicable, login, stream proxy behavior and
private/routed bindings with the parent before deployment. Existing dedicated
Tailscale/DMVPN hardware remains external to BOATPI5.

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
