
# ============================================================
# Flask API - Makefile
# ============================================================

# Application configuration
APP_NAME       ?= flask-task-api
PYTHON         ?= python3
VENV           ?= .flaskvenv
VENV_BIN       := $(VENV)/bin
PIP            := $(VENV_BIN)/pip
PYTHON_VENV    := $(VENV_BIN)/python
FLASK          := $(VENV_BIN)/flask
PYTEST         := $(VENV_BIN)/pytest

APP_MODULE     ?= app:create_app
HOST           ?= 0.0.0.0
PORT           ?= 5050
FLASK_ENV      ?= development

# Docker configuration
DOCKER_IMAGE   ?= $(APP_NAME)
DOCKER_TAG     ?= latest
CONTAINER_NAME ?= $(APP_NAME)

# ============================================================
# Help
# ============================================================

.PHONY: help
help:
	@echo "Available Make Commands"
	@echo "-----------------------"
	@echo "make install       - Create venv and install dependencies"
	@echo "make dev           - Run Flask development server"
	@echo "make run           - Run Flask application"
	@echo "make test          - Run unit tests"
	@echo "make test-cov      - Run tests with coverage"
	@echo "make lint          - Run Ruff linting"
	@echo "make format        - Format Python code"
	@echo "make typecheck     - Run MyPy type checks"
	@echo "make security      - Run Bandit security scan"
	@echo "make audit         - Audit dependencies"
	@echo "make quality       - Run all quality checks"
	@echo "make verify        - Run complete verification"
	@echo "make docker-build  - Build Docker image"
	@echo "make docker-run    - Run Docker container"
	@echo "make docker-stop   - Stop Docker container"
	@echo "make clean         - Remove generated files"
	@echo "make clean-all     - Remove venv and generated files"

# ============================================================
# Environment Setup
# ============================================================

.PHONY: venv install install-dev
venv:
	$(PYTHON) -m venv $(VENV)

install: venv
	$(PIP) install --upgrade pip
	$(PIP) install -r requirements.txt

install-dev: install
	$(PIP) install pytest pytest-cov ruff mypy bandit pip-audit

# ============================================================
# Application Lifecycle
# ============================================================

.PHONY: dev run
dev:
	FLASK_APP=$(APP_MODULE) FLASK_DEBUG=1 $(FLASK) run --host=$(HOST) --port=$(PORT)

run:
	FLASK_APP=$(APP_MODULE) FLASK_DEBUG=0 $(FLASK) run --host=$(HOST) --port=$(PORT)

# ============================================================
# Testing
# ============================================================

.PHONY: test test-cov
test:
	$(PYTEST) tests/ -v

test-cov:
	$(PYTEST) tests/ -v --cov=. --cov-report=term-missing --cov-report=xml

# ============================================================
# Code Quality
# ============================================================

.PHONY: lint format format-check typecheck
lint:
	$(VENV_BIN)/ruff check .

format:
	$(VENV_BIN)/ruff format .

format-check:
	$(VENV_BIN)/ruff format --check .

typecheck:
	$(VENV_BIN)/mypy .

# ============================================================
# Security
# ============================================================

.PHONY: security audit
security:
	$(VENV_BIN)/bandit -r . -x ./tests,./$(VENV)

audit:
	$(VENV_BIN)/pip-audit -r requirements.txt

# ============================================================
# Quality Gates
# ============================================================

.PHONY: quality verify
quality: lint format-check typecheck test security

verify: quality audit test-cov

# ============================================================
# Docker
# ============================================================

.PHONY: docker-build docker-run docker-stop docker-clean
docker-build:
	docker build -t $(DOCKER_IMAGE):$(DOCKER_TAG) .

docker-run:
	docker run -d \
		--name $(CONTAINER_NAME) \
		-p $(PORT):$(PORT) \
		$(DOCKER_IMAGE):$(DOCKER_TAG)

docker-stop:
	docker stop $(CONTAINER_NAME) || true
	docker rm $(CONTAINER_NAME) || true

docker-clean:
	docker image rm $(DOCKER_IMAGE):$(DOCKER_TAG) || true

# ============================================================
# Cleanup
# ============================================================

.PHONY: clean clean-all
clean:
	rm -rf .pytest_cache
	rm -rf .mypy_cache
	rm -rf .ruff_cache
	rm -rf htmlcov
	rm -f .coverage coverage.xml
	find . -type d -name __pycache__ -exec rm -rf {} +

clean-all: clean
	rm -rf $(VENV)
