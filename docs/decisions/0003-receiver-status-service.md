# ADR 0003 — Dedicated receiver owner and live Home status

- Date: 2026-12-06
- Status: Accepted for hardware identity/readiness; acquisition and RF surveys pending

The owner selected a working Home status page before Marine VHF. Add the third
Compose service, `radio`, while retaining the working gateway/API and all eleven
routes. Home must distinguish USB presence from an opened receiver and from
actual acquisition. Page navigation and Refresh must not open or retune USB.

Build the RTL-SDR Blog driver at commit
`67d4a4ed54e964be128a69c05bf95625a16c52d2` from a checksum-verified source archive.
The manufacturer recommends its fork for the V3. The inspected source enables
bias power when its EEPROM flag requests it, including during open. Apply the
small recorded `deployment/patch-rtlsdr.py` change to suppress that automatic
enable and lock bias GPIO zero off; do not alter EEPROM. Keep the original
archive, patch, README and GPL text inside the image. The Python service loads
the absolute `/opt/rtlsdr/lib/librtlsdr.so.0` path. These are intentional
modifications, not an unmodified upstream build.
[Manufacturer guide](https://www.rtl-sdr.com/rtl-sdr-blog-v-3-dongles-user-guide/),
[pinned driver](https://github.com/rtlsdrblog/rtl-sdr-blog/blob/67d4a4ed54e964be128a69c05bf95625a16c52d2/src/librtlsdr.c).

Use a Python 3.14 supervisor with explicit ctypes signatures. Open one exact
serial-selected device once, query its USB/tuner/gain/clock/settings information,
hold exclusive ownership and read its identity heartbeat every two seconds.
No tuning/sample/test-mode/acquisition commands are implemented in this stage.
Failures clear identity, report absent/busy/permission/error and retry after ten
seconds. Sample loss remains unknown, rather than reported as zero.

The receiver container is non-root UID/GID 10002, has no network, has a read-only
root and no capabilities, and receives only one exact USB character node with
rw permission plus its device group. It writes atomic status observations to
a dedicated directory; the API mounts that directory read-only. This avoids a
control endpoint in the status-only stage. The API and gateway still have no
USB or Docker socket. The future command/acquisition protocol remains separate.

The parent owns exact-identity udev permissions and a five-second host resolver
that detaches only `dvb_usb_rtl28xxu` on the selected device, maps its current
USB node and recreates only the receiver when that mapping changes or the
service fails. It preserves `usbfs` userspace claims and never detaches an
unknown kernel driver. There is no global module blacklist or broad USB mount.
Multiple matching devices are an error requiring resolution, not a selection
of the first device. Parent ADR 0011 records startup/rollback responsibilities.

Backend observations older than twelve seconds lose their live identity in the
API. A browser independently ages its last received state so loss of the website
connection cannot leave a green, apparently live receiver indefinitely. Host
metadata has a separate ninety-second gate and cannot prove reception.

Live identity, refresh invariance, busy ownership, stale/recovery and responsive
UI checks pass on BOATPI5. Physical disconnect/re-enumeration, acquisition, DSP,
gain calibration, antenna coverage and reception surveys remain unaccepted.
See [operations and evidence](../operations/home-status.md).
