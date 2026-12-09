# Operations records

Source 0.7.0, **not deployed**: [converter headroom and gain measurement](gain.md).
Source 0.8.0, **not deployed**: [squelch](squelch.md).
Source 0.9.0, **not deployed**: [FM de-emphasis](deemphasis.md).

Current Aircraft milestone: [Aircraft operations](aircraft.md).

Current Weather milestone: [Weather operations](weather.md).

The [foundation runbook](foundation.md) records the deployed HTTPS website,
credentials policy, parent/child ownership, paths, limits, startup, backups and
certificate replacement. The earlier [planning observation](2026-12-06-planning-observation.md)
is historical read-only evidence; its free-port/no-runtime state is superseded.

Use keyed SSH with verified host keys and explicitly authorized sudo. Parse
only needed GLOBAL.env keys as data. Keep private addresses, device identifiers,
credentials and raw evidence in ignored local storage. [Home status](home-status.md) supersedes that foundation hardware state: the exact
DVB interface is released, narrow permissions and a dedicated idle receiver owner
are installed. Later VHF/Weather/Aircraft records above supersede the earlier
no-acquisition checkpoint. The [handoff](../handoff.md) records the current
owner-confirmed aviation listening and stop-for-today instruction.

See the [operations workbook](../planning/validation-and-operations.md) for the
remaining USB, storage, upgrade, boot and physical-browser gates. No unattended
scan, soak, reboot or backup schedule is enabled by these documents.
