PYTHON ?= python3

.PHONY: check test sync
check:
	$(PYTHON) scripts/check.py
	bash -n scripts/commit-ai.sh scripts/sync.sh
	git diff --check

test:
	.venv/bin/ruff check services/api tests/test_foundation.py tests/browser_smoke.py
	.venv/bin/pytest -q

sync:
	bash scripts/sync.sh
