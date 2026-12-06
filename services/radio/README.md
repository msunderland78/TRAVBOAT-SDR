# Receiver status service

`sdr_radio` opens and holds the exact serial-selected USB receiver using a pinned,
locally patched RTL-SDR Blog library. It publishes cached hardware identity and
readiness every two seconds without tuning or acquiring samples. Errors clear
identity and retry after ten seconds. The API reads the observation directory;
page requests never touch USB. Driver bias power is locked off without EEPROM
changes. The original archive, patch and licenses are retained in the image.

Only this non-root, networkless container gets the resolved USB node. The parent
owns permissions/DVB detach and exact-device reconciliation. See
[ADR 0003](../../docs/decisions/0003-receiver-status-service.md) and
[operations/evidence](../../docs/operations/home-status.md). No acquisition,
survey, DSP, audio or decoder command is implemented here yet.
