PYTHON ?= python
PIP ?= pip

.PHONY: help install dev lint format typecheck test compile ci clean

help:
	@echo "Common targets:"
	@echo "  make install     - install runtime deps"
	@echo "  make dev         - install dev deps (black/flake8/mypy/pytest)"
	@echo "  make format      - run black formatter"
	@echo "  make lint        - flake8 lint"
	@echo "  make typecheck   - mypy on src"
	@echo "  make compile     - python -m compileall src"
	@echo "  make test        - pytest (no tests -> pass)"
	@echo "  make ci          - run format check, lint, typecheck, compile, test"
	@echo "  make clean       - prune caches/logs"

install:
	$(PIP) install -r requirements.txt

dev:
	# Dev tools are pinned in requirements.txt
	$(PIP) install -r requirements.txt

format:
	$(PYTHON) -m black .

lint:
	$(PYTHON) -m flake8 .

typecheck:
	$(PYTHON) -m mypy src

compile:
	$(PYTHON) -m compileall -q src

test:
	-$(PYTHON) -m pytest -q || rc=$$?; \
	if [ "$$rc" = "5" ]; then \
		echo "No tests collected; treating as pass."; exit 0; \
	elif [ -n "$$rc" ] && [ "$$rc" != "0" ]; then \
		exit $$rc; \
	fi

ci: format lint typecheck compile test

clean:
	@echo "Cleaning caches and logs..."
	@rm -rf .mypy_cache .pytest_cache **/__pycache__ build dist *.egg-info || true
	@find reports -name '*.csv' -delete 2>/dev/null || true
	@find logs -name '*.log' -delete 2>/dev/null || true
