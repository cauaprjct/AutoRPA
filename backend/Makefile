.PHONY: help install test coverage lint format check clean

# Detect if poetry is available
POETRY := $(shell command -v poetry 2> /dev/null)
ifdef POETRY
    PYTHON_RUN = poetry run
else
    PYTHON_RUN = python -m
endif

help:
	@echo "Available commands:"
	@echo "  make install    - Install dependencies with Poetry"
	@echo "  make test       - Run tests with pytest"
	@echo "  make coverage   - Run tests with coverage report"
	@echo "  make lint       - Run linting with Ruff"
	@echo "  make format     - Format code with Black and Ruff"
	@echo "  make check      - Check code formatting and linting"
	@echo "  make clean      - Clean cache and build files"

install:
ifdef POETRY
	poetry install
else
	@echo "Poetry not found. Please install dependencies manually."
endif

test:
	$(PYTHON_RUN) pytest

coverage:
	$(PYTHON_RUN) pytest --cov=src --cov-report=html --cov-report=term-missing

lint:
	$(PYTHON_RUN) ruff check src tests

format:
	$(PYTHON_RUN) black src tests
	$(PYTHON_RUN) ruff check --fix src tests

check:
	$(PYTHON_RUN) black --check src tests
	$(PYTHON_RUN) ruff check src tests

clean:
	find . -type d -name "__pycache__" -exec rm -rf {} +
	find . -type d -name ".pytest_cache" -exec rm -rf {} +
	find . -type d -name "*.egg-info" -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete
	rm -rf htmlcov .coverage coverage.xml
