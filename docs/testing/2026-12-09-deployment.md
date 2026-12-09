# Deployment of `voice-upgrade-20261209` — 2026-12-09

Release `voice-upgrade-20261209`, API/radio **0.9.0**, child commit `2051ba6`,
deployed on BOATPI5 by Claude after the owner approved it on 2026-12-09. It
carries upgrade items 1, 2 and 4: the
[converter readout and gain measurement](2026-12-09-gain-measurement.md), the
[new squelch detector](2026-12-09-squelch.md) and the
[FM de-emphasis setting](2026-12-09-deemphasis.md).

**No receiver command was sent.** The receiver was idle before the deployment
and was left idle. Nothing on this release has been measured on a real signal or
heard by anyone; those checks are owed with the owner present.

## What was done on BOATPI5

1. Read-only inspection: receiver idle (stopped by the operator earlier), all
   five containers healthy, previous release `calibration-20261206`, 0.6.0.
2. A release directory was created from `git archive` of the pushed commit; the
   copy was verified by checksum. A hash over its 44 runtime files equals the
   same hash computed from the commit. `deployment/` and `config/bands` are
   identical to the previous release.
3. Both images were built natively on ARM64 from the release root and
   smoke-tested in throwaway containers without USB or network:
   `travboat/sdr-api:voice-upgrade-20261209` and
   `travboat/sdr-radio:voice-upgrade-20261209`.
4. An online SQLite backup was taken to the protected backup directory
   (`before-voice-upgrade-…`, mode 0600, integrity check ok).
5. The receiver resolver timer was stopped. The live selectors were copied to
   `runtime.env.before-voice-upgrade` and `service.env.before-voice-upgrade`. The
   new selection was validated with `docker compose config` before it was
   installed, mode 0600.
6. Only the API container was recreated through Compose. The radio container
   was recreated by removing the device signature and running the resolver
   service. The timer was started again.
7. `RELEASE.json` in the release directory records the child and parent commits
   and both image IDs.

## Checks after the switch

| Check | Result |
| --- | --- |
| API and radio containers | New, healthy, 0 restarts, running the image IDs in `RELEASE.json` |
| Gateway and both navigation containers | Same container IDs and start times as before; 0 restarts |
| `sdr.service`, host-status timer, resolver timer, `navigation.service` | Active |
| Receiver status | Idle, 0.9.0, "Receiver open and ready"; R820T/R820T2 family, 29 gain steps; saved calibration 0 ppm inherited; bias tee locked off; de-emphasis off; no gain measurement; resolver ready |
| Radio container limits | No network, read-only root, all capabilities dropped, 1.5 CPU, 256 MiB, one device |
| Through the gateway, TLS verified against the installed certificate | `/healthz` reports 0.9.0; `/login` and the new `gain.js` are served |
| Idle resource use | Radio 0.3 % CPU and 68 MiB; API 0.5 % and 74 MiB |

Browser checks from the workstation against the deployed site, using the
owner-approved self-signed exception:

- **Voice pages, read-only** (Chromium 159, Firefox 159, WebKit 27.2): the three
  pages show the converter tiles (blank at idle), the gain panel with its button
  disabled and the reason, the squelch help text and 30 gain choices. FM
  de-emphasis is offered on Marine VHF and Marine Weather, reads Off, and is
  absent on Aircraft Voice. No overflow at 390 px, no script errors, and no
  receiver command was sent. WebKit's first attempt failed with a network error
  before any page loaded and passed when repeated.
- **`tests/browser_smoke.py`**, all eleven pages in the same three engines:
  pass. The runner needed two corrections first. It predated the Weather and
  Aircraft pages and expected "Under construction" there, and it could read the
  Home page before it was drawn. It creates and removes one temporary preset and
  sends no receiver command.

Screenshots and the result summary are in ignored
`local/validation/voice-upgrade-20261209/`.

## DSP cost measured on BOATPI5

Throwaway containers of the old and new radio images, with the real limits and
without USB or network, processed synthetic noise (best of five passes over 64
blocks):

| Image | AM, per 21.3 ms block | NFM, per block |
| --- | --- | --- |
| 0.6.0 | 11.4 ms (54 % of one core) | 7.3 ms (34 %) |
| 0.9.0 | 13.0 ms (61 %) | 8.9 ms (42 %) |

The new code costs about 1.6 ms a block here, more than on the workstation.
Profiling attributes about 0.65 ms to the sixteen spectra and 0.13 ms to the
converter readings; the rest was not isolated. The channel filter remains the
main cost, which upgrade item 5 addresses. Processing stays inside real time
with margin, but CPU use and dropped samples **while listening** have not been
observed on this release.

In the same runs the old image opened a 3 dB squelch gate on 15 of 320 noise
blocks and the new image on none.

## Rollback

Not exercised. Stop reception, stop `sdr-receiver-reconcile.timer`, restore the
two `.before-voice-upgrade` selectors over the live ones (mode 0600), recreate
only `api` with the previous release's Compose files, remove only
`receiver-device.signature`, run the resolver service and start the timer. The
`calibration-20261206` images and release directory are retained. This release
changes no database schema and stores no new file; gain results and the
de-emphasis choice live in memory only.

## Not tested

- Any reception: a gain measurement on air (step timing, restart time, the size
  of the status file with a result on the device), the squelch on real noise and
  traffic, de-emphasis by ear.
- CPU use and queue drops while listening.
- Boot with the new selection. At the next boot `sdr.service` runs Compose from
  the new release directory and will recreate the gateway once, because the path
  of its unchanged configuration file changes. Earlier releases behaved the
  same way.
- Physical Safari, iPhone, iPad and TV browsers.

## Unrelated observation

`navigation-smb.service`, the parent-owned file share for navigation, was found
in a failed state (`start-limit-hit`) since 06:37 EST on 2026-12-09, about twelve
hours before this deployment. It was not touched. It is recorded in the parent
handoff for the owner.
