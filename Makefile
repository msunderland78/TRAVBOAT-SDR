PYTHON ?= python3

.PHONY: check sync
check:
	$(PYTHON) scripts/check.py
	bash -n scripts/commit-ai.sh scripts/sync.sh
	git diff --check

sync:
	bash scripts/sync.sh
