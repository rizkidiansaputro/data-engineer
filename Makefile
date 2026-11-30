DB_URL ?= postgres://ebayar:ebayar-dev@127.0.0.1:5434/ebayar?sslmode=disable
INPUT  ?= docs/contoh-input

.PHONY: db-up db-down run test lint fmt

db-up:      ## start PostgreSQL
	docker compose up -d db

db-down:    ## stop PostgreSQL and delete its data
	docker compose down -v

run:        ## run the pipeline on $(INPUT)
	DATABASE_URL="$(DB_URL)" uv run ebayar-pipeline run --input $(INPUT)

test:       ## unit + integration tests (each test gets its own empty schema)
	TEST_DATABASE_URL="$(DB_URL)" uv run pytest -q

lint:
	uv run ruff check .
	uv run ruff format --check .

fmt:
	uv run ruff format .
	uv run ruff check --fix .
