# AXIOM-LOOM v2.0 Makefile
# Common development commands

.PHONY: help install up down logs test lint format clean build

help:  ## Show this help message
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-20s\033[0m %s\n", $$1, $$2}'

install:  ## Install all dependencies
	@echo "Installing API dependencies..."
	cd apps/api && pip install -r requirements.txt
	@echo "Installing web dependencies..."
	cd apps/web && npm install
	@echo "✅ Dependencies installed"

up:  ## Start all services
	docker-compose up -d
	@echo "✅ Services started"
	@echo "API: http://localhost:8000"
	@echo "Web: http://localhost:3000"
	@echo "Temporal UI: http://localhost:8233"
	@echo "Adminer: http://localhost:8080"

down:  ## Stop all services
	docker-compose down
	@echo "✅ Services stopped"

logs:  ## View logs from all services
	docker-compose logs -f

logs-api:  ## View API logs
	docker-compose logs -f api

logs-worker:  ## View worker logs
	docker-compose logs -f worker

logs-web:  ## View web logs
	docker-compose logs -f web

restart:  ## Restart all services
	docker-compose restart
	@echo "✅ Services restarted"

ps:  ## Show running services
	docker-compose ps

test:  ## Run all tests
	@echo "Running API tests..."
	cd apps/api && pytest
	@echo "Running web tests..."
	cd apps/web && npm test
	@echo "✅ Tests completed"

test-api:  ## Run API tests only
	cd apps/api && pytest -v

test-web:  ## Run web tests only
	cd apps/web && npm test

lint:  ## Run linters
	@echo "Linting API code..."
	cd apps/api && black --check . && isort --check . && flake8 .
	@echo "Linting web code..."
	cd apps/web && npm run lint
	@echo "✅ Linting completed"

format:  ## Format code
	@echo "Formatting API code..."
	cd apps/api && black . && isort .
	@echo "Formatting web code..."
	cd apps/web && npm run format
	@echo "✅ Code formatted"

clean:  ## Clean build artifacts and caches
	@echo "Cleaning Python cache..."
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete
	find . -type f -name "*.pyo" -delete
	find . -type d -name "*.egg-info" -exec rm -rf {} + 2>/dev/null || true
	@echo "Cleaning Node modules cache..."
	find . -type d -name ".next" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name "dist" -exec rm -rf {} + 2>/dev/null || true
	@echo "✅ Cleaned"

build:  ## Build all Docker images
	docker-compose build
	@echo "✅ Images built"

rebuild:  ## Rebuild and restart all services
	docker-compose up -d --build
	@echo "✅ Services rebuilt and restarted"

db-migrate:  ## Run database migrations
	docker-compose exec api alembic upgrade head
	@echo "✅ Migrations applied"

db-reset:  ## Reset database (WARNING: deletes all data)
	docker-compose down -v
	docker-compose up -d postgres
	sleep 5
	docker-compose exec api alembic upgrade head
	@echo "✅ Database reset"

shell-api:  ## Open shell in API container
	docker-compose exec api /bin/bash

shell-db:  ## Open PostgreSQL shell
	docker-compose exec postgres psql -U axiom_user -d axiom_loom_v2

shell-redis:  ## Open Redis CLI
	docker-compose exec redis redis-cli

dev:  ## Start development environment with all tools
	docker-compose --profile tools up -d
	@echo "✅ Development environment started"
	@echo "API: http://localhost:8000"
	@echo "Web: http://localhost:3000"
	@echo "Temporal UI: http://localhost:8233"
	@echo "Adminer: http://localhost:8080"
	@echo "Redis Commander: http://localhost:8081"

.DEFAULT_GOAL := help
