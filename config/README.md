# Configuration

`runtime.env.example` documents the production Compose inputs; the parent owns
the real file outside this repository. `sdr.env.example` retains broader future
radio/deployment placeholders and is not loaded by the current runtime.

Only selected, explicit settings enter the containers. Credentials, private
binding addresses, TLS files and runtime state stay outside Git. Do not source,
print or copy GLOBAL.env wholesale. API settings are defined in
`services/api/sdrapp/config.py`; the public origin must exactly match the browser
entry. Current host paths/access behavior are in the
[foundation runbook](../docs/operations/foundation.md).

NAVTEX and HF Weather Fax have placeholder routes only. No station pack, RF
frequency, USB dial offset, sampling mode or decoder default is configured by
the 2026-12-12 page addition. Reference values in the
[research note](../docs/research/navtex-and-weather-fax.md) are not live settings.
