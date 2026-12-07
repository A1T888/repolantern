.PHONY: install install-dev test lint format scan report check

PYTHON ?= python3

install:
	$(PYTHON) -m pip install .

install-dev:
	$(PYTHON) -m pip install -e ".[dev]"

test:
	PYTHONPATH=src $(PYTHON) -m unittest discover -s tests -v

lint:
	$(PYTHON) -m ruff check .
	$(PYTHON) -m ruff format --check .

format:
	$(PYTHON) -m ruff format .

scan:
	PYTHONPATH=src $(PYTHON) -m repolantern . --no-color

report:
	PYTHONPATH=src $(PYTHON) -m repolantern . --format markdown --output docs/self-assessment.md
	PYTHONPATH=src $(PYTHON) -m repolantern . --format json --output examples/report.json
	PYTHONPATH=src $(PYTHON) -m repolantern . --format html --output examples/report.html

check: test lint scan
