# Website foundation operations

Current selection is now [Aircraft](aircraft.md); this document retains the earlier
milestone and still-applicable host/account boundaries.

Historical foundation release, deployed on BOATPI5 ARM64 on 2026-12-06.
The later [Home status milestone](home-status.md) adds the receiver container,
selected-device USB access and a new source release. The unchanged HTTPS/login/
SQLite behavior below still applies; use the later record for current host paths.
The owner authorized starting F0/F1.
This is the eleven-page website, not live RF reception. The parent owns shared
host configuration; the child owns application source/images/Compose/NGINX routes.
Parent ADR 0010 records the host boundary. Navigation was not restarted or changed.

## Access and credentials

HTTPS listens on the inspected private IPv4 address, port 9443. The workstation's
ignored `local/access/website-url.txt` holds the URL and `SDR-login.txt` holds
credentials. The owner explicitly requests the BOATPI5 username/sudo password
for this login. The app stores an Argon2 hash in its own database; it does not
authenticate through PAM, execute sudo on login, or read GLOBAL.env. Keep future
host/application password rotations coordinated. The initial generated SDR-only
account was renamed in place; presets/preferences were retained and old sessions
revoked. There is one current application account.

The direct self-signed RSA3072 server leaf expires **2029-01-02 00:00:00 UTC**.
Use the browser's warning bypass. No new CA or trust-store installation is needed.
Private SANs cover the inspected IP/hostname plus loopback for health checks;
the literal origin uses the private IP because workstation short-hostname lookup
was unavailable. The application requires that exact origin for writes and WSS.
HSTS is deliberately absent during this phase. Automated HTTPS checks trust the
exact leaf and verify the IP/name; SSH and Git verification remain enabled.

NGINX binds only that IPv4, allows RFC1918 and loopback sources, and denies others.
It does not publish an API port, wildcard host listener or IPv6 listener. The
ordinary outbound Docker bridge remains available. Routed remote access, DNS
changes, future public exposure and internal-CA migration need their own checks.

## Installed paths and boundaries

| Path/unit | Purpose |
| --- | --- |
| `/srv/travboat-sdr/releases/foundation-20261206` | Selected source/Compose release |
| `/etc/travboat/sdr/service.env` | Root-only release selector, `SDR_REPO_DIR` |
| `/etc/travboat/sdr/runtime.env` | Private origin, paths and selected API image |
| `/etc/travboat/sdr/private.yaml` | Parent override publishing private IPv4 9443 |
| `/etc/travboat/sdr/private-access.conf` | Parent NGINX source allow policy |
| `/etc/travboat/sdr/tls/` | Certificate and private key; gateway UID 101 readable |
| `/var/lib/travboat-sdr/app/` | UID 10001, mode 0700; SQLite database mode 0600 |
| `/var/lib/travboat-sdr/host-info/status.json` | Atomic metadata-only USB observation |
| `/var/lib/travboat-sdr/backups/` | Root-only online database backups |
| `sdr.service` | Enabled oneshot Compose startup; Docker restart policies retain containers |
| `sdr-host-status.timer` | Enabled 30-second observation; stale after 90 seconds |

The API and gateway run as fixed non-root users with read-only roots, dropped
capabilities, no-new-privileges, bounded tmpfs/PIDs and local Docker log rotation
(3 × 10 MB per container). Limits are API 0.5 CPU/512 MiB and gateway
0.25 CPU/128 MiB. Neither gets USB devices, host networking or Docker's socket.
The root-owned constrained systemd probe reads sysfs IDs/product/driver only;
it does not open the dongle, capture data or publish its serial number.

## Build, validate and operate

Use a fresh reviewed source release for later updates. Keep state/certificates
outside releases. The API Dockerfile pins Python's ARM64-capable base digest,
hash-locked Python dependencies and FFmpeg package version. NGINX is digest-pinned.
Build on BOATPI5, retain the image ID and package inventory, then validate the
rendered Compose file and `nginx -t` before changing the selected service.

Run these commands on BOATPI5 with authorized sudo. The Compose paths are
resolved relative to `deployment/compose.yaml`; do not override the project
directory to the repository root:

```sh
sudo docker compose --project-name travboat-sdr \
  --env-file /etc/travboat/sdr/runtime.env \
  -f /srv/travboat-sdr/releases/foundation-20261206/deployment/compose.yaml \
  -f /etc/travboat/sdr/private.yaml config --quiet
sudo docker exec travboat-sdr-gateway-1 nginx -t
sudo systemctl status sdr.service sdr-host-status.timer
sudo docker inspect --format '{{.State.Health.Status}}' travboat-sdr-api-1 travboat-sdr-gateway-1
```

Build explicitly with `docker build -f deployment/Dockerfile.api -t <release-tag> .`
from the child release root. Select that image in the protected runtime settings.
The systemd unit uses `--no-build --pull never`; starting/rebooting does not fetch
new software. Its stop action affects only the `travboat-sdr` project. Preserve
navigation units and containers. After any app replacement, check verified HTTPS,
saved presets/session continuity, WSS reconnect and navigation health.

Account maintenance prompts without putting a password into process arguments:

```sh
sudo docker exec -it travboat-sdr-api-1 python -m sdrapp.admin set-password --username <boatpi5-user>
```

Use `create-user` only for an explicitly intended additional account. Account
roles are viewer/operator/admin; receiver commands are disabled for everyone.
Password changes revoke sessions. Never copy GLOBAL.env into a container or
image. A bootstrap/rotation tool may pass only the selected username/password
through protected stdin; remove private transfer files immediately.

## Persistence, recovery and certificate replacement

SQLite has Alembic migration `0001_foundation`, DELETE journal mode, synchronous
FULL and foreign keys. The actual image uses SQLite 3.46.1; WAL stays disabled
pending verification of the documented patch gate. Presets are per-user and
limited to 100. Sessions expire after eight hours. Frequency selection and
saved presets do not execute a receiver command.

Back up a live database using SQLite's online backup API, not a raw concurrent
file copy. The source is `/var/lib/travboat-sdr/app/sdr.sqlite3`; create the
destination under the protected backup directory, mode 0600. On this host a
root Python script can open the source with `file:<path>?mode=ro`, connect to a
new destination and call `source.backup(destination)`. Verify `PRAGMA
integrity_check` and restore a copy into a separate temporary directory before
using it. Include release/image identifiers and protected settings/certificates
in a complete backup. No backup scheduling was enabled.

For an actual restore, stop only SDR, preserve the current database for rollback,
restore a verified compatible copy with UID/GID 10001 and modes 0700/0600, then
start and validate. A pre-password-change backup restores its old login hash;
rotate the restored app password deliberately. Test image/schema downgrade on
an isolated copy before any production rollback. This first migration has no
accepted upgrade/downgrade campaign, hard-power or host-reboot evidence.

To migrate to the owner's existing CA, issue a leaf for the actual origin/SANs,
verify the key/chain and gateway file permissions, replace protected TLS files,
run `nginx -t`, then reload the gateway and verify each client. Coordinate any
origin change with private runtime settings and existing sessions. Do not add
HSTS until the intended trust/access policy is accepted.

## Current acceptance boundary

See [the validation record](../testing/2026-12-06-foundation.md). Synthetic MP3,
local volume and page navigation work; RF audio, receiver arbitration, DSP gain,
scan/capture/decoding, real GPS and exports are not enabled. The maps are honest
offline empty states. No overnight soak, host reboot or USB driver change was
performed. Continue physical browser acceptance and then R0/selected modules.
