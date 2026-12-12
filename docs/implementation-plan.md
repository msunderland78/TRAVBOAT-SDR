# BOATPI5 implementation plan

**2026-12-06 — implementation underway.** The owner authorized starting this
plan. The original eleven-page F0/F1 website foundation is deployed; see the
[validation record](testing/2026-12-06-foundation.md) for executed checks and
remaining physical-browser gates. The stages below retain their planned scope;
they are not all implemented. The owner approved Home and selected Marine VHF.
Exact-device access, live status, bounded NFM acquisition, arbitration, browser
audio and channel scan/seek now run. Voice/coverage and remaining operational
acceptance are open; surveys/other modules remain unfinished. See
[VHF evidence](testing/2026-12-06-vhf.md). The owner subsequently selected Weather;
its seven-channel listening/comparison is now deployed as 0.4.0. See
[Weather evidence](testing/2026-12-06-weather.md). Aircraft Voice is now selected
and implemented as the 0.5.0 AM adapter with five dated DCA examples; see
[Aircraft evidence](testing/2026-12-06-aircraft.md).
The owner confirms the dongle is unused and authorizes setup/testing, including releasing
its default driver at the receiver milestone.

**Scope extension, 2026-12-12:** NAVTEX and Weather Fax (HF) bring the shell to
thirteen destinations. Their temporary pages are deployed in `marine-pages-20261212`;
actual radio/decoder configuration is deferred. See [format research](research/navtex-and-weather-fax.md)
and module cards 12–13. They use the existing API/UI and single receiver boundary;
no new container, host integration or marine feed is selected.

Build the complete website structure first. Then implement whichever radio
section the owner selects, keeping working sections available throughout.
Marine VHF → Marine AIS → Aircraft Voice → ADS-B is a supported example, not a
mandatory sequence. Marine Weather remains a priority that can be selected at
any time after the shared listening foundation.

Read this alongside the [picture guide](website-guide.md),
[module workbook](planning/module-workbook.md),
[validation/operations plan](planning/validation-and-operations.md), and
[architecture evidence](research/web-and-container-architecture.md).
[ADR 0002](decisions/0002-container-website-architecture.md) records the selected and proposed
architecture and its tradeoffs. Root README/AGENTS retain all thirteen page goals.

## 1. Recommended architecture

Use **three main Compose services**, with a **fourth optional file-processing
worker**. Start the website milestone with only the first two. The API must
start successfully without USB hardware, a radio service or any decoder.

| Service | Responsibility | Hardware / persistence |
| --- | --- | --- |
| `gateway` | NGINX: HTTPS 9443 entry, static assets, same-origin API/WebSocket proxy | Read-only server certificate/key; no USB, database or captures |
| `api` | Python FastAPI/Uvicorn, HTML templates, login, commands, shared state, audio fan-out, presets, job queue and artifact access | Sole application database writer; local NVMe state and authorized artifact reads; no USB |
| `radio` | Python receiver supervisor; one active native DSP/decoder process group; acquisition, FFT/audio, scan/capture and decoder adapters | Only service allowed the selected USB device; capture writes; no website login keys |
| `jobs` (optional) | One queued offline decode/analysis task at a time, including satellite, sensor and future NAVTEX/fax replay | No USB; read captures, write derived products; report through API |

```mermaid
flowchart LR
    B[Browser: HTML, CSS, JavaScript] -->|HTTPS and WSS :9443| N[NGINX gateway]
    N --> A[Python API and HTML]
    A --> D[(SQLite and metadata)]
    A <-->|Commands, state, audio, spectrum| R[Receiver supervisor]
    R -->|One active adapter| U[RTL-SDR Blog V3]
    R --> C[(Bounded captures)]
    A <-->|Job leases and results| J[Optional offline worker]
    C --> J
    J --> P[(Images and analysis)]
    P --> A
```

All browser requests use the gateway origin. API/radio/job endpoints are private
to the Compose network, with service authentication and no published host ports.
Baseline internal transport is HTTP/WebSocket on a private same-host Docker
bridge; TLS ends at NGINX. Document that boundary in the parent deployment
record. It is not the navigation service's separate backend-TLS configuration.
Use ordinary outbound networking behind the upstream firewall, consistent with
the owner's existing policy; core onboard functions need no internet connection.

