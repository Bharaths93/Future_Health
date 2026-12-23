.PHONY: install run test lint seed docker-up docker-down demo help

help: ## Show this help
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-15s\033[0m %s\n", $$1, $$2}'

install: ## Install all dependencies
	cd apps/web && npm install
	cd services/api && pip install -r requirements.txt
	cd services/rules && pip install -r requirements.txt
	cd services/ai && pip install -r requirements.txt

run: ## Run all services locally
	@echo "Starting PostgreSQL and Redis via Docker..."
	docker compose up -d db redis
	@echo "Starting API server..."
	cd services/api && uvicorn app.main:app --reload --host 0.0.0.0 --port 8000 &
	@echo "Starting Next.js dev server..."
	cd apps/web && npm run dev &
	@echo "All services started. API: http://localhost:8000  Web: http://localhost:3000"

test: ## Run all tests
	cd services/api && python -m pytest tests/ -v
	cd services/rules && python -m pytest tests/ -v
	cd services/ai && python -m pytest tests/ -v
	cd apps/web && npm test

lint: ## Lint all code
	cd services/api && python -m ruff check .
	cd services/rules && python -m ruff check .
	cd services/ai && python -m ruff check .
	cd apps/web && npm run lint

seed: ## Seed database with demo data
	cd services/api && python -m seed.aisha
	cd services/api && python -m seed.synthetic_cohort

docker-up: ## Start all services via Docker Compose
	docker compose up -d --build

docker-down: ## Stop all Docker services
	docker compose down

demo: ## Full demo: start services, seed Aisha, open app
	docker compose up -d --build
	@echo "Waiting for services to be ready..."
	@sleep 8
	@echo "Seeding Aisha demo data..."
	docker compose exec api python -m seed.aisha
	@echo "Opening Nawayah demo..."
	@start http://localhost:3000/ar 2>/dev/null || open http://localhost:3000/ar 2>/dev/null || echo "Open http://localhost:3000/ar in your browser"
	@echo "Demo ready! Navigate to the Aisha journey."

