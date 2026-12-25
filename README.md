# Inventory Ecosystem

An inventory management system (IMS) backend that helps businesses track,
organize, and control stock — from raw materials to finished products — across
warehouses, stores, and sales channels. The goal is simple: have the right
amount of stock in the right place at the right time, without overstocking or
running out.

The backend is a **modular monolith built with Python and FastAPI**. It is
designed to start simple and be split into separate services later only if
scale or team boundaries actually require it.

> **Status:** Early scaffold (Phase 0 in progress). The Docker setup, core
> configuration, database layer, and Alembic baseline are in place. Domain
> models, auth flows, and business endpoints are next.

## Documentation

| Document | What it covers |
|---|---|
| [`docs/PLAN.md`](docs/PLAN.md) | Full system plan: vision, domain model, architecture, API design, business rules, roadmap |
| [`docs/IMPLEMENTED.md`](docs/IMPLEMENTED.md) | What is implemented right now, including verification notes and known gaps |
| [`docs/NEXT_PLAN.md`](docs/NEXT_PLAN.md) | Step-by-step next work, ordered tasks, acceptance criteria, and open decisions |

## Tech Stack

| Concern | Choice |
|---|---|
| Language | Python 3.12+ (Docker image uses 3.13) |
| Framework | FastAPI |
| Validation | Pydantic v2 + pydantic-settings |
| ORM | SQLAlchemy 2.0 (async) |
| Driver | asyncpg |
| Migrations | Alembic |
| Database | PostgreSQL 16 |
| Cache / queues | Redis 7 (service ready, not wired into app yet) |
| Auth utilities | Argon2 password hashing (`pwdlib`) + JWT (`pyjwt`) |
| Tooling | pip / venv, ruff, pytest, Docker Compose |

## Project Structure

```
.
├── app/
│   ├── main.py                 # FastAPI app factory + lifespan
│   ├── api/                    # HTTP layer only (routers, dependencies, wiring)
│   │   ├── health.py           # /health/live and /health/ready
│   │   ├── router.py           # aggregates all v1 routers
│   │   └── v1/
│   │       ├── tenants/        # router placeholder
│   │       ├── users/          # router placeholder
│   │       ├── catalog/        # router placeholder
│   │       ├── inventory/      # router placeholder
│   │       ├── procurement/    # router placeholder
│   │       ├── transfers/      # router placeholder
│   │       ├── integrations/   # router placeholder
│   │       └── reporting/      # router placeholder
│   ├── core/                   # settings, security helpers
│   │   ├── config.py
│   │   └── security.py
│   ├── db/                     # engine, sessions, declarative base
│   │   ├── base.py
│   │   └── session.py
│   ├── modules/                # business logic layer (empty placeholders for now)
│   │   ├── tenants/
│   │   ├── users/
│   │   ├── catalog/
│   │   ├── inventory/
│   │   ├── procurement/
│   │   ├── transfers/
│   │   ├── integrations/
│   │   └── reporting/
│   └── shared/                 # base models, pagination, mixins (placeholder)
├── migrations/                 # Alembic environment
│   ├── env.py
│   ├── script.py.mako
│   └── versions/
├── docs/                       # planning and tracking docs
├── alembic.ini
├── docker-compose.yml
├── Dockerfile
├── .env.example
├── .dockerignore
├── .gitignore
└── pyproject.toml
```

### Layering Rules

- **`app/api/`** is the HTTP layer only: routers, auth/permission dependencies,
  request parsing, and response wiring. No business logic or direct DB queries.
- **`app/modules/`** is the domain layer: models, schemas, services, and
  repositories. `api/` calls into `modules/`.
- **`app/db/`** owns the engine, session factory, session dependency, pooling
  limits, and declarative base.
- **`app/core/`** holds settings, security helpers, and error handling.
- **`app/shared/`** holds reusable base models, pagination helpers, and mixins.

## Getting Started

### Prerequisites

- Docker Desktop (for the containerized stack)
- Python 3.12+ (only needed if running the API outside Docker)

### 1. Configure environment

```bash
cp .env.example .env
```

