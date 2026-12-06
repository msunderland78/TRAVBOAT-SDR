# Live Home status — operations and evidence

Current selection is now [VHF](vhf.md); this document retains the earlier
milestone and still-applicable host/account boundaries.

Installed 2026-12-06 after the owner selected Home status before Marine VHF.
This supersedes the foundation's metadata-only/no-receiver state. Read
[ADR 0003](../decisions/0003-receiver-status-service.md) and the earlier
[foundation runbook](foundation.md) for unchanged HTTPS/login/database policy.

## What Home now reports

The selected device opens successfully in the dedicated receiver container. Its
USB descriptors identify Realtek / RTL2838UHIDIR. The driver reports the R820T
family, which does not distinguish R820T from R820T2; the UI labels that family
explicitly. The V3 model remains owner-supplied. The actual serial is shown only
in the authenticated UI and private operational evidence.

Actual queries return 29 tuner gain steps from 0.0 to 49.6 dB and RTL/tuner clocks
of 28.8 MHz. USB negotiates 480 Mbit/s; this is link speed, not measured IQ
throughput. Sampling configuration is Quadrature and correction is 0 ppm;
frequency correction has not been calibrated. Frequency and sample rate are
unset, acquisition is idle and sample loss is unmeasured. The bias tee is
commanded/locked off in software; antenna-port voltage is not physically measured.

Home also shows driver/backend/application versions, device open count, service
uptime/heartbeat age and actual BOATPI5 uptime, architecture/kernel, memory,
load averages and CPU thermal-zone reading. Refresh is read-only. Installed
software details do not install updates. The separately labeled reception
survey remains unimplemented; no antenna score or RF level is fabricated.

## Selected release and boundaries

| Item | Selected state |
| --- | --- |
| Source release | `/srv/travboat-sdr/releases/home-status-20261206` |
| API image | `travboat/sdr-api:home-status-20261206` / `sha256:3a2395ed7ddd0cfd404b390899183ac9093eafe546c48d7947ba9c4db7059637` |
| Receiver image | `travboat/sdr-radio:status-20261206` / `sha256:70a03a227d5c94a645db0d0ecca28492938148a1c8e624c9e44557c6b8e62117` |
| Website/backend versions | 0.2.0 / 0.2.0 |
| Driver | Blog commit `67d4a4ed54e964be128a69c05bf95625a16c52d2`, local bias-tee-off patch |
| Driver archive SHA256 | `dd9d8e8ca28725b7466fc267e3ff4b2b40fbb38a0fb33ffbcf81a72fe79876b9` |
| Receiver state | `/var/lib/travboat-sdr/radio-state/status.json`; UID 10002 writer, API read-only |
| Access observation | `/var/lib/travboat-sdr/host-info/receiver-access.json`; parent writer |
| Private selector/mapping | `/etc/travboat/sdr/receiver-selector.json`, `receiver-device.json`, `receiver-device.signature` |
| Host rules/service | exact serial udev rule; `sdr-receiver-reconcile.service` and enabled five-second timer |

`deployment/compose.receiver.yaml` adds the receiver profile. The parent resolver
combines base Compose, private binding override, receiver Compose and generated
device override. No `/dev/bus/usb` directory-wide mount, privileged mode, host
network or Docker socket is passed to the receiver. It has no network at all.
Resource limits are 0.5 CPU, 128 MiB and 32 PIDs, with bounded logs. The app and
gateway remain isolated from USB. A separate Realtek CDC ACM device was found
and its drivers/permissions were not changed.

The resolver reads the protected serial selector, requires exactly one match,
sets that node to root:`travboat-sdr` mode 0660, and detaches only the selected
DVB interface. `usbfs` indicates a userspace claim and is preserved. Another
kernel owner is reported rather than detached. A changed device node recreates
only `travboat-sdr-radio-1`; no browser action controls this host helper. When
the selected device is absent/ambiguous the receiver is stopped, while the website
continues. Its healthcheck measures supervisor freshness, not RF success.

