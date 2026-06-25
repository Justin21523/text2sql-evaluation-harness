.PHONY: install install-backend install-frontend sample-data demo-data evaluate report api frontend frontend-build frontend-size dev test test-backend test-frontend llama-check prod-check docker-up docker-down docker-prod-up docker-prod-down ci-local

PYTHON ?= python3.11
BACKEND_DIR := backend
FRONTEND_DIR := frontend
PORT ?= 8000
FRONTEND_PORT ?= 5173
VITE_API_BASE_URL ?= http://localhost:$(PORT)

install: install-backend install-frontend

install-backend:
	cd $(BACKEND_DIR) && uv sync --python $(PYTHON)

install-frontend:
	cd $(FRONTEND_DIR) && npm install

sample-data:
	cd $(BACKEND_DIR) && uv run text2sql-harness sample-data

demo-data:
	cd $(BACKEND_DIR) && uv run text2sql-harness demo-seed

evaluate:
	cd $(BACKEND_DIR) && uv run text2sql-harness evaluate --benchmark-id sample --template-id schema_only --strategy keyword --adapter mock --limit 20

report:
	cd $(BACKEND_DIR) && uv run text2sql-harness report

api:
	cd $(BACKEND_DIR) && uv run uvicorn text2sql_harness.api.main:app --host 0.0.0.0 --port $(PORT) --reload

frontend:
	cd $(FRONTEND_DIR) && VITE_API_BASE_URL=$(VITE_API_BASE_URL) npm run dev -- --host 0.0.0.0 --port $(FRONTEND_PORT)

frontend-build:
	cd $(FRONTEND_DIR) && npm run build

frontend-size:
	cd $(FRONTEND_DIR) && npm run size

dev:
	$(MAKE) -j2 api frontend

test: test-backend test-frontend

test-backend:
	cd $(BACKEND_DIR) && uv run pytest

test-frontend:
	cd $(FRONTEND_DIR) && npm test -- --run

llama-check:
	cd $(BACKEND_DIR) && uv run text2sql-harness llama-check

prod-check:
	cd $(BACKEND_DIR) && uv run text2sql-harness deployment-check
	docker compose -f docker-compose.prod.yml config >/dev/null
	$(MAKE) frontend-build

ci-local: test frontend-build frontend-size

docker-up:
	docker compose up --build

docker-down:
	docker compose down

docker-prod-up:
	docker compose -f docker-compose.prod.yml --env-file .env.production up -d --build

docker-prod-down:
	docker compose -f docker-compose.prod.yml down