Update `SECRET_KEY` and the database credentials before using anything beyond
local development.

### 2. Run with Docker Compose

```bash
docker compose up --build
```

This starts:

| Service | Port | Description |
|---|---|---|
| `api` | `8000` | FastAPI app with hot reload (source mounted into the container) |
| `db` | `5432` | PostgreSQL 16, persisted in the `postgres_data` volume |
| `redis` | `6379` | Redis 7, ready for caching/queues once the app uses it |

Useful URLs:

- Swagger UI: <http://localhost:8000/docs>
- ReDoc: <http://localhost:8000/redoc>
- Liveness: <http://localhost:8000/health/live>
- Readiness: <http://localhost:8000/health/ready>

Stop everything with `docker compose down` (add `-v` to drop the database
volume too).

### 3. Run locally without Docker

```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS / Linux
source .venv/bin/activate

pip install -e ".[dev]"
cp .env.example .env          # make sure PostgreSQL is reachable at the configured host/port
uvicorn app.main:app --reload
```

### 4. Database migrations

Alembic is configured to read the database URL from app settings
(`settings.database_url`). The `versions/` folder is empty for now, so there are
no revisions to apply yet. Once models are added:

```bash
alembic revision --autogenerate -m "describe change"
alembic upgrade head
```

## Configuration

All settings live in `app/core/config.py` and can be overridden with
environment variables or a `.env` file. See `.env.example` for the full list.

| Variable | Default | Purpose |
|---|---|---|
| `PROJECT_NAME` | `Inventory Ecosystem API` | API title shown in docs |
| `VERSION` | `0.1.0` | API version |
| `ENVIRONMENT` | `development` | Deployment environment label |
| `DEBUG` | `true` | Debug flag |
| `SECRET_KEY` | `change-me-in-production` | JWT signing key — change this |
| `ALGORITHM` | `HS256` | JWT algorithm |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | `15` | Access token lifetime |
| `POSTGRES_USER` | `inventory` | Database user |
| `POSTGRES_PASSWORD` | `inventory` | Database password |
| `POSTGRES_HOST` | `localhost` | Database host (`db` inside Compose) |
| `POSTGRES_PORT` | `5432` | Database port |
| `POSTGRES_DB` | `inventory` | Database name |
| `DB_POOL_SIZE` | `5` | SQLAlchemy pool size |
| `DB_MAX_OVERFLOW` | `10` | Extra pool connections allowed |
| `DB_ECHO` | `false` | Log SQL statements |
| `REDIS_URL` | `redis://localhost:6379/0` | Redis connection string |

## API Overview

Base path for versioned endpoints: `/api/v1`.

**Implemented**

| Method | Path | Description |
|---|---|---|
| `GET` | `/health/live` | Process is up |
| `GET` | `/health/ready` | Process is up and PostgreSQL answers `SELECT 1` |

**Planned modules** (routers wired, endpoints to be added): tenants, users,
catalog, inventory, procurement, transfers, integrations, reporting.

See [`docs/PLAN.md`](docs/PLAN.md) for the full domain model, business rules
(immutable stock ledger, no negative stock by default, tenant isolation, RBAC),
and the draft endpoint list.

## Development

```bash
ruff check .                 # lint
ruff format .                # format (optional)
pytest                       # tests (none added yet)
```

Dev dependencies are declared in the `dev` optional dependency group in
`pyproject.toml`.

## Roadmap (summary)

| Phase | Focus | Status |
|---|---|---|
| Phase 0 | Scaffold, Docker, config, DB layer, Alembic, health checks, auth/RBAC, CI | In progress |
| Phase 1 | Tenants, products, locations, stock ledger, adjustments | Planned |
| Phase 2 | Suppliers, purchase orders, transfers, reservations, reports | Planned |
| Phase 3 | API keys, webhooks, background jobs, audit log, hardening | Planned |
| Phase 4 | E-commerce/POS connectors, reorder points, costing, analytics | Planned |

Detailed next tasks are in [`docs/NEXT_PLAN.md`](docs/NEXT_PLAN.md).
