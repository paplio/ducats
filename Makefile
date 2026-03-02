.PHONY: api-install api-test api-lint dashboard-install dashboard-test up down

api-install:
	cd apps/api && python3 -m venv .venv && . .venv/bin/activate && pip install -e .[dev]

api-test:
	cd apps/api && . .venv/bin/activate && pytest -q

api-lint:
	cd apps/api && . .venv/bin/activate && ruff check src tests && mypy src

dashboard-install:
	cd apps/dashboard && npm install

dashboard-test:
	cd apps/dashboard && npm run test

up:
	docker compose up -d --build

down:
	docker compose down