**Why this split:** one large container couples web availability to USB/DSP
failures and expands device access. A container for every page creates competing
USB owners and unnecessary deployment complexity. Native decoders run as
exclusive children of the radio supervisor; separating them into independently
started containers can be reconsidered if measured isolation needs justify it.
An offline worker can decode yesterday's satellite capture while the receiver
listens to VHF, subject to measured Pi capacity.

Compose profiles enable `hardware` and `jobs`; module capabilities determine
which page controls work. Profiles themselves do not arbitrate hardware.
Avoid a required `depends_on` relationship from API to optional radio/jobs.
Health checks distinguish service readiness from dongle availability; an idle,
healthy supervisor with no USB is not a reason for a restart loop.

## 2. Python, HTML and browser choices

Recommend Python **3.14** for the web service, FastAPI, Pydantic request/event
schemas, Uvicorn with one worker initially, Jinja2 templates, SQLAlchemy/Alembic
for persistence and `uv` for locked dependencies. Exact patches and ARM64 image
digests are selected and verified at the first implementation milestone; the
[research snapshot](research/web-and-container-architecture.md) is not a lockfile.

Use semantic HTML, modern CSS Grid/Flexbox and small JavaScript ES modules.
JavaScript is needed for live spectrum, maps, tuning gestures and browser audio;
Python owns application and receiver behavior. A large frontend framework or
production Node service is unnecessary for this interface. Keep fonts, icons,
scripts and styles onboard. Use accessible controls alongside canvas displays.

Build a shared dark navy layout, colored band navigation, large confirmed
frequency readout, visible Stop, player, connection banner and activity panels
from the twelve supplied images. Keep thirteen destinations on every device:
desktop navigation tiles become a usable touch/keyboard menu on narrow screens.
At phone widths, stack controls before plots; scroll tables within their panels.
Provide numeric entry/buttons for everything that also supports dragging.
Use approximately 44 CSS-pixel touch targets and visible focus; color alone
must not convey receiving/error/disabled state.

Keep the player outside the replaceable page-content area so enhanced navigation
can preserve listening. URLs and normal links must also work on reload/back/forward;
a full page reload may require Play again. Visiting a page never retunes hardware.
Disconnect a page's plot subscriptions when leaving it without stopping reception.

### Module contract: unfinished sections remain usable navigation

Register all thirteen modules at the outset with stable ID, route, title,
capabilities, permissions, settings schema, backend adapter and acceptance status.
Use separate fields for:

- Implementation: `planned`, `in_progress`, `ready`, `disabled`.
- Runtime: `idle`, `starting`, `receiving`, `scanning`, `recording`, `decoding`,
  `busy`, `disconnected`, `error` as applicable.
- Data origin: `live`, `replay`, `demo`, with observation time and age.

An unfinished page shows its purpose, planned controls and prerequisites, plus
working navigation/status. Disable unavailable actions with an explanation;
the API must reject them too. Never fill live readouts with example readings.
Demo/replay mode is explicit and cannot acquire the radio or export marine data.
Missing optional binaries affect that capability only; importing the API must
not depend on every decoder being installed. Individual features such as FM
RDS or satellite scheduling can remain unfinished inside an otherwise usable page.

## 3. Receiver, DSP and decoder strategy

Use Linux `libusb`/`librtlsdr` for the V3. Airspy/SDR# guidance explains another
application ecosystem; Airspy hardware drivers are not the V3 driver. Prefer
the reviewed RTL-SDR Blog library candidate for the first controlled comparison,
with explicit version/linkage and sampling-mode checks. Do not install multiple
conflicting `librtlsdr` copies into the same runtime image.

**Implemented NFM decision:** [ADR 0004](decisions/0004-vhf-acquisition-and-audio.md)
uses Python 3.14 with native NumPy/SciPy filters, one existing Blog library handle
and bounded 1.536 Msample/s acquisition. It supersedes the GNU Radio/Python 3.13
proposal below for this first adapter. Actual ARM64 sampling/audio and replay
checks pass; future modes retain separate DSP/decoder selection and measurement.

The original proposal for the broader voice engine was **headless GNU Radio flowgraphs
controlled by Python**, using native C++ blocks and an RTL source through
`gr-osmosdr`. A single IQ source branches to channel filters/demodulation,
decimated FFT and optional recording. This supports NFM, AM, WFM and SSB without
trying to have `rtl_fm` and `rtl_power` claim the USB device concurrently.
`rtl_fm` remains useful for a bounded comparison/first-audio diagnosis.

