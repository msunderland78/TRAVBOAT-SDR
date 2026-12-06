# Read-only BOATPI5 observation — 2026-12-06

Purpose: inform the container/USB/9443 implementation plan without changing the
host or running navigation. Used the existing workstation SSH key with batch
mode and strict host-key verification. Parsed only the host/user connection keys
from ignored GLOBAL.env as data; no credentials were printed or copied here.

## Observed

| Item | Result |
| --- | --- |
| Architecture / OS | `aarch64`; Ubuntu 26.04, codename `resolute` from os-release |
| Memory | 16,347,008 KiB reported by `/proc/meminfo` |
| Root filesystem free space | Approximately 416.7 GiB at observation time; not a storage allocation |
| TCP 9443 | No listener at observation time |
| RTL USB descriptor | One device `0bda:2838`, product `RTL2838UHIDIR`; serial present but not published |
| USB interface driver | `dvb_usb_rtl28xxu` |
| USB device node access | root:root, mode 0664; current SSH user lacked read/write access |
| Recognized SDR process names | None found in the limited process-name check |
| Existing services | `navigation.service`, `navigation-web.service`, `navigation-smb.service` reported active |
| Docker inventory attempt | Passwordless `sudo -n docker ps` unavailable; no fresh container inventory obtained |

The descriptor does not independently prove Blog V3 branding/tuner, RF health,
antenna, sampling mode or bias-tee state. The owner supplies the V3 identity and
subsequently confirmed the dongle is **unused and available for SDR setup/testing**.
The DVB claim is consistent with automatic kernel binding, not evidence that
another person is using it. Driver release and scoped permissions are included
in the future hardware milestone; they were not changed during this observation.

No `rtl_test`, decoder, stream, USB claim, driver detach, package install, service
restart, certificate change or RF survey occurred. This was sysfs/process/listener/
system information only. Existing parent Docker/Compose version evidence remains
the earlier host inventory, not a new verification here. Unit active state is
not comprehensive navigation health or performance acceptance.

A probe used the nonexistent `navigation-native-vnc.service` name; its inactive
answer is excluded from conclusions. The parent uses `navigation-vnc.socket` /
`navigation-vnc.service`; native VNC was not newly validated by this probe.
No corrective change was needed or performed.

Sanitized machine-readable observations and downloaded planning metadata are
kept in ignored `local/research/2026-12-06/planning/`. Private addresses/usernames,
device serial and physical USB path are intentionally absent from this record.
See the [implementation plan](../implementation-plan.md) for the future steps
and [validation workbook](../planning/validation-and-operations.md) for evidence
still required. Navigation feeds and SDR exports remain disabled.
