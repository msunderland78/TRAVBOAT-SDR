# Application services

`api/sdrapp` is the implemented Python 3.14 FastAPI/Jinja application. It owns
local authentication, SQLite migrations, preferences/presets, module/state
contracts, page rendering, WebSocket snapshots and synthetic audio diagnostics.
It runs without USB hardware, decoders, marine feeds or WAN dependencies.

`radio/` now implements the dedicated idle receiver/identity service. It holds
one USB claim and publishes status without tuning/acquisition. `jobs/` remains
the future optional file-processing worker. Follow the [implementation plan](../docs/implementation-plan.md) and
[module workbook](../docs/planning/module-workbook.md) for selected live modules.
