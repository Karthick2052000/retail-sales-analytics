.PHONY: setup run test lint clean

setup:
	python -m venv .venv
	.venv/bin/pip install -r requirements-dev.txt

run:
	python run_pipeline.py

test:
	python -m pytest -v

lint:
	ruff check src tests

clean:
	rm -rf data logs .pytest_cache
