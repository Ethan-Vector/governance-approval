PYTHON ?= python3

.PHONY: install run test lint format clean package validate

install:
	$(PYTHON) -m pip install -e .[dev]

run:
	uvicorn governance_approval.api.server:app --host 127.0.0.1 --port 8000

test:
	pytest

lint:
	ruff check .
	black --check .

format:
	ruff check . --fix
	black .

clean:
	rm -rf .pytest_cache .ruff_cache .coverage htmlcov dist build *.egg-info
	find . -type d -name __pycache__ -prune -exec rm -rf {} +

validate:
	bash scripts/validate.sh

package:
	bash scripts/package.sh
