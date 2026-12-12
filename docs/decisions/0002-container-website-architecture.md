# ADR 0002 — Modular Compose website and one receiver owner

- Date: 2026-12-06
- Status: **accepted for the website foundation** following the owner's request
  to start implementation. Radio/worker choices and RF performance remain proposed.
- Scope: TRAVBOAT-SDR, coordinated with parent-owned host/network/TLS integration

## Context and established owner decisions

The owner requests a container-first implementation plan on BOATPI5, preferably
Compose and modern Python/HTML. Build all eleven page shells first, then choose
modules independently while working sections remain available. Use responsive
Mac/PC/tablet/iPhone layouts with Chrome/Safari/Firefox coverage. Start on HTTPS
9443 with a **self-signed server certificate and browser bypass**, valid through
at least December 2028; migrate later to the owner's existing internal CA.
The owner confirms the unused V3 is available for SDR setup/testing. All RF
operation remains receive-only; navigation's existing services must be preserved.

## Decision and remaining proposals

Adopt the [implementation plan](../implementation-plan.md): NGINX gateway,
FastAPI/Jinja/HTML/CSS/JavaScript application, separate single-owner receiver
supervisor and optional offline file worker. Use typed capability manifests so
missing/unfinished adapters do not prevent the website from running. Begin with
gateway/API only, then add selected live modules behind stable contracts.

Recommend Python 3.14 for API and Debian-matched Python 3.13 for packaged GNU Radio
bindings in the radio container. Use native signal processing/decoder tools under
Python supervision. SQLite and bounded local artifacts suffice initially; no
separate broker/database cluster is proposed. Pin and validate actual ARM64 builds.

Use same-origin HTML audio streaming as the initial compatibility path and test
PCM/AudioWorklet as a lower-latency option under the requested certificate bypass.
Do not require a new CA. Proposed leaf expiry is 2029-01-02 00:00:00 UTC.
The parent supplies host deployment overrides, USB rules/device resolution,
private listener policy and certificate files; the child supplies application
Compose/images and gateway routes. No change to navigation's NGINX or credentials.

## Alternatives and consequences

A single container is simpler initially but couples USB/DSP and web failures.
One container per page complicates USB ownership and deployments. The proposed
split keeps the website up while a decoder is missing or fails, and supports
offline image analysis without an additional receiver. A single dongle still
cannot serve independent separated bands concurrently.

NGINX aligns with parent operations; Caddy is viable but automatic local-CA setup
does not match the initial certificate decision. SDR++ remains useful for
diagnostics, but its native GUI/IQ server is not the requested browser interface.
A larger JavaScript framework, Redis, PostgreSQL and WebRTC are deferred until
measured needs justify them, not permanently prohibited.

Costs include implementing typed adapter/process supervision, USB re-enumeration,
browser audio buffering and cross-device tests. GNU Radio performance, dependency
licenses, self-signed bypass behavior and Pi coexistence are explicit validation
gates. Parent coordination remains required for shared host changes. This ADR
does not enable marine feeds, schedule unattended tests or claim RF success.

The later [ADR 0003](0003-receiver-status-service.md) implements the receiver's
identity/idle status subset. Acquisition/DSP/worker choices remain future work.

## Scope extension — 2026-12-12

The owner added NAVTEX and HF Weather Fax, extending the source shell to thirteen
pages through the existing capability registry. Their disabled placeholders require
no new service or decoder dependency; the deployed eleven-page release is unchanged.
Actual RF and decoder choices wait for a later task. Original decision context above
records the eleven destinations known on 2026-12-06.

## Foundation implementation

NGINX 1.30.8 and Python 3.14.10/FastAPI 0.165.2 run on actual BOATPI5 ARM64.
Both containers have read-only roots, fixed users, resource/log limits and no
USB/Docker socket. The API owns SQLite and authenticated same-origin HTML/API/WSS;
the parent sysfs timer publishes only USB presence/driver metadata. SQLite uses
rollback/DELETE journaling pending verification of the actual library's WAL fix.
Account passwords use Argon2; server-side session tokens are stored hashed.
At the owner's request, the account matches the BOATPI5 username/sudo password;
it is an independent app hash requiring coordinated password rotation.
The synthetic diagnostic is one build-time encoded MP3 fixture, paced to at most
four listeners. Live fan-out/encoding and PCM/worklets remain later work.
The direct self-signed leaf expires 2029-01-02 00:00 UTC. See
[operations](../operations/foundation.md) and
[validation](../testing/2026-12-06-foundation.md) for exact boundaries/evidence.
