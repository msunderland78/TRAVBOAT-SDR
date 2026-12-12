# Deployment of `recording-20261212` — 2026-12-12

Release `recording-20261212`, API/radio **0.10.0**, child commit `6076353`,
deployed on BOATPI5 by Claude after the owner approved it on 2026-12-12. It adds
[explicit channel recordings](2026-12-12-recording.md) on Aircraft Voice, the
first step of upgrade item 3. Everything from `voice-upgrade-20261209` is
unchanged.

**No receiver command was sent and nothing was recorded.** The receiver was idle
before the deployment (its listening timer had ended) and was left idle.

## What was done on BOATPI5

1. Read-only inspection: receiver idle, all five containers healthy, previous
   release `voice-upgrade-20261209`, 0.9.0.
2. A release directory was created from `git archive` of the pushed commit; the
   copy was verified by checksum. `deployment/` and `config/bands` are identical
   to the previous release. Three example files under `config/` that earlier
   releases did not carry were removed from the copy.
3. Both images were built natively on ARM64 and smoke-tested in throwaway
   containers with the real limits, without USB or network:
   `travboat/sdr-api:recording-20261212` and `travboat/sdr-radio:recording-20261212`.
4. An online SQLite backup was taken to the protected backup directory
   (`before-recording-…`, mode 0600, integrity check ok).
5. The receiver resolver timer was stopped. The live selectors were copied to
   `runtime.env.before-recording` and `service.env.before-recording`. The new
   selection was validated with `docker compose config` before it was installed,
   mode 0600.
6. Only the API container was recreated through Compose. The radio container
   was recreated by removing the device signature and running the resolver
   service. The timer was started again.
7. `RELEASE.json` in the release directory records the child and parent commits
   and both image IDs.

## Checks after the switch

| Check | Result |
| --- | --- |
| API and radio containers | New, healthy, 0 restarts, running the image IDs in `RELEASE.json` |
| Gateway and both navigation containers | Same container IDs and creation times as before the switch |
| `sdr.service`, resolver timer, host-status timer, `navigation.service` | Active |
| Receiver status | Idle, 0.10.0, "Receiver open and ready"; R820T/R820T2 family, 29 gain steps; saved calibration 0 ppm; bias tee locked off; de-emphasis off; no recording; recording storage 0 saved of 512 MB; resolver ready |
| Radio container limits | No network, read-only root, all capabilities dropped, 1.5 CPU, 256 MiB, one device |
| Idle resource use | Radio 0.4 % CPU and 69 MiB; API 0.1 % and 72 MiB |
| Radio state directory | No `recordings/` directory exists until the first recording is requested |

Browser checks from the workstation against the deployed site, using the
owner-approved self-signed exception:

- **`tests/browser_smoke.py`**, all eleven pages in Chromium 159, Firefox 159 and
  WebKit 27.2: pass, no script errors. It creates and removes one temporary
  preset and sends no receiver command.
- **Aircraft Voice, read-only**, same three engines: the Record panel is present
  with both buttons disabled and the reason "Start reception on one aircraft
  frequency first."; the list reads "No recordings saved."; no overflow at
  390 px; the panel is absent from Marine VHF and Marine Weather; no receiver
  command was sent.

One display fault was found: with nothing saved the storage line read "1 kB of
512.0 MB used" instead of zero. It is corrected in source after this release
and was subsequently deployed in
[`marine-pages-20261212`](2026-12-12-marine-pages-deployment.md).

Screenshots and the result summary are in ignored
`local/validation/recording-20261212/`.

## Cost measured on BOATPI5

Throwaway containers of the old and new radio images, with the real limits and
without USB or network, processed synthetic noise (best of five passes over 64
blocks):

| Image | AM, per 21.3 ms block | NFM, per block |
| --- | --- | --- |
| 0.9.0 | 12.3 ms | 8.1 ms |
| 0.10.0 | 12.7 ms | 8.3 ms |

In the new image, with a tmpfs standing in for storage: holding the look-back
added under 0.1 ms a block; writing 30 seconds of look-back at the start of a
recording took 17 ms; the worst single block write was 0.3 ms; finishing took
4 ms. A 35-second recording was 13.4 MB with a 48 kB record and a matching
checksum. The test process peaked at 135 MiB including its own test data.
Timing on the NVMe storage, and CPU while really listening, were not measured.

## Rollback

Not exercised. Stop reception, stop `sdr-receiver-reconcile.timer`, restore the
two `.before-recording` selectors over the live ones (mode 0600), recreate only
`api` with the `voice-upgrade-20261209` Compose files, remove only
`receiver-device.signature`, run the resolver service and start the timer. The
previous images and release directory are retained. This release changes no
database schema. Recordings already saved stay in the radio state directory;
0.9.0 ignores them.

## Not tested

- Any recording of a real signal, and replay of one.
- CPU, memory and queue drops while listening with the look-back held.
- Boot with the new selection. At the next start of `sdr.service` the gateway
  is expected to be recreated once, because the path of its unchanged
  configuration file changes.
- Physical Safari, iPhone, iPad and TV browsers.

## Observations, not acted on

- Before this deployment every container showed about two hours of uptime while
  the host had been up five days, and the gateway had been created at 14:33 EST
  the same day. Docker's containers were therefore restarted around then and
  `sdr.service` recreated the gateway, as the previous record expected. The
  cause was not investigated.
- `navigation-smb.service` is still failed, as on 2026-12-09. Not touched.
- The empty temporary file from 6 December is still in the radio state
  directory.
