# Operations records

## Current release and rollback

BOATPI5 runs **`marine-pages-20261212`, API 0.10.1/radio 0.10.0**, deployed
2026-12-12 from source `90e7100`. Release directory:
`/srv/travboat-sdr/releases/marine-pages-20261212`. API image is
`travboat/sdr-api:marine-pages-20261212`; radio remains
`travboat/sdr-radio:recording-20261212`. All thirteen pages are deployed, including
disabled NAVTEX/fax placeholders and the recording storage zero-display fix.
Only API was recreated; radio, gateway and navigation containers and timers stayed
running. No RF command was sent. See the
[deployment record](../testing/2026-12-12-marine-pages-deployment.md).

Immediate rollback, not exercised: while idle, hold the resolver lock, restore
`/etc/travboat/sdr/{runtime.env,service.env}.before-marine-pages` over the live
selectors (0600), then recreate only `api` with the old `recording-20261212`
Compose files using `up -d --no-deps --no-build --pull never --wait api`.
Leave the receiver signature, radio and timers alone; release the lock and verify
health/idle status. The deployment record gives the lock and Compose inputs.
No schema changed; retain current app data. A protected online SQLite backup and
the previous release/images are retained.

`recording-20261212`, API/radio 0.10.0, added explicit
[channel recordings](recording.md) on Aircraft Voice; see its
[deployment record](../testing/2026-12-12-deployment.md). Nothing has been recorded
yet. Its rollback to `voice-upgrade-20261209` (0.9.0), not exercised, uses the same
radio-changing steps below with `.before-recording` selectors.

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

For later releases, use a pushed source commit, native image build/checks, online
backup and retained selectors. API-only updates can hold the resolver lock and
replace only API. If radio changes, pause its resolver timer and recreate radio
through the resolver as described in the radio deployment records. Never restart
the receiver solely for a website change.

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
