# OpenTelemetry Full Stack Demo

This repository contains a full-stack news experience with a **Next.js** frontend, **Flask** backend, **PostgreSQL** database, and full observability via **SigNoz** and the **OpenTelemetry Collector**. Everything runs with the included `docker-compose.yml`.

## Services
- **frontend** (`port 3000`): Next.js site styled like a modern news portal (CNN-inspired). It fetches headlines and article detail pages from the backend and ships traces from client-side fetches and page load events to the OpenTelemetry collector.
- **backend** (`port 5000`): Flask REST API exposing `/articles` and `/articles/<id>` backed by PostgreSQL with SQLAlchemy models and migrations. Flask, SQLAlchemy, and outbound HTTP calls are instrumented for tracing.
- **postgres** (`port 5432`): Application database.
- **SigNoz stack**:
  - **signoz-otel-collector**: Receives OTLP traffic using the configuration in `signoz/otel-collector-config.yaml`.
  - **signoz-query-service**, **signoz-clickhouse**, **signoz-zookeeper**, **signoz-alertmanager**, **signoz-frontend** (UI on `3301`).

## Quick start (Docker Compose)
1. Start all services (builds frontend/backend images):
   ```bash
docker compose up -d
```
2. Access the apps:
   - Frontend: http://localhost:3000
   - Backend: http://localhost:5000
   - SigNoz UI: http://localhost:3301
3. Seed sample data (run once after the containers are healthy):
   ```bash
docker compose exec backend flask db upgrade
docker compose exec backend python seeds.py
```
4. Stop everything:
   ```bash
docker compose down
```

## Local development (optional)
- **Backend**
  ```bash
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
export DATABASE_URL=postgresql+psycopg2://app_user:app_password@localhost:5432/newsdb
export FLASK_APP=app.py
flask db upgrade
python seeds.py
flask run --host=0.0.0.0 --port=5000
```
- **Frontend**
  ```bash
cd frontend
npm install
export NEXT_PUBLIC_API_URL=http://localhost:5000
export NEXT_PUBLIC_OTEL_EXPORTER_OTLP_ENDPOINT=http://localhost:4318/v1/traces
npm run dev
```

## Data model and migrations
The backend defines `authors`, `categories`, and `articles` tables with relationships. The initial Alembic migration lives at `backend/migrations/versions/0001_create_tables.py`. Run `flask db upgrade` to apply it in any environment; use `DATABASE_URL` to point at the desired PostgreSQL instance.

## Observability
- Both services default to OTLP endpoints at `http://signoz-otel-collector:4317` (gRPC) and `http://signoz-otel-collector:4318` (HTTP) via environment variables set in `docker-compose.yml`.
- Backend instrumentation: Flask, SQLAlchemy, and outbound HTTP clients are wired in `backend/app.py` with OTLP exporters and resource attribution.
- Frontend instrumentation: client-side fetches and document load events are traced via `frontend/lib/otel.js`, exporting to `NEXT_PUBLIC_OTEL_EXPORTER_OTLP_ENDPOINT`.
- Update `signoz/otel-collector-config.yaml` to change pipelines or destinations and restart the collector.

## Sample content
Run `python backend/seeds.py` (or the Docker command above) after migrations to insert sample authors, categories, and two example articles that appear on the homepage and detail views.

## Ports and volumes
- Ensure `3000`, `5000`, `5432`, `3301`, `8080`, `9093`, `8123`, and `9000` are free before starting the stack.
- Data is persisted via named volumes declared in `docker-compose.yml` for PostgreSQL, ClickHouse, and Zookeeper.
