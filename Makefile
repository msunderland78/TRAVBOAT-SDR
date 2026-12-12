PYTHON ?= python3

.PHONY: check test test-waterfall test-gain sync
check:
	$(PYTHON) scripts/check.py
	bash -n scripts/commit-ai.sh scripts/sync.sh
	git diff --check

test:
	.venv/bin/ruff check services/api services/radio/sdr_radio tests/test_foundation.py tests/test_receiver_status.py tests/test_vhf.py tests/test_vhf_api.py tests/test_gain_sweep.py tests/test_squelch.py tests/test_deemphasis.py tests/test_recording.py scripts/replay_recording.py tests/browser_smoke.py
	.venv/bin/pytest -q

test-waterfall:
	.venv/bin/ruff check tests/waterfall_browser.py
	.venv/bin/python tests/waterfall_browser.py

test-gain:
	.venv/bin/ruff check tests/gain_browser.py
	.venv/bin/python tests/gain_browser.py

sync:
	bash scripts/sync.sh
