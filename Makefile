.PHONY: help build up down logs shell test lint clean

help:          ## Show this help
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-14s\033[0m %s\n", $$1, $$2}'

# ── Docker ────────────────────────────────────────────────────────────────────
build:         ## Build the Docker image
	docker-compose build

up:            ## Start all services (detached)
	docker-compose up -d

down:          ## Stop all services
	docker-compose down

logs:          ## Tail API logs
	docker-compose logs -f api

shell:         ## Open a shell in the running API container
	docker-compose exec api /bin/bash

# ── Local development ─────────────────────────────────────────────────────────
install:       ## Install production dependencies
	pip install -r requirements.txt

install-dev:   ## Install dev + test dependencies
	pip install -r requirements-dev.txt

run:           ## Run locally with Flask dev server (needs .env)
	FLASK_ENV=development python wsgi.py

# ── Testing ───────────────────────────────────────────────────────────────────
test:          ## Run all tests
	pytest

test-unit:     ## Run only evaluator unit tests (no DB needed)
	pytest tests/test_evaluator.py -v

test-cov:      ## Run tests with coverage report
	pytest --cov=app --cov-report=term-missing

# ── Maintenance ───────────────────────────────────────────────────────────────
clean:         ## Remove __pycache__, .pytest_cache
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name .pytest_cache -exec rm -rf {} + 2>/dev/null || true
	find . -name "*.pyc" -delete 2>/dev/null || true
