.PHONY: install run test

install:
	pip install -e ".[dev]"

run:
	python scripts/run_experiment.py --data data/raw/inflation_changes.csv --output results

test:
	pytest -q