Debian 13 ARM64 offers GNU Radio and gr-osmosdr. Its GNU Radio Python bindings
require **Python 3.13**; keep the radio image on that matching system interpreter,
separate from the web image's Python 3.14. Headless flowgraphs need no desktop,
VNC or GPU. Inspect package size/dependencies and build only required components
if necessary. Prove actual ARM64 CPU/sample-loss performance before accepting
this choice; if it fails, replace the DSP adapter behind the same contract.

Recommended specialized candidates are AIS-catcher, readsb, rtl_433, nrsc5 and
SatDump, supported by the [radio research](research/README.md). Add and pin them
only as their module is selected. Most have efficient native code; rewriting
their signal processing in Python would add substantial work without helping
the website. Record each image's licenses/source revisions and distribution
obligations. No overall project license has yet been selected.

Some decoders open RTL USB themselves. The supervisor must stop and reap the
generic IQ engine before granting such an adapter ownership. Do not assume all
tools can share one `rtl_tcp` connection or accept identical IQ formats/rates.
SDR++ remains an optional diagnostic/reference application, not the required
website backend; its remote-IQ server is a different protocol/product.

### Ownership and command behavior

The radio supervisor is the single authority, independent of browser lifetime.
Serialize validated commands; include request ID, authenticated operator,
expected receiver revision and task ID. Frequencies are integer Hz, display
labels are separate, and requested values remain distinct from confirmed state.

A listener can join the current stream without becoming its controller. A new
task that displaces another requires an explicit authorized switch showing the
affected task (including backup AIS). Reject stale commands and duplicate starts.
Stop ends the entire active process group, waits for release, then allows the
next task. A timeout produces an error; it must never silently start a second
USB owner. Use process supervision and a host-local exclusive device lock as
defense against another application instance. Expiring a browser/control lease
alone cannot establish that the device is free.

Increment a stream/task epoch on retune, restart or handover. Flush old audio
and reject stale events so aircraft audio cannot be labeled VHF after switching.
Bound command, audio, spectrum and telemetry queues separately. Supervisor crash
must terminate its children; restart to idle. USB return, API restart and browser
reconnect do not automatically resume RF acquisition. An explicit later startup
policy for continuous AIS can be added and tested separately.

## 4. Audio and live data

For the owner's initial **self-signed certificate with browser bypass**, prototype
two same-origin paths with generated test audio before RF integration. Recommend
an authenticated **HTML audio MP3 stream** as the compatibility baseline, encoded
once per station by a pinned FFmpeg subprocess managed by the API media adapter
(no USB access). A generated PCM fixture exercises this with `radio` absent.
Also test lower-latency binary PCM over
**WebSocket → AudioWorklet**, enabled when that actual browser session supports
it. Do not require installing a CA or enabling global browser security overrides.
MP3 encoder/package licensing joins the dependency inventory.

Certificate bypass is not proof that secure-context APIs or WSS will work in every
browser. Check `window.isSecureContext`, worklet loading, session cookies, stream
fetch and audible output on the actual devices. Where PCM works, include sample
rate, channels, sequence and task epoch; resample to the actual AudioContext rate.
Use short frames and a bounded jitter buffer, initially about 200–500 ms. For
HTML audio, close/reset the stream on task epoch changes to discard old buffering.

Mono 24 kHz/16-bit PCM is 48 kB/s before protocol overhead; stereo 48 kHz is
192 kB/s. Four stereo listeners are about 6.1 Mbit/s before overhead. Share one
decoded stream; do not create a separate demodulator for each browser. A slow
client drops old frames/reconnects rather than backpressuring radio acquisition.
Send reduced spectrum frames at a bounded rate, initially 5–10 updates/second;
do not send raw IQ to every browser.

Require an explicit Play gesture, local mute/volume and visible buffering,
suspension and reconnect state. The selected certificate/bypass workflow is part
of audio acceptance; no cross-browser compatibility claim precedes that test.
Test actual iOS/Safari behavior early; background tabs/screen lock can suspend
playback and must not be advertised as guaranteed continuous monitoring.
Measure and show the selected transport's buffering/latency. If neither path
works on a required device, record that acceptance gap and investigate it within
the requested bypass setup; do not silently switch to mandatory CA installation.
WebRTC/Opus is
a later option if routed/WAN bandwidth tests justify its additional complexity.

