# Website deployment `marine-pages-20261212` — 2026-12-12

The owner explicitly requested deployment of the new NAVTEX and HF Weather Fax
website pages. BOATPI5 now runs **API 0.10.1 with unchanged radio 0.10.0**.
Only the API container was replaced. The receiver stayed idle; no reception,
scan, measurement, recording, decoder or radio configuration was started.

## Release and provenance

| Item | Value |
| --- | --- |
| Release | `/srv/travboat-sdr/releases/marine-pages-20261212` |
| Child source | `90e71002a997b5cbc3c66fdc4ef9d2aac8fedbe2`, pushed to Gitea before packaging |
| Parent checkpoint | `82b22ced7ac194255432ad6f8c45dd8af6ab71b9` |
| API image | `travboat/sdr-api:marine-pages-20261212` |
| API image ID | `sha256:3795f3cd8d56b42489cb408b7927ff244d9c5676485183210a56c7665138b58f` |
| Retained radio image | `travboat/sdr-radio:recording-20261212` |
| Radio image ID | `sha256:436bff07150c7211537a5c04f577e73d451b828c5c2295b544dc5e01c4869ef0` |
| Archive SHA-256 | `e51f345dbb89b9dea5852c000e356c5252f1c008f26bc33bac80c1d42ae98579` |
| Switch completed | 2026-12-12 21:58:21 UTC |

The archive contains the committed runtime inputs: deployment, services, web,
band configuration, dependency metadata and Docker exclusions. `RELEASE.json`
records source, image IDs, checksum, backup and switch time on BOATPI5. It contains
no credentials. Previous releases and images remain available.

The new release adds `/navtex` and `/weather-fax`, navigation/Home cards and
disabled inbox/gallery previews, with thirteen routes in total. It also includes
the prior source correction for empty recording storage. The API patch version
updates static asset cache URLs. Radio code, runtime dependencies, Compose/NGINX
configuration, band plans and database schema did not change.

## Procedure executed

1. Verified SSH host identity and inspected the Pi read-only: aarch64, ample disk
   space, all five containers healthy, receiver idle with fresh status.
2. Transferred a checksum-verified archive of the pushed source. Confirmed
   Compose, NGINX, API Dockerfile and production dependency lock match the old
   release. Built API natively on BOATPI5 and checked image architecture `arm64`.
3. Ran the image without network/USB, with read-only root, dropped capabilities,
   no-new-privileges and production CPU/memory/PID limits. App import/version,
   thirteen modules, both disabled templates and an ephemeral SQLite migration/
   integrity check passed; journal mode remained DELETE.
4. Took an online SQLite backup in `/var/lib/travboat-sdr/backups/`, named
   `before-marine-pages-20261212T215814Z.sqlite3`, mode 0600, integrity check OK.
   Saved both selectors as `.before-marine-pages`, mode 0600. Validated candidate
   Compose configuration without printing private settings.
5. Rechecked idle state and held the existing exclusive resolver lock at
   `/run/lock/travboat-sdr-receiver.lock` while replacing selectors and recreating
   only API with `up -d --no-deps --no-build --pull never --wait --wait-timeout 90 api`.
   The timer stayed active; its resolver skips when the lock is held. The radio
   selector and device signature were preserved. No radio/gateway/nav recreation.
6. Released the lock, validated NGINX configuration and checked HTTPS using the
   existing public leaf certificate, including hostname and validity checks.
   `/healthz` returned OK, version 0.10.1. No trust-store or certificate changes.

## Observed verification

| Check | Result |
| --- | --- |
| Workstation source | `make test`: lint and 87 tests pass (13.25 s); existing Starlette/httpx deprecation warning. `make check` and `git diff --check` pass. |
| API | New container, expected image, healthy, zero restarts. |
| Radio, gateway, both navigation containers | IDs, image IDs, creation/start times, restart counts and health unchanged; all healthy. |
| Receiver | Idle, fresh status; same boot ID and command revision, no task/frequency/mode. |
| Parent controls | Services/timers unchanged; protected binding/access, device selector and certificate/key hashes unchanged. |
| Database | Integrity OK; users, presets and preferences unchanged before/after browser tests. |
| Browser smoke on deployed site | Chromium 159.0.8154.6, Firefox 159.0 and WebKit 27.2: thirteen routes, no script errors, zero receiver-command requests. |
| Layout/navigation | All routes at 1440/390 px; new pages also at 768/1024 px. Direct loading, keyboard, back/forward, disabled controls and no page-wide overflow pass. |
| Regression/offline assets | Preset save/reload/delete, channel search and local HF draft controls pass; external requests blocked. Shared audio element retained. |
| Aircraft Record panel | Three engines show `0 saved · 0 MB of 512.0 MB used`, no recordings, disabled controls and CSS version 0.10.1; zero receiver commands. |

The browser checks use the owner's self-signed application exception. Separate
HTTPS verification trusts the existing public certificate; general TLS and SSH
verification were not relaxed. Screenshots and raw evidence remain ignored under
`local/validation/marine-pages-20261212/`. Parent `make check` includes its 14 tests.

## Rollback

Not exercised. The immediate target is `recording-20261212`, API/radio 0.10.0.
With the receiver idle, acquire the same resolver lock using `flock`/`fcntl`,
restore `/etc/travboat/sdr/runtime.env.before-marine-pages` and
`service.env.before-marine-pages` over their live names (0600), then recreate only
API. Use project `travboat-sdr`, the restored runtime env, old release
`deployment/compose.yaml`, parent `private.yaml`, old `compose.receiver.yaml`,
parent `receiver-device.json` and profile `receiver`, with
`up -d --no-deps --no-build --pull never --wait api`. Release the lock and verify
HTTPS, container health and idle status. Do not remove the device signature or
restart radio/timers for this API-only rollback. No database restore is needed:
the schema is unchanged. Older rollback records remain applicable to their releases.

## Limits and existing observations

- NAVTEX and fax reception/decoding remain unconfigured and disabled. No RF or
  audible playback test was performed; browser success is not reception evidence.
- Physical Safari/iOS/TV acceptance and reboot behavior were not tested. At a
  future `sdr.service` start, the unchanged gateway configuration's new source path
  may cause a gateway recreation, as with earlier releases.
- The pre-existing failed `navigation-smb.service` was unchanged and not investigated.
- No receiver recording or runtime capture was collected, deleted or uploaded.
