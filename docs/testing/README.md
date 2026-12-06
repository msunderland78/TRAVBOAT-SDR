# Validation evidence

`make check` validates the local scaffold, JSON, references, documentation links,
shell syntax and Git exclusions. It is not a comprehensive secret scan or a
radio/browser/deployment test. Record initialization results in the handoff.

Future dated records should include scope, source revision, selected runtime,
steps/expected result, observed result, failures, limitations and cleanup.
Keep private/raw evidence in ignored `local/`; distinguish simulated fixtures
from actual RF data. Test receiver contention and stop, invalid tuning input,
browser audio, USB loss, stale outputs and resource limits when implemented.
No runtime tests or hardware acceptance are currently claimed.

The [validation workbook](../planning/validation-and-operations.md) defines future
software/replay/browser/RF/operations gates and their evidence. Each
[module card](../planning/module-workbook.md) adds feature-specific checks.
These plans do not count as executed tests.