Structured events use typed JSON with source, UTC observation/receipt times,
validity, units and age. Use monotonic clocks for local timeouts. On reconnect,
send a current snapshot before live deltas. Treat decoder-generated names and
metadata as untrusted display text. Keep large capture/image downloads separate
from the real-time state connection.

## 5. NGINX, HTTPS, access and host ownership

**Recommend NGINX.** It fits the parent project's existing operations, serves
static assets and proxies long-lived WebSockets well. Uvicorn handles Python;
NGINX handles TLS and the single entry point. Explicitly configure WebSocket
upgrade headers, heartbeats/timeouts and streaming buffering. Caddy would also
work, but its local CA does not remove client trust setup; it offers little
advantage for this fixed private-certificate requirement.

Use a dedicated SDR gateway container, not changes to the running navigation
NGINX instance. The child owns reusable Compose/images and SDR routing. The
parent owns host deployment bindings, network policy, certificate provisioning,
USB/udev integration and service startup. A parent-managed private deployment
override supplies those host values. Publish only 9443 on the agreed private
address; do not expose API/radio ports or a Docker socket. Verify Docker firewall
behavior rather than assuming a host UFW rule controls published containers.
Existing routed Tailscale/DMVPN access stays on the owner's external hardware.

### Certificate lifetime and trust

**Owner decision:** start with a directly **self-signed server certificate and
browser warning bypass**. The owner already has an internal CA and will choose
when to migrate to it. Do not create another CA, require client trust installation
or change navigation's certificates. This exception applies to the SDR browser
entry only; SSH, Git and automated connection verification remain enabled.

Set the SDR server certificate's explicit expiry to **2029-01-02 00:00:00 UTC**
or later, covering the whole of December 2028 in the owner's timezone. For issue
in December 2026 that date fits within Apple's documented 825-day ceiling.
Include actual selected DNS/IP SANs, serverAuth, SHA-256 and at least RSA
2048-bit keys. Record the leaf fingerprint and exact dates. Test the requested
warning-bypass flow in Safari, Chrome and Firefox, including iOS; enterprise or
device policy may affect whether an exception is available. See the linked
[certificate evidence](research/web-and-container-architecture.md).

Keep the leaf key in protected ignored storage and mount it read-only into NGINX.
Do not regenerate it on container startup. Automated checks explicitly trust the
exact public self-signed certificate and verify SAN/expiry; do not use a general
verification bypass. Avoid HSTS during the browser-exception phase. Later replace
the leaf/chain with the owner's internal-CA-issued certificate, retaining URLs
and the application; validate and reload NGINX, then repeat browser/audio checks.
Keep a rollback copy and show expiry warnings. No certificate is generated now.

Use app-local login initially: password hashes, server-side sessions, secure
HttpOnly/SameSite cookies, CSRF protection for commands and WebSocket Origin
checks. Define viewer/operator/admin roles; rate-limit login. Bootstrap the owner
account through a local administrative command with protected input. Do not
reuse GLOBAL.env or navigation credentials by assumption. Optional later portal
SSO must preserve local/offline access. No arbitrary shell/update/reboot endpoint.

### USB work cannot all live inside containers

The [read-only observation](operations/2026-12-06-planning-observation.md) found
an RTL2838 USB device bound to `dvb_usb_rtl28xxu`, an inaccessible USB node for
the SSH user, and no TCP listener on 9443. The owner confirms the dongle is unused
and available for this work. A default DVB claim is consistent with that state.

At the hardware milestone, identify the exact device and antenna, preserve
current binding information, release the DVB interface and establish a narrow
udev group rule. If persistent blacklisting is needed, first check for other DVB
hardware and document restoration; no blind removal of unrelated drivers.
No host-wide SDR packages or reboot should be necessary merely to test userspace
USB access. Keep bias tee off and do not modify EEPROM as routine setup.

Pass only the resolved dongle USB node to `radio`, running as a non-root user
with the required numeric group. Avoid `privileged`, host networking and broad
USB mounts. USB reconnect can change the node number: a parent-owned resolver/
systemd helper can re-resolve identity and recreate only the radio service with
a generated private device override. Its inputs/commands must be fixed and
validated, not supplied by the browser. Test unplug/replug and leave reception
idle afterward. If narrower mapping is impractical, document a broader bus/cgroup
alternative and its tradeoff before adopting it.

## 6. Build milestones and exit gates

These are future steps. Completing this document checks none of the software or
hardware gates below. Each milestone records commit/image IDs and evidence.

### F0 — Contracts and project structure

