# Validation, deployment and operations workbook

**2026-12-06 — future checks, none completed by writing this plan.** Apply to
the [foundation milestones](../implementation-plan.md) and every
[selected module](module-workbook.md). Current actual evidence is limited to
documentation checks and the [read-only host observation](../operations/2026-12-06-planning-observation.md).

## 1. Build and deployment steps

1. Establish reproducible Linux ARM64 image builds, pinned base digests, Python
   lockfiles, native source revisions/checksums, license inventory and build IDs.
   Test on ARM64; an amd64 image or QEMU build alone proves no Pi performance.
2. Validate `docker compose config --quiet`, NGINX configuration and app schemas
   using safe test settings. Keep actual credentials out of rendered config/logs.
   Use read-only roots where practical, writable tmpfs, dropped capabilities,
   `no-new-privileges`, bounded logs and non-root app/radio/jobs processes.
3. Configure parent-owned private bind/port, server certificate files and service
   startup. Only gateway publishes 9443. No host networking, Docker socket or
   privileged application container. Inspect actual Docker firewall exposure.
4. Start gateway/API with radio/jobs absent. Persist settings to dedicated local
   NVMe storage, never navigation profile directories or the Finder chart share.
   Readiness must tolerate absent USB/decoders. Show dependencies as unavailable.
5. Complete the certificate/browser/audio tests below before enabling hardware.
   Then enable only the selected receiver adapter and capabilities.
6. Record live image IDs, source revision, configuration schema, certificate
   fingerprint/dates, storage locations and rollback commands in an operations
   record. Private host values and keys stay ignored. No auto-updater container.

Compose restart policy should recover process crashes, while application-level
radio state returns to idle. A parent systemd wrapper handles boot configuration
and device resolution. Do not make web startup contingent on the dongle. Compose
health/dependency order does not substitute for runtime reconnection logic.

## 2. Software and device test matrix

| Layer | Focused evidence required |
| --- | --- |
| Contracts/unit | Frequency/channel conversions, mode validation, state machine, ownership epochs, scan transitions, age/units and range/bearing |
| API/integration | Login/roles/CSRF/Origin checks; invalid/stale/repeated commands; missing optional adapter; artifact path validation; persistence migrations |
| Replay | Known audio/IQ/decoder fixtures, correct provenance, malformed input, timeouts/cancellation; no USB or exports in demo mode |
| Browser automation | Python Playwright Chromium, Firefox and WebKit; thirteen routes, narrow/wide layouts, keyboard/touch alternatives, back/forward, errors and reconnect |
| Real browsers | Mac Safari/Chrome/Firefox; Windows Chrome/Firefox; iPhone/iPad Safari and requested installed browsers; later TV/Firestick remote navigation |
| Actual sound | Human-confirmed speakers/headphones output, local mute/volume, retune/stop buffering, browser suspension and reconnect |
| RF | Bounded reception of an appropriate signal, settings/time/antenna evidence, decoder output and measured loss/load |
| Operations | Missing USB, reconnect, process kill, disk pressure, WAN loss, settings restore and version rollback |

Playwright WebKit is not branded Safari, and simulated mobile dimensions are
not physical iPhone acceptance. Record actual OS/browser versions and tested
viewports at implementation time. Test current supported releases then, with
the preceding major where available; do not freeze future device versions now.
Use representative phone portrait/landscape, tablet and desktop sizes. Shared
controls must remain visible without page-wide horizontal scrolling.

All thirteen routes must load before any radio capability is ready. Repeat a small
regression set after each module: Home, an existing accepted module, the new
module, an unfinished module, ownership/Stop and offline operation. Broaden only
when changes or failures justify it; do not rerun every RF test for a text edit.

### NAVTEX and Weather Fax extension

For the temporary pages, check all thirteen destinations, direct and fragment
navigation, preferred start page, mobile/tablet/desktop layout, local assets and
keyboard access. Verify that NAVTEX/fax controls are disabled and crafted API
commands are rejected even when a voice receiver is configured. Navigation must
send no receiver command and preserve the shared audio element. No RF test is
needed for this placeholder increment.

Later use module cards 12–13 for text-envelope/error/duplicate tests and fax
image/offset/phasing/replay tests. Require actual MF/HF, antenna and decoder
acceptance separately; no received bulletins or charts exist at this checkpoint.

