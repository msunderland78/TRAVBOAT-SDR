# Application services

`api/sdrapp` is the Python 3.14 FastAPI/Jinja application: local authentication,
SQLite migrations, preferences/presets, capability/state contracts, templates,
WebSocket snapshots and synthetic/live audio. It has no USB access. A protected
Unix socket carries validated commands/PCM to the receiver; one FFmpeg encoder
shares live MP3 with up to four authenticated listeners.

`radio/sdr_radio` owns the exact USB receiver, live identity/status, bounded NFM
acquisition/DSP, scan/seek and task arbitration. `measure.py` holds the level
averages, converter holds and gain-measurement arithmetic
([ADR 0007](../docs/decisions/0007-converter-headroom-and-gain-measurement.md)).
`dsp.Squelch` is the noise-referenced gate ([operations](../docs/operations/squelch.md)).
It has no network. `jobs/` remains
a future offline worker. Read [VHF operations](../docs/operations/vhf.md) and
[ADR 0004](../docs/decisions/0004-vhf-acquisition-and-audio.md).

NAVTEX and Weather Fax are registered as planned modules with unavailable runtime
state. Their source pages require no receiver adapter or decoder; API commands
remain rejected even when the voice socket is configured. See the
[format research](../docs/research/navtex-and-weather-fax.md).
