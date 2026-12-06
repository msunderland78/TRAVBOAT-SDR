# Configuration

`sdr.env.example` records proposed setting names and safe placeholders. Nothing
loads it yet. Confirm the configuration contract with the selected backend.
Real overrides belong in ignored `local/` or `*.env` files. Commit reviewed band
plans/presets here later, with region, authoritative source and revision date.

Do not copy entire `GLOBAL.env` files. Device serial, host binding, TLS paths,
identity/access policy, driver/sample settings and retention remain to be selected
or inventoried. Port 9443 is an owner requirement, not a running listener.
