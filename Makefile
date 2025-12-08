.PHONY: help install install-dev run test test-cov lint format clean docker-build docker-up docker-down docker-logs migrate seed

# Default target
help:
	@echo "Available commands:"
	@echo "  make install       - Install production dependencies"
	@echo "  make install-dev   - Install development dependencies"
	@echo "  make run          - Run development server"
	@echo "  make test         - Run tests"
	@echo "  make test-cov     - Run tests with coverage"
	@echo "  make lint         - Run linting checks"
	@echo "  make format       - Format code"
	@echo "  make clean        - Remove generated files"
	@echo "  make docker-build - Build Docker images"
	@echo "  make docker-up    - Start Docker services"
	@echo "  make docker-down  - Stop Docker services"
	@echo "  make docker-logs  - Show Docker logs"
	@echo "  make migrate      - Run database migrations"
	@echo "  make seed         - Seed database with test data"

# Install production dependencies
install:
	pip install -r requirements.txt
	cd frontend && npm install

# Install development dependencies
install-dev:
	pip install -r requirements-dev.txt
	cd frontend && npm install

# Run development server
run:
	python -m uvicorn src.main:app --reload --host 0.0.0.0 --port 8000

# Run frontend development server
run-frontend:
	cd frontend && npm run dev

# Run both backend and frontend concurrently (requires npm install -g concurrently)
run-all:
	concurrently "make run" "make run-frontend"

# Run tests
test:
	pytest tests/ -v

# Run tests with coverage
test-cov:
	pytest tests/ -v --cov=src --cov-report=html --cov-report=term-missing

# Run linting checks
lint:
	ruff check src/ tests/
	mypy src/
	cd frontend && npm run lint

# Format code
format:
	ruff format src/ tests/
	cd frontend && npm run format

# Clean generated files
clean:
	find . -type d -name "__pycache__" -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete
	find . -type f -name "*.pyo" -delete
	find . -type f -name "*.egg-info" -exec rm -rf {} +
	rm -rf .pytest_cache
	rm -rf .coverage
	rm -rf htmlcov
	rm -rf dist
	rm -rf build
	cd frontend && npm run clean || true

# Build Docker images
docker-build:
	docker-compose build

# Start Docker services
docker-up:
	docker-compose up -d

# Stop Docker services
docker-down:
	docker-compose down

# Show Docker logs
docker-logs:
	docker-compose logs -f

# Run database migrations (when implemented)
migrate:
	@echo "Migrations not yet implemented. Using SQLite auto-create."

# Seed database with test data (when implemented)
seed:
	@echo "Database seeding not yet implemented."

# Setup project for first time
setup: install-dev
	mkdir -p input output logs data
	@echo "Project setup complete!"
	@echo "Next steps:"
	@echo "  1. Copy .env.example to .env and configure"
	@echo "  2. Place your templates in input/"
	@echo "  3. Run 'make run' to start the server"

# Quick check - runs linting and tests
check: lint test

# Production deployment check
pre-deploy: clean lint test-cov
	@echo "Pre-deployment checks passed!"
