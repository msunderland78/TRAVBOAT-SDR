# Website foundation validation — 2026-12-06

Scope: the owner authorized starting F0/F1 on BOATPI5. All eleven page shells
are deployed, with login, presets/preferences, USB-presence metadata and synthetic
audio. Live receiver/DSP/decoder work has not started. This record distinguishes
implementation evidence from the remaining acceptance gates.

## Implemented and deployed

- Two actual ARM64 Compose containers: NGINX gateway and Python API. Read-only
  roots, fixed users, resource/log limits, no USB/Docker socket, private IPv4 9443
  publication and unpublished API. Parent startup/timer units are enabled.
- Eleven routes and responsive navigation/player; reference selections and saved
  presets work on the listening pages. Sensor tabs, offline empty maps and
  satellite capture/gallery placeholders expose the complete structure honestly.
  Live tune/scan/seek/capture/decode controls remain disabled and commands return
  an explicit unavailable result. No fake signal/target/receiver data is generated.
- Argon2 local accounts, secure server-side sessions, origin/CSRF checks, login
  throttling, role checks, per-user preset isolation and SQLite migrations.
  Owner correction applied: account matches BOATPI5 username/sudo password;
  original account was renamed in place, preserving settings and revoking old
  sessions. The database contains one account. It is not host/PAM authentication.
- WSS snapshots and HTTP recovery fallback; fresh/stale metadata-only USB state.
  Actual observation reports the existing DVB claim and reception unavailable.
- One build-time encoded, 30-second 440 Hz mono MP3 diagnostic, paced over the
  authenticated same-origin endpoint. Local pause/stop/volume and navigation
  persistence work; no per-client encoder or USB acquisition is involved.

## Runtime and reproducibility

| Component | Actual selected version / evidence |
| --- | --- |
| Host | aarch64 Pi 5, Ubuntu 26.04; Docker 29.10.1 / Compose 5.8.1 |
| Python base | 3.14.10 slim-trixie, digest pinned in Dockerfile |
| API image | `sha256:196cd05c028298701d17ce8ed7a86a24fae1f4692370bf5791af1fed5e7ec112` |
| NGINX | 1.30.8 alpine, digest pinned in Compose |
| FastAPI / Uvicorn | 0.165.2 / 0.55.0 |
| Jinja / Argon2 | 3.1.6 / argon2-cffi 25.1.0 |
| SQLAlchemy / Alembic | 2.1.10 / 1.20.1 |
| WebSockets / multipart | 16.1.1 / 0.0.34 |
| SQLite | 3.46.1; DELETE journal, synchronous FULL; WAL remains disabled |
| FFmpeg | Debian `7:7.1.6-0+deb13u1`; actual build reports GPL v2 or later |
| Source locks | `uv.lock`, hashed `deployment/requirements.lock`, base digests |

Direct installed-package metadata reports MIT for FastAPI/Argon2/SQLAlchemy/
Alembic, BSD for Jinja, BSD-3-Clause for Uvicorn/WebSockets, and Apache-2.0 for
python-multipart. Installed wheels retain their license material; Debian
copyright files and `/opt/app/assets/system-packages.txt` remain in the image.
The earlier [architecture research](../research/web-and-container-architecture.md)
links primary sources. This inventory is not a complete redistribution-license
audit of every OS/transitive dependency. Project licensing remains undecided.

## Executed checks

| Check | Observed result |
| --- | --- |
| Source checks | Child structure/links/exclusions/13 original reference hashes; Python lint; JavaScript syntax; parent registry and six unit tests |
| Focused API tests | 10 pass: auth/logout/CSRF/origin, expired-form recovery, all eleven routes, preset validation/escaping/isolation, persisted preferences, roles/unavailable RF, stale metadata, WSS auth, headers/body/host checks and login throttling |
| Browser engines | Chromium 159.0.8154.6, Firefox 159.0 and WebKit 27.2: eleven routes at 1440/390 pixels, no horizontal overflow, preset save/reload/delete, channel search, HF 100 Hz stepping and mode display; no JavaScript page errors |
| Offline assets | Non-origin browser requests blocked during that smoke run; routes and interactions work without external assets |
| Browser audio | Each engine's decoded media clock advances; playback continues across section navigation and stops locally |
| Two clients | Two independent Chromium sessions play simultaneously; changing one volume/stopping one does not stop the other; production WSS snapshots received |
| Physical owner trial | Owner opened Firefox with a certificate exception, signed in and heard the tone; after its level increase, reports it is pretty loud, with a little more volume desirable |
| TLS | Direct self-signed leaf, expiry 2029-01-02 00:00 UTC; OpenSSL 3 and Python 3.14 HTTPS verify exact leaf plus IP; no HSTS |
| Runtime syntax | Rendered Compose validates; mounted NGINX configuration passes `nginx -t`; both container health checks pass |
| API replacement | A validation preset and existing session survive replacement; verified HTTPS available within 7.5 seconds measured from starting the scoped operation; validation preset removed |
| Backup/restore | SQLite online backup; separate temporary restore, integrity `ok` and expected validation preset; temporary restore removed. New protected backup after the credential correction has integrity `ok` and one account |
| Coexistence | Navigation web/desktop remain healthy with original container IDs/start times and zero restarts; navigation, web, native socket and SMB units remain active |
| Short resource observation | During browser checks: API about 76 MiB/512 MiB and 7.05% CPU; gateway about 3.5 MiB/128 MiB and 2.85% CPU. A snapshot, not a sustained load/thermal test |

The API suite emits a Starlette test-client deprecation warning for httpx; all
tests pass. Production does not use that test client. Exact raw evidence and
screenshots remain under ignored `local/validation/` and `local/dev/`.

## Problems found and corrected

Initial deployment caught a Compose tmpfs YAML quoting error and NGINX temporary
paths on a read-only root. Both were fixed before a healthy listener was reported.
Browser QA fixed HF fine-frequency/mode display and a stale Pause label after Stop.
The expired sign-in form originally produced raw JSON in the owner's Firefox;
it now returns the styled form with a new nonce and clear retry message. A focused
regression plus verified HTTPS retry/login passes after deployment.

The owner found the first synthetic tone too quiet. Its encoding gain was raised
by about 18.4 dB; the final decoded file measures **−18.5 dBFS peak / −21.6 dBFS
mean**, leaving headroom. The owner then confirmed usable louder playback and
asked to retain the reference that slightly more volume would be desirable.
This is diagnostic-tone feedback; live-radio demodulator gain/AGC/limiting remain
unimplemented. No subsequent gain increase was requested or applied.

An initial WebKit navigation returned an offline error; the standalone network
check and complete rerun passed. An overlapping two-client run timed out; the
isolated two-client check passed. These are not evidence of a tested maximum
listener/load capacity. macOS system Python 3.9/LibreSSL failed the exact-leaf
trust probe; Python 3.14/OpenSSL 3 passed without disabling verification.

## Remaining gates

Physical Safari/iPhone/iPad/PC/TV trials, background/resume, optional AudioWorklet
and PCM, routed remote access, sustained concurrent load/temperature, disk-full
handling, full backup archive/image/schema rollback and host reboot/power loss
remain open. The enabled service is not proof of boot recovery.

No RF samples, channel 16 voice, tuner identity, antenna/coax suitability,
direct sampling, receiver contention/hotplug, decoder output, GPS or AIS export
has been validated. R0 and independently selected modules retain their workbook
gates. Preserve navigation and all disabled marine feeds. No unattended scan,
soak or reboot is scheduled.
