# NAVTEX and HF Weather Fax placeholders — 2026-12-12

Scope: owner-requested documentation and two temporary website pages. The owner
confirmed NAVTEX spelling and deferred actual radio configuration. Source now has
thirteen destinations; BOATPI5's eleven-page `recording-20261212` deployment is
unchanged and was not contacted.

Later the same day, the owner requested deployment; see the
[website release record](2026-12-12-marine-pages-deployment.md). The source-only
observations below describe the earlier checkpoint.

## Implemented

- `/navtex`: maritime-text explanation, reference-only service frequencies,
  pending receiver/decoder, disabled Start/Stop and an empty message inbox.
- `/weather-fax`: HF chart explanation, pending receiver/decoder, disabled
  capture/Stop and an empty chart gallery. No sample charts or received messages.
- Both appear in navigation, Home cards, capabilities and start-page preferences.
  The desktop grid has thirteen columns, seven below 1400 px, and retains the
  existing scrolling touch/keyboard navigation below 980 px.
- Module implementation remains `planned`, runtime `not_configured`; neither
  joins the live voice module allowlist. No tuning default, station pack, decoder,
  dependency, database migration, Compose, NGINX or radio/DSP change.
- Child requirements/plans and parent scope/registry/integration now include the
  two modules. Original eleven page obligations in README/AGENTS were compared
  against Git HEAD and are byte-for-byte unchanged. Historical observations and
  the original picture inventory remain intact. AGENTS is 24,455 bytes, below
  24,576; redundant summaries were shortened to make room for the new obligations.

## Executed workstation checks

| Check | Observed result |
| --- | --- |
| `make test` | Lint passes; 87 tests pass in 13.62 s. Existing Starlette/httpx deprecation warning remains. |
| Placeholder command boundary | Crafted tune/scan/capture/decode/stop/record/settings requests for both modules return 501 even with a configured voice socket; mock receiver gets no command. |
| Routes and account state | All thirteen full/fragment routes load; existing auth/unavailable-radio checks pass; both new preferred start pages survive reopening the database. |
| Browser smoke | Chromium 159.0.8154.6, Firefox 159.0 and WebKit 27.2 pass on an isolated loopback app with temporary database and test-only account, no receiver socket or USB. |
| Navigation/layout | All thirteen routes at 1440/390 px; new pages also at 768/1024 px. Direct loading, keyboard activation, back/forward and disabled controls pass, with no page-wide horizontal overflow. |
| Regression/offline | Existing preset save/reload/delete, search and HF selection checks pass. Non-origin requests blocked; shared audio element remains present; no JavaScript errors and zero receiver-command requests. |
| Visual review | Inspected desktop NAVTEX and phone Weather Fax screenshots. Replaced an awkward 12-plus-1 tile wrap with a thirteen-column desktop layout; repeated the complete browser check after this CSS change. |

Child `make check` and `git diff --check` pass (22 reference hashes verified).
Parent `make check` passes (six project entries, four JSON files, 14 tests); its
whitespace check also passes. These checks do not prove hardware performance.

Command used for the browser run:

```sh
.venv/bin/python tests/browser_smoke.py \
  --credentials-file local/validation/navtex-weather-fax/credentials.json \
  --output local/validation/navtex-weather-fax
```

Ignored `local/validation/navtex-weather-fax/` holds screenshots and results. The
temporary preview/account is removed at closeout. No actual credentials or RF
recordings are involved. The updated runner requires the thirteen-route source;
use the deployed release's runner when checking the older eleven-page site.

## Limits and next work

No deployment, Pi access, reception, USB claim, MF/HF configuration, antenna
change, recording, decoder execution, reboot or service/timer mutation occurred.
No audible playback, physical Safari/iOS/TV, TLS bypass or ARM64 image validation
was attempted. Compose/NGINX and dependency locks are unchanged; Docker is not
available on this workstation. Gain/waterfall behavior was not changed, so their
dedicated suites were not rerun.

The [research note](../research/navtex-and-weather-fax.md) records sources and
format distinctions, including V3 uncertainty at 490/518 kHz and assigned RF
versus USB dial frequency for fax. Later owner-selected work needs decoder and
station selection, replay fixtures, MF/HF path/antenna evidence, storage limits
and bounded live acceptance under module cards 12–13. A separate deployment
request is needed to put these placeholders on BOATPI5.
