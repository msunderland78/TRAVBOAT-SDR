# Web/container architecture evidence — 2026-12-06

This extends the earlier [radio research](README.md) for the now-requested
[implementation plan](../implementation-plan.md). Recommendations are proposals,
not installed components. Public metadata was read; no images were pulled, native
packages built, application dependencies installed or runtime tests performed.
The separate [host observation](../operations/2026-12-06-planning-observation.md)
is read-only. Downloaded metadata remains in ignored local research storage.

## Container and Python feasibility

The official image definitions inspected this date list ARM64 for
`python:3.14.10-slim-trixie` and NGINX stable `1.30.8-trixie`. These are evidence
of published architecture support, not tested image digests. Lock actual manifests
and scan dependencies during F0/F1. A Debian container userspace does not replace
the Ubuntu host kernel.
[Python image definitions](https://raw.githubusercontent.com/docker-library/official-images/master/library/python),
[NGINX image definitions](https://raw.githubusercontent.com/docker-library/official-images/master/library/nginx).

FastAPI supports custom Python images, Jinja templates and WebSockets, which fit
the proposed server-rendered shell with live updates. Use a locked build with
`uv`; do not depend on developer hot reload in production.
[FastAPI containers](https://fastapi.tiangolo.com/deployment/docker/),
[templates](https://fastapi.tiangolo.com/advanced/templates/),
[WebSockets](https://fastapi.tiangolo.com/advanced/websockets/),
[uv Docker integration](https://docs.astral.sh/uv/guides/integration/docker/).

PyPI JSON metadata retrieved directly this date reported the following. License
metadata is a discovery aid; retain actual license files for adopted versions.
These versions are not installed or a combined compatibility-tested lockfile.

| Package | Observed version | Metadata license | Source |
| --- | --- | --- | --- |
| FastAPI | 0.165.2 | MIT | [PyPI](https://pypi.org/project/fastapi/) |
| Uvicorn | 0.55.0 | BSD-3-Clause | [PyPI](https://pypi.org/project/uvicorn/) |
| Pydantic | 2.14.4 | MIT | [PyPI](https://pypi.org/project/pydantic/) |
| Jinja2 | 3.1.6 | BSD classifier | [PyPI](https://pypi.org/project/jinja2/) |
| SQLAlchemy | 2.1.10 | MIT | [PyPI](https://pypi.org/project/sqlalchemy/) |
| Alembic | 1.20.1 | MIT | [PyPI](https://pypi.org/project/alembic/) |
| uv | 0.13.13 | MIT OR Apache-2.0 | [PyPI](https://pypi.org/project/uv/) |
| pytest | 9.2.0 | MIT | [PyPI](https://pypi.org/project/pytest/) |
| Playwright | 1.65.3 | Apache-2.0 | [PyPI](https://pypi.org/project/playwright/) |

Compose profiles select optional services; health-based dependency startup is
not ongoing failure recovery. Keep the website independent of optional hardware
services. Compose file secrets scope file access but do not make the source files
encrypted storage. Docker-published traffic needs actual firewall verification.
[Profiles](https://docs.docker.com/compose/how-tos/profiles/),
[startup order](https://docs.docker.com/compose/how-tos/startup-order/),
[secrets](https://docs.docker.com/compose/how-tos/use-secrets/),
[Docker firewall behavior](https://docs.docker.com/engine/network/packet-filtering-firewalls/).

## DSP and audio packaging

Debian trixie lists GNU Radio **3.10.12.0-1** and gr-osmosdr **0.2.6-4** for
ARM64. GNU Radio combines Python orchestration with native DSP and can consume
generated/recorded data. The packaged bindings depend on Python **>=3.13,<3.14**:
use that interpreter in the radio image rather than importing them into the
separate Python 3.14 API image. Package availability does not prove Pi throughput.
[GNU Radio package](https://packages.debian.org/trixie/gnuradio),
[gr-osmosdr package](https://packages.debian.org/trixie/gr-osmosdr).
The GNU Radio release includes [GPL v3 license text](https://raw.githubusercontent.com/gnuradio/gnuradio/v3.10.12.0/COPYING);
audit adopted linked components as part of the image inventory.

Debian offers FFmpeg **7:7.1.6-0+deb13u1**, including ARM64. An MP3 encoder can
provide one shared HTML audio stream while PCM/worklet mode is evaluated. Check
the selected build's enabled codecs and actual license: optional components
change FFmpeg's LGPL/GPL licensing. It is not a blanket permissive dependency.
[Debian FFmpeg](https://packages.debian.org/trixie/ffmpeg),
[FFmpeg license/build considerations](https://ffmpeg.org/legal.html).

## Browser, audio and initial certificate decision

AudioWorklet is broadly available but restricted to secure contexts. Use a Play
gesture and test actual session capabilities; certificate bypass alone is not
evidence of working worklets, WSS or audible playback. HTML audio is the initial
compatibility path, and lower-latency PCM is conditional on those checks.
[AudioWorklet](https://developer.mozilla.org/en-US/docs/Web/API/AudioWorklet),
[secure-context detection](https://developer.mozilla.org/en-US/docs/Web/API/Window/isSecureContext),
[autoplay rules](https://developer.mozilla.org/en-US/docs/Web/Media/Guides/Autoplay),
[HTML audio](https://developer.mozilla.org/en-US/docs/Web/HTML/Reference/Elements/audio).

The owner explicitly chooses a **self-signed server leaf and browser warning
bypass now**, then their existing internal CA later. No new CA or client trust
installation is part of the initial plan. Public documentation describes the
self-signed warning workflow, but it does not prove acceptance on these actual
devices. Verify the exact site/bypass/audio path early.
[Local HTTPS and self-signed certificates](https://web.dev/articles/how-to-use-local-https),
[secure-context specification](https://www.w3.org/TR/secure-contexts/).

Use an explicit NotAfter of **2029-01-02 00:00:00 UTC** to cover the requested
month fully. Apple's published requirements include SHA-2, RSA at least 2048
bits, SAN, serverAuth and a validity ceiling of 825 days. The proposed date is
within that interval if issued in December 2026. Its separate 398-day rule is
for preinstalled roots, not user/admin-added roots. Those documents do not
guarantee that every device permits browser exceptions.
[Apple certificate requirements](https://support.apple.com/en-us/103769),
[Apple public-root lifetime scope](https://support.apple.com/en-gb/102028).

NGINX requires explicit forwarding of WebSocket upgrade headers; idle timeouts
need heartbeats/configuration. Keep all media/state on the same origin for the
initial certificate exception. Caddy can manage local certificates, but that
does not eliminate client trust work and is not the owner's initial CA choice.
[NGINX WebSocket proxy](https://nginx.org/en/docs/http/websocket.html),
[Caddy automatic HTTPS](https://caddyserver.com/docs/automatic-https).

## Mapping, persistence and validation details

Leaflet's current site lists **2.0.0-beta.6**, with **1.9.4** as the stable 1.x
choice. Recommend locally served 1.9.4 for the first map proof, rechecking before
implementation rather than requiring a beta. Leaflet has a BSD-2-Clause license;
map tiles/data have their own terms. An offline relative plot can precede basemap
selection. [Leaflet install/version guidance](https://leafletjs.com/download),
[1.9.4 license](https://raw.githubusercontent.com/Leaflet/Leaflet/v1.9.4/LICENSE).

SQLite WAL supports concurrent readers but a single writer on local storage;
do not put its database on SMB/NFS. Upstream documents a WAL-reset race fixed
in 3.51.3+, with backports including 3.44.6 and 3.50.7. Verify the actual linked
library/fix before enabling WAL. Use a supported consistent backup operation.
[WAL behavior and fix](https://www.sqlite.org/wal.html),
[online backup API](https://www.sqlite.org/backup.html).

Playwright's WebKit is a test browser build, not branded Safari. It supplements
real Mac/iPhone/iPad tests; it cannot establish audible device output or the
actual browser-warning workflow. [Playwright browser support](https://playwright.dev/python/docs/browsers).

Remaining empirical questions are Pi load, USB hotplug mapping, full native
dependency linkage, browser bypass/stream behavior, audio delay, antenna coverage
and offline map/storage budgets. The implementation workbook makes these gates,
not assumptions or reasons to omit the required pages.
