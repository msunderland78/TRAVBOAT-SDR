# Operations records

No SDR deployment exists yet. The next inventory should record host/USB identity,
driver binding, relevant permissions/processes, current listeners and available
resources without disturbing navigation. Store private addresses, device serials
and raw command evidence in ignored `local/`; commit a redacted result summary.

Use existing keyed SSH and verified host keys. Parse only required connection
keys from the parent's ignored `GLOBAL.env` as data. Never echo its values or
load the file as shell code. This initialization did not require SSH or sudo.

Before installation, document selected versions/digests, least-privilege USB
access, TLS/login/network integration, persistent paths, health checks, startup,
clean shutdown and rollback. Later record unplug/replug, bounded load, WAN-loss,
backup/restore and boot recovery evidence. Avoid an unconditional privileged
container or broad host changes before assessing the actual device requirements.
