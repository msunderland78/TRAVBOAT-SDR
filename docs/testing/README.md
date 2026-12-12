# Validation evidence

Current release: [website deployment `marine-pages-20261212`](2026-12-12-marine-pages-deployment.md),
API 0.10.1 with unchanged radio 0.10.0. Thirteen-route browser checks pass on BOATPI5;
NAVTEX/fax reception remains disabled.
[Source validation](2026-12-12-marine-bulletins.md) records the preceding offline work.

Previous release: [deployment of `recording-20261212`](2026-12-12-deployment.md),
API/radio 0.10.0, 2026-12-12. Deployed and checked idle; nothing recorded yet.
Its offline tests: [channel recordings](2026-12-12-recording.md).

Previous release: [deployment of `voice-upgrade-20261209`](2026-12-09-deployment.md),
API/radio 0.9.0. The owner has since used it on the air.

Latest records: [converter headroom and gain measurement](2026-12-09-gain-measurement.md),
source 0.7.0, [squelch detector](2026-12-09-squelch.md), source 0.8.0, and
[FM de-emphasis](2026-12-09-deemphasis.md), source 0.9.0.
Those three are workstation tests with synthetic signals only.

Current Aircraft milestone: [owner listening confirmation and closeout](2026-12-06-aircraft.md#owner-listening-confirmation-and-closeout).
Work is paused at the owner’s request; current settings and next-session boundaries
are in the [handoff](../handoff.md).

Current Weather milestone: [Weather validation](2026-12-06-weather.md).

The subsequent [Home hardware-status record](../operations/home-status.md) adds
actual USB identity/readiness, exclusive ownership and stale/recovery evidence.

The [2026-12-06 foundation record](2026-12-06-foundation.md) distinguishes actual
ARM64 deployment/API/browser/recovery evidence from remaining RF and physical-
device acceptance. `make check` verifies source structure, documentation links,
reference hashes, exclusions and shell syntax. `make test` runs focused API tests
and lint. The explicit browser runner is documented in [tests](../../tests/README.md).

Keep private/raw evidence in ignored `local/`. Record failures and cleanup as
well as successful checks. A synthetic tone, a USB descriptor or a styled page
is not proof of reception. Follow the [validation workbook](../planning/validation-and-operations.md)
and selected [module card](../planning/module-workbook.md) for further gates.
