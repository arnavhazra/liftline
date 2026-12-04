PYTHON ?= .venv/bin/python
PIP ?= .venv/bin/pip
PYTEST ?= .venv/bin/pytest
RUFF ?= .venv/bin/ruff
API_PORT ?= 8477
CONSOLE_PORT ?= 5173
DATA_DIR ?= $(CURDIR)/.demo-data

.PHONY: setup dev lint typecheck test eval smoke cov demo console-install console-test console-build seed clean install venv

venv:
	@command -v uv >/dev/null || python3 -m pip install --user uv
	@UV_BIN=$$(command -v uv 2>/dev/null || echo $$HOME/.local/bin/uv); $$UV_BIN venv --python 3.12 .venv; $$UV_BIN pip install --python .venv/bin/python -e ".[dev]"

install: venv console-install

console-install:
	cd console && npm ci

lint:
	$(RUFF) check src tests
	cd console && npm run lint

test:
	$(PYTEST) tests

typecheck:
	cd console && npm run build

eval:
	$(PYTEST) tests/incrementality/test_known_lift.py

smoke:
	$(PYTEST) tests/test_demo.py
	cd console && npm run build

setup: install

dev: demo

cov:
	$(PYTEST) --cov=src/liftline --cov-report=xml:coverage.xml --cov-report=term-missing tests
	cd console && npm run test

seed:
	LIFTLINE_DATA_DIR=$(DATA_DIR) $(PYTHON) -m liftline_api.demo --seed

demo: install
	@mkdir -p $(DATA_DIR)
	@echo "Liftline demo"
	@echo "  API      http://127.0.0.1:$(API_PORT)"
	@echo "  Console  http://127.0.0.1:$(CONSOLE_PORT)"
	@echo "  Seed the Harbor & Co workspace from the Load demo screen."
	@trap 'kill 0' EXIT; \
	LIFTLINE_DATA_DIR=$(DATA_DIR) $(PYTHON) -m uvicorn liftline_api.app:app --host 127.0.0.1 --port $(API_PORT) & \
	cd console && npm run dev -- --host 127.0.0.1 --port $(CONSOLE_PORT); \
	wait

console-test:
	cd console && npm run test

console-build:
	cd console && npm run build

clean:
	rm -rf .venv .demo-data .pytest_cache .ruff_cache .coverage htmlcov
	rm -rf console/node_modules console/dist
	find src tests -name '__pycache__' -type d -exec rm -rf {} + 2>/dev/null || true
