# Focused validation

After `uv sync --frozen --python 3.14`, run `make test` for API/authentication,
all thirteen routes, preset isolation/validation, persistence, unavailable radio,
stale USB observations and WebSocket checks. These tests use temporary databases
and synthetic metadata; they do not contact BOATPI5 or open the dongle.

`make test-waterfall` and `make test-gain` are offline page checks in Chromium,
Firefox and WebKit; install the browsers first with
`uv run playwright install chromium firefox webkit`. The waterfall check loads
the panel with fixture snapshots. The gain check serves the real website on a
loopback port with a temporary database, feeds it receiver observations made by
the real engine and DSP from a modelled front end, and records commands instead
of sending them to a receiver. It also covers the FM de-emphasis setting and the
Aircraft Record panel. `--output DIR` saves screenshots. Neither contacts
BOATPI5, opens USB or proves reception. See the
[gain record](../docs/testing/2026-12-09-gain-measurement.md).

For an explicitly selected running deployment, install Playwright's browsers
with `uv run playwright install chromium firefox webkit`, then run:

```sh
.venv/bin/python tests/browser_smoke.py --credentials-file local/access/login.json \
  --output local/validation/foundation-browsers --self-signed --audio
```

The ignored JSON file contains `origin`, `username` and `password`; never supply
passwords as CLI arguments. Run it after each deployment. It was brought up to
date on 2026-12-09 for the three implemented voice pages and extended on
2026-12-12 for NAVTEX/fax direct/keyboard/history navigation and disabled controls.
The thirteen-route runner targets source or a release containing these additions;
use the earlier release runner for the eleven-page deployed site. This runner signs in, visits all thirteen pages at
1440 and 390 pixel widths, plus the new pages at 768/1024 pixels, creates/removes a named temporary preset, verifies
fine-frequency/mode selection, blocks non-origin asset requests and optionally
checks decoded audio playback across navigation. It stores screenshots and a
result summary locally. It does not change receiver state or account preferences.
Use a normal certificate without `--self-signed` when trusted; that flag is only
an explicit browser test exception, not an automated HTTP verification policy.

Playwright WebKit is not a physical Safari/iPhone test. Verify warning bypass,
audible output, background/resume and actual device ergonomics with the owner.
See [the dated evidence](../docs/testing/2026-12-06-foundation.md) for results.
