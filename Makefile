.PHONY: install test lint

install:
	pip install -e ".[dev]"

test:
	python -m pytest tests/ -v

lint:
	python -m ruff check linkcheck/ tests/
