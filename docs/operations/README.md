# Operations records

The [foundation runbook](foundation.md) records the deployed HTTPS website,
credentials policy, parent/child ownership, paths, limits, startup, backups and
certificate replacement. The earlier [planning observation](2026-12-06-planning-observation.md)
is historical read-only evidence; its free-port/no-runtime state is superseded.

Use keyed SSH with verified host keys and explicitly authorized sudo. Parse
only needed GLOBAL.env keys as data. Keep private addresses, device identifiers,
credentials and raw evidence in ignored local storage. The default DVB driver
is still bound; no RF acquisition or device permission change has been made.

See the [operations workbook](../planning/validation-and-operations.md) for the
remaining USB, storage, upgrade, boot and physical-browser gates. No unattended
scan, soak, reboot or backup schedule is enabled by these documents.