For a deliberate receiver upgrade, build a versioned image, update the protected
runtime selector, then run the resolver's scoped Compose command with `up -d
--no-deps --no-build --pull never --force-recreate radio`. Alternatively remove
only `receiver-device.signature` and run the resolver service. The next timer
pass resolves/recreates it. Do not overwrite an image tag as an unattended update.
Startup performs no builds or pulls. Stopping `sdr.service` alone stops the web
services; the receiver has its own host timer and restart policy.

## Stop and rollback

To release the dongle deliberately, stop `sdr-receiver-reconcile.timer` and then
`docker stop --time 10 travboat-sdr-radio-1` using authorized sudo. The order
prevents the timer from recreating it. Keep API/gateway running if status-only
access is wanted. Restart the timer to recover the selected receiver.

To return to DVB, stop receiver/timer first, remove only the installed
`99-travboat-sdr.rules`, reload udev rules, and restore the recorded original node
owner/mode (root:root, 0664). Bind only the inventoried interface to
`/sys/bus/usb/drivers/dvb_usb_rtl28xxu/bind` after verifying it has no active
owner. The before-inventory with exact interface/node is private; never guess
a currently changed USB path. No module was removed or globally blacklisted.

The previous foundation release/image and protected `runtime.env.before-home-status`
and `service.env.before-home-status` are retained. For a web rollback, stop the
receiver/timer, restore those selectors and use the original Compose configuration
to recreate only API/gateway. SQLite schema, credentials, HTTPS leaf, source policy
and user state were not changed by this milestone. An online database backup was
taken before the release change. Full rollback/boot/physical hotplug acceptance
is still open; the paths above describe the controlled recovery procedure.

## Validation actually performed

- Fourteen focused tests pass: the ten existing API tests plus receiver single-
  open/no-acquisition, busy/permission/loss/retry, stale/invalid/disconnected
  observations and read-only status refresh tests. Parent has eight passing tests,
  including exact selector/ambiguity and host-unit conversions. Lint, JavaScript
  syntax, source/reference checks and Compose/NGINX validation pass.
- Actual ARM64 builds and non-root exact-node access pass. The driver is loaded
  from the intended absolute path. No host-wide SDR package was installed.
- Home live readings, software details and 390-pixel/desktop layouts pass in
  Chromium 159.0.8154.6, Firefox 159.0 and WebKit 27.2. Refresh leaves device
  opens at one. This is engine automation, not every physical browser/device.
- A competing actual process received USB busy and could not claim the dongle.
  No acquisition was started by that check.
- A controlled receiver-container pause produced API stale state and cleared
  identity; another website page remained accessible. Unpause recovered idle
  without reopening the handle. The host timer was stopped/restored around this
  bounded test. This is process suspension/recovery, not physical USB hotplug.
- Chromium network loss made Home mark status stale and hide identity. Restoring
  the browser connection recovered live idle state without a USB reopen. A
  focused check also confirms navigating away/back cannot reset cached observation
  age or make stale identity appear live; a fresh update restores it.
- All five app/navigation containers are healthy. Navigation retains its original
  container IDs and zero restarts; navigation/web/native socket/SMB remain active.
  No navigation image, service, certificate, networking or feed was changed.
- A short idle snapshot measured receiver ~11 MiB/128 MiB and 0.00% CPU, API
  ~75 MiB and 0.11% CPU, gateway ~3 MiB; host CPU thermal zone was 56.2 °C.
  This is not a sustained acquisition/thermal test.

The first resolver revision incorrectly treated `usbfs` as an unexpected driver;
the observed live ownership identified that error and the resolver now preserves
it. A test initially read hidden details with `innerText`; opening the software
panel fixed the test. Neither issue required changing receiver settings.

Private evidence/screenshots live under `local/validation/home-status/`. Source
serial/address values and keys remain excluded from Git. Real sample throughput,
sample loss, antenna/coverage, physical reconnect, restart/boot recovery, DC
voltage, reception surveys and Marine VHF audio are **not** accepted by these
status checks. The owner selected Home before Marine VHF; no voice implementation
or RF survey was started in this milestone.