1. Create the application package, typed module manifest and all thirteen routes.
   Define receiver, telemetry, audio, GPS, job and artifact schemas first.
2. Add module interfaces and deterministic mock/replay adapters. Share common
   tuning/player/status widgets; keep module adapters separately loadable.
3. Establish locked dependencies, ARM64 build definitions, configuration examples,
   feature flags, local asset provenance and tests for contracts and permissions.
4. Document settings/storage migrations and application build/version reporting.

**Gate:** every module has a route, requirements and independent capability state;
missing decoders cannot prevent the application importing or starting. No USB
or marine endpoint is required. Suggested future layout extends existing folders:

```text
services/api/          Python app, modules, auth, state and artifact API
services/radio/        Supervisor, DSP flowgraphs and decoder adapters
services/jobs/         Offline task runner and analyzers
web/templates/        Shell, shared components and thirteen page templates
web/static/           Local CSS, JavaScript, audio worklet and map assets
config/bands/          Dated regional channel packs and schemas
deployment/           Images, Compose, NGINX template and safe examples
tests/                Contracts, replay, browser and failure fixtures
docs/testing/         Actual milestone evidence, including pending gates
```

### F1 — Complete working website foundation, before radio sections

1. Build `gateway` + `api`, login/roles, all routes and responsive shared shell.
   Display unfinished capabilities honestly; keep Home/service status functional.
2. Implement presets/settings persistence and demo/replay separation. Add a
   persistent player and local test audio without any RF source.
3. Build Linux ARM64 images; validate Compose/NGINX config. Prepare parent-owned
   bindings, protected settings, certificates and scoped startup records.
4. Deploy the website foundation on BOATPI5 at 9443 when implementation begins.
   Test the requested certificate bypass and audio on actual
   Mac/Windows/tablet/iPhone browsers.
5. Exercise offline WAN loss, missing radio service, API restart and failed jobs.
   Review all thirteen layouts against available pictures and owner requirements,
   including AM/ADS-B and the new NAVTEX/fax pages without dedicated pictures.

**Gate:** usable authenticated website, persistent settings, working synthetic
audio and all thirteen destinations on the target devices. No page implies live
reception. Existing navigation remains operational. Record any unavailable
physical test device as an open acceptance gate, not a pass.

### R0 — Shared hardware and receiver foundation

1. Apply the scoped USB/driver steps above and record exact library linkage,
   detected tuner/model evidence, supported settings, antenna and bias-tee state.
2. Start a bounded sample test; measure loss, CPU, temperature and USB stability.
   Validate Q-branch direct sampling separately before AM/HF claims.
3. Implement supervisor ownership/stop/recovery and native adapter contracts;
   prove stale-command and competing-client behavior using replay first.
4. Connect live status, acquisition and events to Home. For listening modules,
   implement the common audio/FFT path and compare replay with bounded live audio.
5. Prove exact-device reconnect, permission failures, decoder crashes and idle
   recovery without restarting navigation or the web service.

**Gate:** one proven hardware owner, bounded acquisition, reliable Stop and honest
failure state. A data module needs this shared acquisition/ownership contract;
it does **not** depend on completing voice DSP, FM or every preceding page.

### M — Independently selected feature increments

Select any card from the [module workbook](planning/module-workbook.md). For each:
implement with replay → verify API/UI and failure paths → enable a bounded live
test → record reception limitations → mark only accepted capabilities ready.
Retain a feature flag/rollback that leaves the website and accepted modules usable.
Ship base listening/decoding before optional enhancements within the same page.

### O — Operational release, repeated as features are added

Use the [validation/operations plan](planning/validation-and-operations.md) for
backup/restore, version rollback, storage pressure, load, USB recovery and device
acceptance. Take short, observed measurements first. A controlled host reboot
or longer soak requires appropriate coordination with navigation and physical
recovery; the plan schedules no unattended campaign or destructive power test.

## 7. Inputs that can wait until their milestone

The shell can be built now without an antenna decision, live GPS, chosen cruising
region, AIS export endpoint, HD broadcast or satellite pass. Before live RF tests,
record the installed antenna/coax/filter/LNA and local reception targets. Before
HTTPS deployment, establish the real hostname/SANs, browser bypass and account setup.
Before GPS/AIS integration, agree producer/consumer contracts through the parent.
Before large captures/maps, set storage budgets and data licensing. These are
targeted implementation inputs, not reasons to block the thirteen-page foundation.