## 3. Initial self-signed certificate and audio acceptance

The owner explicitly chooses browser bypass now and their **existing internal
CA later**. Generate a directly self-signed server leaf, with correct selected
DNS/IP SANs, appropriate TLS extensions and an explicit expiry of at least
**2029-01-02 00:00:00 UTC**. Store the key privately and mount read-only. Do not
create a new CA or require client trust-store installation for this milestone.

1. Inspect certificate subject/issuer self-signature, key match, SANs, serverAuth,
   validity and fingerprint. Check the exact NotAfter, not merely a rounded day
   count. Keep the proposed validity within 825 days when issued in December 2026.
2. Automated HTTPS checks trust that exact public leaf explicitly and still
   validate the requested name/date. Keep Git/SSH verification intact. A test
   framework's generic ignore-certificate option is not evidence of a working
   physical-browser warning-bypass flow.
3. On each actual target browser, visit the exact 9443 origin, follow its normal
   warning exception, log in and reload. Check session persistence, API fetches,
   WSS and stream requests. Do not send HSTS during this initial exception phase.
4. Play generated test audio in an HTML audio element using a same-origin MP3
   stream. Verify gesture requirement, cookies, MIME type, proxy streaming,
   start/stop/reconnect and real audible output. Test local volume, including
   device-controlled volume where mobile browser controls differ.
5. Probe `isSecureContext` and AudioWorklet loading in that session. Enable PCM
   low-latency mode only after its sample-rate conversion, buffering and WSS path
   pass. Keep the HTML audio path available; do not assume certificate bypass
   grants every secure-context capability.
6. Test two listeners, switching pages, rejoining the current station and changing
   task epochs. One listener muting/closing its page must not affect others.
   Measure background/lock-screen behavior; disclose suspension instead of
   claiming continuous unattended mobile playback.
7. Later, replace the leaf/chain with the owner's CA-issued certificate, check
   SAN/chain, validate NGINX and reload. Repeat login/WSS/audio checks and retain
   rollback files. This migration does not change app URLs or receiver code.

Proposed usability targets on a healthy LAN: command acknowledgment within
1 second, stopped/released receiver within 2 seconds, first audio within 5 seconds;
steady audio delay under 3 seconds for the HTML stream and under 1.5 seconds for
PCM. Measure actual results and tune buffers; these are goals, not present
guarantees. Flushing old audio after retune is required even if latency targets
need adjustment. Use an audio fixture with observable timing, not only packet
arrival measurements. Certificate, browser and hardware tests remain separate.

## 4. Failure and concurrency checks

| Injected condition | Required result |
| --- | --- |
| Decoder binary missing or exits unexpectedly | Affected capability unavailable/error; API, navigation and other ready modules remain usable |
| Two operators start different tasks | Exactly one owner; loser gets current state/conflict; no second USB claim |
| Stale tab repeats a command | Reject stale revision or return idempotent outcome; no surprise retune |
| Stop during scan/capture/decode | Cancel the correct task, reap processes, mark partial artifacts; acknowledge actual outcome |
| Browser/Wi-Fi loss | Acquisition independent of browser; bounded queues; reconnect snapshot; no silent command retry |
| Radio/API/container restart | No stale “receiving” status; old audio discarded; radio idle until deliberately started |
| USB removal/re-enumeration | Web stays up; mark disconnected; resolve the same device, recreate radio only; no implicit resume |
| WAN removed, LAN retained | Local login/UI/assets/audio work; map fallback available; online updates marked unavailable |
| GPS stale/invalid/time jumps | Suppress current relative values; keep aged observations labeled; no invented boat position |
| Capture disk limit/full | Reject or stop capture cleanly; preserve valid partial evidence; never fill navigation storage |
| Slow client or overloaded job | Bounded memory/backpressure, visible loss; do not block acquisition or health endpoints |
| AIS consumer unavailable | Reception remains separate; bounded export queue, explicit loss, no loop/replay flood |

Use fixtures/temporary quotas/process failures first. Never deliberately fill the
shared root filesystem, kill navigation or unplug unrelated devices as a test.
The owner authorizes use of the unused dongle; record its driver/permission
changes and rollback, without treating that permission as a host reboot request.

