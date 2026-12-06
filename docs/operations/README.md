# Operations records

No SDR deployment exists yet. The [planning observation](2026-12-06-planning-observation.md)
records a scoped read-only SSH inventory, including DVB binding, permission
limitation and free port 9443. Antenna/userspace driver/RF testing remain open.
The [operations workbook](../planning/validation-and-operations.md) describes
future deployment, certificate bypass, USB recovery, storage and restore gates. Store private addresses, device serials
and raw command evidence in ignored `local/`; commit a redacted result summary.

Use existing keyed SSH and verified host keys. Parse only required connection
keys from the parent's ignored `GLOBAL.env` as data. Never echo its values or
load the file as shell code. This initialization did not require SSH or sudo.

Before installation, document selected versions/digests, least-privilege USB
access, TLS/login/network integration, persistent paths, health checks, startup,
clean shutdown and rollback. Later record unplug/replug, bounded load, WAN-loss,
backup/restore and boot recovery evidence. Avoid an unconditional privileged
container or broad host changes before assessing the actual device requirements.
