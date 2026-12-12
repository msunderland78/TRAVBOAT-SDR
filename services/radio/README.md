# Receiver and voice service

`sdr_radio.live` holds one exact serial-selected USB receiver using the pinned,
locally patched RTL-SDR Blog library. It publishes live identity/status and serves
bounded control/PCM over a group-restricted Unix socket. Page requests never open
USB. Driver bias power stays off without EEPROM writes. The original archive,
patch and licenses remain in the image.

NFM uses asynchronous 1.536 Msample/s IQ, native NumPy/SciPy filtering/decimation,
24 kHz mono PCM, relative FFT/noise estimates and bounded scan/seek tasks. Radio
starts idle; API heartbeat loss or service recovery ends acquisition. Only this
non-root, networkless container gets the resolved USB node. The parent owns
permissions/DVB detach, IPC directory and exact-device reconciliation.

Read [ADR 0004](../../docs/decisions/0004-vhf-acquisition-and-audio.md),
[operations](../../docs/operations/vhf.md) and
[validation](../../docs/testing/2026-12-06-vhf.md). Other modes/decoders, full-band
surveys and decoder recordings remain future adapters; voice/coverage acceptance is open.

From 0.10.0, `record.py` keeps explicit, bounded channel recordings for offline
audio comparison on Aircraft Voice. See
[recording operations](../../docs/operations/recording.md).

Aircraft Voice now uses an AM envelope detector and 12 kHz nominal RF passband
through the same bounded IQ/PCM path; marine/weather retain NFM. Mode follows
the authenticated task, and filter/audio epochs reset on every retune. See
[ADR 0005](../../docs/decisions/0005-aircraft-am.md).
