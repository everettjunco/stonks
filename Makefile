# Stonks Makefile - Convenient commands for development and deployment

.PHONY: help
help: ## Show this help message
	@echo 'Usage: make [target]'
	@echo ''
	@echo 'Available targets:'
	@awk 'BEGIN {FS = ":.*?## "} /^[a-zA-Z_-]+:.*?## / {printf "  %-20s %s\n", $$1, $$2}' $(MAKEFILE_LIST)

# ============================================================================
# Local Development (non-Docker)
# ============================================================================

.PHONY: install
install: ## Install dependencies locally
	pip install -r requirements.txt
	cd frontend && pip install -r requirements.txt

.PHONY: run-backend
run-backend: ## Run backend locally
	uvicorn server:app --reload --host 0.0.0.0 --port 8000

.PHONY: run-frontend
run-frontend: ## Run frontend locally
	cd frontend && python -m frontend.app

.PHONY: test
test: ## Run all tests
	pytest -v --cov=. --cov-report=html --cov-report=term

.PHONY: test-backend
test-backend: ## Run backend tests only
	pytest tests/ -v --ignore=tests/frontend

.PHONY: test-frontend
test-frontend: ## Run frontend tests only
	pytest tests/frontend -v

.PHONY: lint
lint: ## Run linters
	flake8 .
	black --check .
	isort --check-only .

.PHONY: format
format: ## Format code
	black .
	isort .

# ============================================================================
# Docker Development
# ============================================================================

.PHONY: docker-build
docker-build: ## Build Docker images
	docker-compose build

.PHONY: docker-build-dev
docker-build-dev: ## Build Docker images for development
	docker-compose -f docker-compose.yml -f docker-compose.dev.yml build

.PHONY: docker-up
docker-up: ## Start all services with Docker Compose
	docker-compose up -d

.PHONY: docker-up-dev
docker-up-dev: ## Start all services in development mode
	docker-compose -f docker-compose.yml -f docker-compose.dev.yml up

.PHONY: docker-down
docker-down: ## Stop all services
	docker-compose down

.PHONY: docker-down-volumes
docker-down-volumes: ## Stop all services and remove volumes
	docker-compose down -v

.PHONY: docker-logs
docker-logs: ## View logs from all services
	docker-compose logs -f

.PHONY: docker-logs-backend
docker-logs-backend: ## View backend logs
	docker-compose logs -f backend

.PHONY: docker-logs-frontend
docker-logs-frontend: ## View frontend logs
	docker-compose logs -f frontend

.PHONY: docker-ps
docker-ps: ## List running containers
	docker-compose ps

.PHONY: docker-restart
docker-restart: ## Restart all services
	docker-compose restart

.PHONY: docker-shell-backend
docker-shell-backend: ## Open shell in backend container
	docker-compose exec backend /bin/bash

.PHONY: docker-shell-frontend
docker-shell-frontend: ## Open shell in frontend container
	docker-compose exec frontend /bin/bash

# ============================================================================
# Database Management
# ============================================================================

.PHONY: migrate
migrate: ## Run database migrations
	docker-compose exec backend alembic upgrade head

.PHONY: migrate-rollback
migrate-rollback: ## Rollback last migration
	docker-compose exec backend alembic downgrade -1

.PHONY: migrate-create
migrate-create: ## Create new migration (use name=your_migration_name)
	docker-compose exec backend alembic revision --autogenerate -m "$(name)"

.PHONY: db-shell
db-shell: ## Open PostgreSQL shell
	docker-compose exec postgres psql -U stonks -d stonks

# ============================================================================
# Testing in Docker
# ============================================================================

.PHONY: docker-test
docker-test: ## Run tests in Docker
	docker-compose run --rm backend pytest -v

.PHONY: docker-test-coverage
docker-test-coverage: ## Run tests with coverage in Docker
	docker-compose run --rm backend pytest -v --cov=. --cov-report=html

# ============================================================================
# Production Deployment
# ============================================================================

.PHONY: docker-build-prod
docker-build-prod: ## Build production Docker images
	BUILD_TARGET=production docker-compose build

.PHONY: docker-push
docker-push: ## Push images to registry (requires login)
	docker-compose push

.PHONY: deploy-local
deploy-local: docker-build-prod docker-up ## Deploy production build locally

# ============================================================================
# AWS Deployment
# ============================================================================

.PHONY: aws-ecr-login
aws-ecr-login: ## Login to AWS ECR
	aws ecr get-login-password --region $(AWS_REGION) | docker login --username AWS --password-stdin $(AWS_ACCOUNT_ID).dkr.ecr.$(AWS_REGION).amazonaws.com

.PHONY: aws-ecr-create
aws-ecr-create: ## Create ECR repositories
	aws ecr create-repository --repository-name stonks-backend --region $(AWS_REGION) || true
	aws ecr create-repository --repository-name stonks-frontend --region $(AWS_REGION) || true

.PHONY: aws-push
aws-push: aws-ecr-login ## Build and push images to AWS ECR
	docker tag stonks-backend:latest $(AWS_ACCOUNT_ID).dkr.ecr.$(AWS_REGION).amazonaws.com/stonks-backend:latest
	docker tag stonks-frontend:latest $(AWS_ACCOUNT_ID).dkr.ecr.$(AWS_REGION).amazonaws.com/stonks-frontend:latest
	docker push $(AWS_ACCOUNT_ID).dkr.ecr.$(AWS_REGION).amazonaws.com/stonks-backend:latest
	docker push $(AWS_ACCOUNT_ID).dkr.ecr.$(AWS_REGION).amazonaws.com/stonks-frontend:latest

# ============================================================================
# Cleanup
# ============================================================================

.PHONY: clean
clean: ## Clean up temporary files
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name .pytest_cache -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name htmlcov -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete
	find . -type f -name ".coverage" -delete

.PHONY: clean-docker
clean-docker: ## Remove all Docker containers, images, and volumes
	docker-compose down -v --rmi all --remove-orphans

# ============================================================================
# Monitoring
# ============================================================================

.PHONY: health-check
health-check: ## Check health of all services
	@echo "Checking backend..."
	@curl -f http://localhost:8000/health || echo "Backend unhealthy"
	@echo "\nChecking frontend..."
	@curl -f http://localhost:8050 || echo "Frontend unhealthy"

.PHONY: metrics
metrics: ## View Prometheus metrics
	curl http://localhost:8000/metrics/prometheus