## 5. Storage, database and job model

Keep SQLite on the Pi's local NVMe with one API writer, migrations and short
transactions. Use WAL only with a verified fixed SQLite build: upstream documents
the WAL-reset fix in **3.51.3+**, with certain older backports. Verify the library
Python actually loads or a documented distro fix; Python's version does not
establish SQLite's patch level. Use `synchronous=FULL` for durable configuration,
bounded checkpoints and busy handling. See [research sources](../research/web-and-container-architecture.md).

Store presets, users, selected configuration, module status and job/artifact
metadata in SQLite; never insert continuous IQ or every spectrum frame. A durable
job table with leases is sufficient initially. Jobs receive fixed operation IDs
and validated settings through the API; the worker does not write the database.
On worker loss mark the attempt interrupted; bounded retry is explicit and
idempotent. Render partial/failure states, not endless “processing.”

Use separate captures/products/temporary/log directories with ownership-specific
mounts. Finalize artifacts atomically from temporary files, record format/rate/
time/settings/checksum, and serve by authorized artifact ID. Prevent traversal,
unbounded uploads and arbitrary decoder arguments. Jobs get read-only originals,
bounded writable output and no USB. Preserve originals until chosen retention
permits deletion; user-pinned evidence is never silently removed.

Start with **provisional** quotas of 20 GiB captures, 10 GiB products and 1 GiB
logs, plus a 20 GiB minimum-free-space guard shared with the parent. Confirm
against navigation/chart growth before enabling capture. Forecast size before
starting: unsigned 8-bit IQ at 1 MS/s is about 2 MB/s, or 1.8 GB for 15 minutes;
float32 I/Q is four times larger. Include temporary decode output in preflight.
Protect the database/config volume from capture quota exhaustion. Show storage
usage, retention policy, failed deletion and low-space state in the UI.

Back up SQLite with its backup API or a quiesced consistent snapshot, together
with version/config manifests and selected artifacts. Do not copy only the main
database while a live WAL is unaccounted for. Test restore into an isolated
instance with RF/exports off; verify presets, account access, artifact references
and integrity. Keep protected backups and secrets outside Git.

## 6. Pi resource and coexistence budget

Initial ceilings to benchmark, **not measured requirements/reservations**:

| Service | CPU ceiling | Memory ceiling |
| --- | --- | --- |
| Gateway | 0.25 CPU | 128 MiB |
| API | 0.5 CPU | 512 MiB |
| Radio | 1.5 CPU | 2 GiB |
| Optional offline worker | 1 CPU, one job | 3 GiB |

The Pi also runs navigation; core count and sustained thermal/I/O headroom must
be considered, not just its 16 GB RAM. Begin with short observed idle/audio/
decoder/capture measurements and log CPU, RSS, dropped samples, storage writes,
temperature/throttling where available, web response and navigation responsiveness.
If a module cannot meet quality within the budget, reduce nonessential spectrum
rate, pause offline work or revise its ceiling after measurement. Do not hide
dropped RF/audio or take resources from navigation without an explicit finding.

Start with two listeners, then a four-listener stress check if relevant. Test
one offline decode alongside one selected live receiver task; independent bands
are still mutually exclusive. No overnight soak or reboot is scheduled by this
plan. Later controlled boot/recovery checks need a documented window and physical
recovery access; hard power-loss testing is a separate decision.

## 7. Release, rollback and evidence

Before a release, back up state, record current image/config/schema versions and
prepare the rollback. Test migrations against a copy. Revert images plus the
matching consistent state snapshot if a migration is not backward compatible;
do not assume an older image can read a newer database. Feature-disable a failed
module while keeping the shell and accepted sections available. Device access
rollback restores its prior binding/rules only if SDR has stopped using it.

Actual evidence belongs in dated `docs/testing/` and `docs/operations/` records:
scope, versions, fixture provenance, steps/expected/observed result, measured
limits, open gates and cleanup. Keep raw captures/device identities private.
Check the affected Compose/NGINX/software tests, review the diff, update the
handoff, then commit/push each owning repo using the established attribution.
No declaration of “website complete” requires every optional module to be ready;
each accepted capability must meet its own end-to-end and failure checks.
