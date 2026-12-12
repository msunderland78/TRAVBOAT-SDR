# Operations records

## Current release and rollback

BOATPI5 runs **`recording-20261212`, API/radio 0.10.0**, deployed 2026-12-12:
`/srv/travboat-sdr/releases/recording-20261212`, with API and radio images
tagged the same. It adds explicit [channel recordings](recording.md) on Aircraft
Voice; see its [deployment record](../testing/2026-12-12-deployment.md). Nothing
has been recorded yet. Rollback to `voice-upgrade-20261209` (0.9.0), not
exercised: the same steps as below with the `.before-recording` selectors.

Source additionally has NAVTEX and Weather Fax placeholders (thirteen pages),
not deployed. No radio configuration, decoder or host change accompanied them.
See [placeholder validation](../testing/2026-12-12-marine-bulletins.md). The release
and rollback instructions here still describe the existing eleven-page deployment.

The release before it, `voice-upgrade-20261209`, API/radio 0.9.0, deployed
2026-12-09, added the
[converter headroom readout and gain measurement](gain.md), the new
[squelch detector](squelch.md) and the [FM de-emphasis setting](deemphasis.md).
See the [deployment record](../testing/2026-12-09-deployment.md) for what was
checked. The owner has since used it on the air; see the [handoff](../handoff.md).

Rollback further, to `calibration-20261206` (API/radio 0.6.0), not exercised: stop
reception; stop `sdr-receiver-reconcile.timer`; restore the protected
`/etc/travboat/sdr/{runtime.env,service.env}.before-voice-upgrade` over the live
selectors, mode 0600; recreate only `api` with the previous release's Compose
files; remove only `receiver-device.signature` and run the resolver service;
start the timer. The previous images and release directory are retained, and an
online database backup `before-voice-upgrade-…` was taken, although this release
changes no schema and stores no new file. After a rollback the old squelch
advice applies again: 6 or higher, or 0.

To deploy a later release follow the numbered steps in the deployment record:
new release directory from the pushed commit, native image builds, backup,
resolver timer paused, selectors kept with a `.before-<name>` suffix, API
recreated alone, radio recreated through the resolver.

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
