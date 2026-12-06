# Focused validation

After `uv sync --frozen --python 3.14`, run `make test` for API/authentication,
all eleven routes, preset isolation/validation, persistence, unavailable radio,
stale USB observations and WebSocket checks. These tests use temporary databases
and synthetic metadata; they do not contact BOATPI5 or open the dongle.

For an explicitly selected running deployment, install Playwright's browsers
with `uv run playwright install chromium firefox webkit`, then run:

```sh
.venv/bin/python tests/browser_smoke.py --credentials-file local/access/login.json \
  --output local/validation/foundation-browsers --self-signed --audio
```

The ignored JSON file contains `origin`, `username` and `password`; never supply
passwords as CLI arguments. This runner signs in, visits all eleven pages at
1440 and 390 pixel widths, creates/removes a named temporary preset, verifies
fine-frequency/mode selection, blocks non-origin asset requests and optionally
checks decoded audio playback across navigation. It stores screenshots and a
result summary locally. It does not change receiver state or account preferences.
Use a normal certificate without `--self-signed` when trusted; that flag is only
an explicit browser test exception, not an automated HTTP verification policy.

Playwright WebKit is not a physical Safari/iPhone test. Verify warning bypass,
audible output, background/resume and actual device ergonomics with the owner.
See [the dated evidence](../docs/testing/2026-12-06-foundation.md) for results.
