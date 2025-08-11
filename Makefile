# Makefile for Itinerizer Project
# Provides common development and testing commands

# Configuration
PYTHON := python3
PIP := pip3
PROJECT_NAME := itinerizer
SOURCE_DIRS := sample-code web_ui tests
COVERAGE_THRESHOLD := 80
VENV_NAME := venv
DOCKER_IMAGE := itinerizer
DOCKER_TAG := latest

# Colors for output
RED := \033[0;31m
GREEN := \033[0;32m
YELLOW := \033[1;33m
BLUE := \033[0;34m
NC := \033[0m # No Color

# Default target
.PHONY: help
help: ## Show this help message
	@echo "$(BLUE)$(PROJECT_NAME) Development Commands$(NC)"
	@echo "=================================="
	@awk 'BEGIN {FS = ":.*?## "} /^[a-zA-Z_-]+:.*?## / {printf "$(GREEN)%-20s$(NC) %s\n", $$1, $$2}' $(MAKEFILE_LIST)

# Environment setup
.PHONY: install
install: ## Install project dependencies
	@echo "$(BLUE)Installing dependencies...$(NC)"
	$(PIP) install --upgrade pip
	$(PIP) install -r requirements.txt
	$(PIP) install -r tests/requirements.txt
	@if [ -f web_ui/requirements.txt ]; then $(PIP) install -r web_ui/requirements.txt; fi
	@echo "$(GREEN)Dependencies installed successfully!$(NC)"

.PHONY: install-dev
install-dev: install ## Install development dependencies
	@echo "$(BLUE)Installing development dependencies...$(NC)"
	$(PIP) install black flake8 mypy pylint bandit safety isort yamllint pre-commit
	@echo "$(GREEN)Development dependencies installed!$(NC)"

.PHONY: setup
setup: install-dev ## Setup development environment
	@echo "$(BLUE)Setting up development environment...$(NC)"
	chmod +x run_tests.sh setup-hooks.sh
	pre-commit install
	pre-commit install --hook-type pre-push
	@echo "$(GREEN)Development environment setup complete!$(NC)"

.PHONY: venv
venv: ## Create virtual environment
	@echo "$(BLUE)Creating virtual environment...$(NC)"
	$(PYTHON) -m venv $(VENV_NAME)
	@echo "$(GREEN)Virtual environment created! Activate with: source $(VENV_NAME)/bin/activate$(NC)"

# Testing commands
.PHONY: test
test: ## Run all tests
	@echo "$(BLUE)Running all tests...$(NC)"
	./run_tests.sh --verbose

.PHONY: test-unit
test-unit: ## Run unit tests only
	@echo "$(BLUE)Running unit tests...$(NC)"
	./run_tests.sh --unit --verbose

.PHONY: test-e2e
test-e2e: ## Run end-to-end tests
	@echo "$(BLUE)Running end-to-end tests...$(NC)"
	./run_tests.sh --e2e --verbose

.PHONY: test-smoke
test-smoke: ## Run smoke tests
	@echo "$(BLUE)Running smoke tests...$(NC)"
	./run_tests.sh --smoke --verbose

.PHONY: test-parallel
test-parallel: ## Run tests in parallel
	@echo "$(BLUE)Running tests in parallel...$(NC)"
	./run_tests.sh --parallel --verbose

.PHONY: test-quick
test-quick: ## Run quick test suite (unit tests only)
	@echo "$(BLUE)Running quick test suite...$(NC)"
	$(PYTHON) -m pytest tests/unit/ -v --tb=short --maxfail=3

.PHONY: test-watch
test-watch: ## Run tests in watch mode
	@echo "$(BLUE)Running tests in watch mode...$(NC)"
	$(PYTHON) -m pytest tests/ -v --tb=short -f

# Coverage commands
.PHONY: coverage
coverage: ## Generate coverage report
	@echo "$(BLUE)Generating coverage report...$(NC)"
	./run_tests.sh --coverage $(COVERAGE_THRESHOLD)
	@echo "$(GREEN)Coverage report available at htmlcov/index.html$(NC)"

.PHONY: coverage-unit
coverage-unit: ## Generate unit test coverage
	@echo "$(BLUE)Generating unit test coverage...$(NC)"
	$(PYTHON) -m pytest tests/unit/ --cov=sample-code --cov-report=html --cov-report=term-missing

.PHONY: coverage-e2e
coverage-e2e: ## Generate E2E test coverage
	@echo "$(BLUE)Generating E2E test coverage...$(NC)"
	$(PYTHON) -m pytest tests/e2e/ --cov=sample-code --cov-report=html --cov-report=term-missing

.PHONY: coverage-open
coverage-open: coverage ## Open coverage report in browser
	@if command -v open >/dev/null 2>&1; then \
		open htmlcov/index.html; \
	elif command -v xdg-open >/dev/null 2>&1; then \
		xdg-open htmlcov/index.html; \
	else \
		echo "$(YELLOW)Please open htmlcov/index.html manually$(NC)"; \
	fi

# Code quality commands
.PHONY: lint
lint: ## Run all linting checks
	@echo "$(BLUE)Running linting checks...$(NC)"
	black --check --diff $(SOURCE_DIRS)
	flake8 $(SOURCE_DIRS) --max-line-length=100 --extend-ignore=E203,W503
	mypy sample-code/ --ignore-missing-imports
	@echo "$(GREEN)Linting checks completed!$(NC)"

.PHONY: format
format: ## Format code with Black and isort
	@echo "$(BLUE)Formatting code...$(NC)"
	black $(SOURCE_DIRS)
	isort $(SOURCE_DIRS) --profile=black
	@echo "$(GREEN)Code formatting completed!$(NC)"

.PHONY: format-check
format-check: ## Check code formatting
	@echo "$(BLUE)Checking code formatting...$(NC)"
	black --check $(SOURCE_DIRS)
	isort $(SOURCE_DIRS) --profile=black --check-only

.PHONY: mypy
mypy: ## Run type checking
	@echo "$(BLUE)Running type checking...$(NC)"
	mypy sample-code/ --ignore-missing-imports

.PHONY: flake8
flake8: ## Run flake8 linting
	@echo "$(BLUE)Running flake8...$(NC)"
	flake8 $(SOURCE_DIRS) --max-line-length=100 --extend-ignore=E203,W503

.PHONY: pylint
pylint: ## Run pylint
	@echo "$(BLUE)Running pylint...$(NC)"
	pylint sample-code/ --rcfile=.pylintrc || true

# Security commands
.PHONY: security
security: ## Run security scans
	@echo "$(BLUE)Running security scans...$(NC)"
	bandit -r sample-code/ web_ui/ -f json -o bandit-report.json || true
	safety check --json --output safety-report.json || true
	@echo "$(GREEN)Security scans completed! Check reports: bandit-report.json, safety-report.json$(NC)"

.PHONY: bandit
bandit: ## Run Bandit security scanner
	@echo "$(BLUE)Running Bandit security scanner...$(NC)"
	bandit -r sample-code/ web_ui/

.PHONY: safety
safety: ## Check dependencies for vulnerabilities
	@echo "$(BLUE)Checking dependencies for vulnerabilities...$(NC)"
	safety check

# API server commands
.PHONY: run-api
run-api: ## Start the API server
	@echo "$(BLUE)Starting API server...$(NC)"
	cd sample-code && $(PYTHON) travel-api-server.py

.PHONY: run-api-bg
run-api-bg: ## Start API server in background
	@echo "$(BLUE)Starting API server in background...$(NC)"
	cd sample-code && $(PYTHON) travel-api-server.py &
	@sleep 3
	@echo "$(GREEN)API server started in background$(NC)"

.PHONY: run-web
run-web: ## Start the web UI
	@echo "$(BLUE)Starting web UI...$(NC)"
	cd web_ui && $(PYTHON) app.py

.PHONY: run-web-bg
run-web-bg: ## Start web UI in background
	@echo "$(BLUE)Starting web UI in background...$(NC)"
	cd web_ui && $(PYTHON) app.py &
	@sleep 3
	@echo "$(GREEN)Web UI started in background$(NC)"

.PHONY: run-all
run-all: ## Start both API server and web UI
	@echo "$(BLUE)Starting all services...$(NC)"
	./run_servers.sh

.PHONY: stop-services
stop-services: ## Stop all running services
	@echo "$(BLUE)Stopping all services...$(NC)"
	@pkill -f "travel-api-server.py" || true
	@pkill -f "app.py" || true
	@echo "$(GREEN)All services stopped$(NC)"

# Docker commands
.PHONY: docker-build
docker-build: ## Build Docker image
	@echo "$(BLUE)Building Docker image...$(NC)"
	docker build -t $(DOCKER_IMAGE):$(DOCKER_TAG) -f docker/Dockerfile .

.PHONY: docker-build-test
docker-build-test: ## Build Docker test image
	@echo "$(BLUE)Building Docker test image...$(NC)"
	docker build -t $(DOCKER_IMAGE):test -f docker/Dockerfile.test .

.PHONY: docker-test
docker-test: docker-build-test ## Run tests in Docker container
	@echo "$(BLUE)Running tests in Docker container...$(NC)"
	docker run --rm $(DOCKER_IMAGE):test make test

.PHONY: docker-run
docker-run: docker-build ## Run application in Docker container
	@echo "$(BLUE)Running application in Docker container...$(NC)"
	docker run -p 8000:8000 -p 5000:5000 $(DOCKER_IMAGE):$(DOCKER_TAG)

.PHONY: docker-clean
docker-clean: ## Clean up Docker images
	@echo "$(BLUE)Cleaning up Docker images...$(NC)"
	docker rmi $(DOCKER_IMAGE):$(DOCKER_TAG) $(DOCKER_IMAGE):test || true

# Database commands
.PHONY: db-backup
db-backup: ## Backup database/data
	@echo "$(BLUE)Creating database backup...$(NC)"
	@mkdir -p data/backups
	@timestamp=$$(date +%Y%m%d_%H%M%S); \
	if [ -d "data/itineraries" ]; then \
		tar -czf "data/backups/itineraries_backup_$$timestamp.tar.gz" data/itineraries/; \
		echo "$(GREEN)Database backup created: data/backups/itineraries_backup_$$timestamp.tar.gz$(NC)"; \
	else \
		echo "$(YELLOW)No data directory found to backup$(NC)"; \
	fi

.PHONY: db-restore
db-restore: ## Restore database from backup (requires BACKUP_FILE variable)
	@echo "$(BLUE)Restoring database from backup...$(NC)"
	@if [ -z "$(BACKUP_FILE)" ]; then \
		echo "$(RED)Please specify BACKUP_FILE: make db-restore BACKUP_FILE=backup.tar.gz$(NC)"; \
		exit 1; \
	fi
	@if [ -f "$(BACKUP_FILE)" ]; then \
		tar -xzf "$(BACKUP_FILE)" -C .; \
		echo "$(GREEN)Database restored from $(BACKUP_FILE)$(NC)"; \
	else \
		echo "$(RED)Backup file $(BACKUP_FILE) not found$(NC)"; \
		exit 1; \
	fi

# Utility commands
.PHONY: clean
clean: ## Clean up temporary files and caches
	@echo "$(BLUE)Cleaning up temporary files...$(NC)"
	find . -type f -name "*.pyc" -delete
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name "*.egg-info" -exec rm -rf {} + 2>/dev/null || true
	rm -rf .pytest_cache/ .coverage htmlcov/ .mypy_cache/
	rm -rf dist/ build/
	rm -f coverage.xml *.log
	rm -f bandit-report.json safety-report.json
	@echo "$(GREEN)Cleanup completed!$(NC)"

.PHONY: clean-all
clean-all: clean ## Clean everything including virtual environment
	@echo "$(BLUE)Cleaning everything...$(NC)"
	rm -rf $(VENV_NAME)/
	rm -rf node_modules/
	@echo "$(GREEN)Deep cleanup completed!$(NC)"

.PHONY: deps-update
deps-update: ## Update all dependencies
	@echo "$(BLUE)Updating dependencies...$(NC)"
	$(PIP) list --outdated --format=freeze | grep -v '^\-e' | cut -d = -f 1 | xargs -n1 $(PIP) install -U
	@echo "$(GREEN)Dependencies updated!$(NC)"

.PHONY: deps-tree
deps-tree: ## Show dependency tree
	@echo "$(BLUE)Showing dependency tree...$(NC)"
	$(PIP) install pipdeptree
	pipdeptree

.PHONY: pre-commit
pre-commit: ## Run pre-commit hooks on all files
	@echo "$(BLUE)Running pre-commit hooks...$(NC)"
	pre-commit run --all-files

.PHONY: pre-commit-update
pre-commit-update: ## Update pre-commit hooks
	@echo "$(BLUE)Updating pre-commit hooks...$(NC)"
	pre-commit autoupdate

# Documentation commands
.PHONY: docs
docs: ## Generate documentation
	@echo "$(BLUE)Generating documentation...$(NC)"
	@if [ -f "docs/requirements.txt" ]; then \
		$(PIP) install -r docs/requirements.txt; \
	fi
	@mkdir -p docs/api
	@echo "$(GREEN)Documentation generated! (placeholder - implement as needed)$(NC)"

# Release commands
.PHONY: version
version: ## Show current version
	@echo "$(BLUE)Current version information:$(NC)"
	@$(PYTHON) -c "import sys; print(f'Python: {sys.version}')"
	@if [ -f "setup.py" ]; then $(PYTHON) setup.py --version; fi
	@git describe --tags --dirty 2>/dev/null || echo "No git tags found"

.PHONY: tag
tag: ## Create a new git tag (requires VERSION variable)
	@if [ -z "$(VERSION)" ]; then \
		echo "$(RED)Please specify VERSION: make tag VERSION=v1.0.0$(NC)"; \
		exit 1; \
	fi
	@echo "$(BLUE)Creating tag $(VERSION)...$(NC)"
	git tag -a $(VERSION) -m "Release $(VERSION)"
	@echo "$(GREEN)Tag $(VERSION) created! Push with: git push origin $(VERSION)$(NC)"

# CI/CD helpers
.PHONY: ci-test
ci-test: ## Run CI test suite
	@echo "$(BLUE)Running CI test suite...$(NC)"
	$(PYTHON) -m pytest tests/ -v \
		--cov=sample-code \
		--cov-report=term-missing \
		--cov-report=xml \
		--cov-report=html \
		--junit-xml=test-results.xml \
		--cov-fail-under=$(COVERAGE_THRESHOLD)

.PHONY: ci-lint
ci-lint: ## Run CI linting checks
	@echo "$(BLUE)Running CI linting checks...$(NC)"
	black --check --diff $(SOURCE_DIRS)
	flake8 $(SOURCE_DIRS) --max-line-length=100 --extend-ignore=E203,W503
	mypy sample-code/ --ignore-missing-imports
	bandit -r sample-code/ web_ui/

.PHONY: validate
validate: clean format lint test ## Run full validation pipeline
	@echo "$(GREEN)Full validation completed successfully!$(NC)"

# Monitoring and health checks
.PHONY: health
health: ## Run health checks
	@echo "$(BLUE)Running health checks...$(NC)"
	@echo "Checking API server health..."
	@curl -f http://localhost:8000/health || echo "$(YELLOW)API server not running$(NC)"
	@echo "Checking Web UI health..."
	@curl -f http://localhost:5000/health || echo "$(YELLOW)Web UI not running$(NC)"

.PHONY: logs
logs: ## Show application logs
	@echo "$(BLUE)Recent application logs:$(NC)"
	@if [ -f "sample-code/api.log" ]; then tail -20 sample-code/api.log; fi
	@if [ -f "web_ui/web_ui.log" ]; then tail -20 web_ui/web_ui.log; fi

# Performance testing
.PHONY: benchmark
benchmark: ## Run performance benchmarks
	@echo "$(BLUE)Running performance benchmarks...$(NC)"
	$(PYTHON) -m pytest tests/ -v -m "benchmark" --benchmark-json=benchmark-results.json

# Special targets
.PHONY: check
check: lint test ## Run quick quality checks
	@echo "$(GREEN)Quality checks completed!$(NC)"

.PHONY: all
all: clean format lint test coverage ## Run complete development cycle
	@echo "$(GREEN)Complete development cycle finished!$(NC)"

# Make sure intermediate files are not deleted
.PRECIOUS: %.py %.json %.yaml %.yml