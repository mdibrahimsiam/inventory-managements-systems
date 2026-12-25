# Implemented So Far

> Last updated: 2026-12-25
> Status: initial project scaffold complete — no business features yet.

This document tracks what actually exists in the repository right now. If a
feature is only planned, it is listed under "Not implemented yet" rather than
described as done.

## 1. Repository & Tooling

- **Project metadata:** `pyproject.toml` with project name, version, Python
  requirement (`>=3.12`), runtime dependencies, and a `dev` optional group
  (`pytest`, `pytest-asyncio`, `httpx`, `ruff`).
- **Runtime dependencies declared:** FastAPI, uvicorn, pydantic-settings,
  SQLAlchemy (asyncio extra), asyncpg, Alembic, pwdlib (argon2 extra), PyJWT,
  redis.
- **Code quality config:** ruff (line length 100, target py312, rules
  `E, F, I, UP, B`) and pytest (`asyncio_mode = "auto"`, tests in `tests/`).
- **Git ignore rules:** Python caches, virtualenvs, `.env`, tool caches, IDE/OS
  files.
- **Git history:** initial scaffold committed on `main`.

## 2. Docker & Local Environment

- **`Dockerfile`**
  - Base image: `python:3.13-slim`.
  - Installs the package from `pyproject.toml` in a separate cache-friendly
    layer.
  - Runs `uvicorn app.main:app --host 0.0.0.0 --port 8000`.
  - Uses `PYTHONDONTWRITEBYTECODE=1` and `PYTHONUNBUFFERED=1`.
- **`docker-compose.yml`**
  - `api` service: builds the image, runs uvicorn with `--reload`, mounts the
    repo into `/app`, maps port `8000`, waits for `db` and `redis` to be
    healthy, points `POSTGRES_HOST` to `db` and `REDIS_URL` to the redis
    service.
  - `db` service: `postgres:16-alpine`, credentials and database from env (with
    defaults), port `5432` published, persistent `postgres_data` volume,
    `pg_isready` healthcheck.
  - `redis` service: `redis:7-alpine`, port `6379` published, `redis-cli ping`
    healthcheck.
  - `.env` is optional for Compose (falls back to defaults when missing).
- **`.env.example`** with documented defaults for app, PostgreSQL, and Redis
  settings.
- **`.dockerignore`** keeps git metadata, virtualenvs, caches, docs, tests, and
  env files out of the build context.

## 3. Application Core

- **`app/core/config.py`**
  - `Settings(BaseSettings)` loads from environment / `.env`.
  - App settings: project name, version, API prefix (`/api/v1`), environment,
    debug, JWT secret/algorithm/token expiry.
  - PostgreSQL settings plus connection pool size, overflow, and echo flag.
  - `REDIS_URL` setting.
  - `database_url` property builds the `postgresql+asyncpg://...` URL.
  - `get_settings()` is `lru_cache`d; module exposes a shared `settings`
    instance.
- **`app/core/security.py`**
  - Argon2 password hashing and verification via `pwdlib`.
  - `create_access_token(subject, expires_minutes=None)` signs an HS256 JWT
    with `sub` and `exp`.
  - `decode_access_token(token)` verifies and decodes a token.
  - Helpers exist but are not wired into any auth endpoints yet.

## 4. Database Layer

- **`app/db/base.py`**
  - SQLAlchemy 2.0 `DeclarativeBase` subclass `Base`.
  - Deterministic constraint naming convention for indexes, unique, check,
    foreign key, and primary key constraints so Alembic diffs stay stable.
- **`app/db/session.py`**
  - Single async engine created from `settings.database_url` with
    `pool_pre_ping`, configurable `pool_size` / `max_overflow`, and `echo`.
  - `AsyncSessionLocal` (`async_sessionmaker`) with `expire_on_commit=False`
    and `autoflush=False`.
  - `get_db()` async generator dependency: yields a session per request and
    rolls back on exceptions.
- **`app/db/__init__.py`** re-exports `Base`, `AsyncSessionLocal`, `engine`, and
  `get_db`.

## 5. Alembic Baseline

- **`alembic.ini`** configured with `script_location = migrations`.
- **`migrations/env.py`**
  - Reads the database URL from `settings.database_url`.
  - Uses async migrations through `async_engine_from_config` (required for
    asyncpg).
  - Supports offline mode and online mode.
  - Targets `Base.metadata`.
- **`migrations/script.py.mako`** standard revision template.
- **`migrations/versions/`** exists (`.gitkeep`) but contains **no migration
  revisions** yet because there are no models.

## 6. API Skeleton

- **`app/main.py`**
  - `create_app()` factory builds the FastAPI app using settings for title and
    version.
  - Lifespan disposes the database engine on shutdown.
  - Includes health router at root and the aggregated v1 router under
    `/api/v1`.
- **`app/api/health.py`**
  - `GET /health/live` → `{"status": "ok"}`.
  - `GET /health/ready` → executes `SELECT 1` on a fresh session and returns
    `{"status": "ready"}`.
- **`app/api/router.py`**
  - Imports each v1 module router directly and mounts it on a single
    `api_router`.
- **`app/api/v1/<module>/router.py`** placeholders for:
  - `tenants` (`/tenants`)
  - `users` (`/users`)
  - `catalog` (`/catalog`)
  - `inventory` (`/inventory`)
  - `procurement` (`/procurement`)
  - `transfers` (`/transfers`)
  - `integrations` (`/integrations`)
  - `reporting` (`/reporting`)
  - Each is an empty `APIRouter` with prefix and tag only.
- **`app/modules/<module>/__init__.py`** placeholders for the business logic
  layer of the same eight modules.
- **`app/shared/__init__.py`** placeholder for shared base models, pagination,
  and mixins.

## 7. Documentation

- **`README.md`** — project overview, stack, structure, setup (Docker and
  local), configuration reference, API status, roadmap summary.
- **`docs/PLAN.md`** — full system plan (vision, goals, actors, domain model,
  architecture, tech stack, API conventions/endpoints, business rules, security,
  observability, testing strategy, roadmap, open questions).
- **`docs/IMPLEMENTED.md`** — this file.
- **`docs/NEXT_PLAN.md`** — ordered next steps and acceptance criteria.

## 8. Verification Performed

- `docker compose config --quiet` → passes (Compose file is valid).
- Python syntax compile of `app/` and `migrations/` → passes.
- Local install in a virtual environment (`pip install -e ".[dev]"`) → passes.
- App import check: `app.main:app` loads with FastAPI 0.168.4 and exposes
  `/health/live` and `/health/ready` in the OpenAPI schema.
- `ruff check .` → all checks passed.
- **Not verified:** `docker compose build` / `docker compose up` could not be
  run because the Docker daemon was not running on this machine. The Compose
  file and Dockerfile are untested against an actual daemon start.
- **No automated tests exist yet.**

## 9. Known Gaps / Not Implemented Yet

- No SQLAlchemy models or database tables, and therefore no migration
  revisions.
- No auth endpoints (register, login, refresh) and no FastAPI auth
  dependencies; security helpers exist but are unused.
- No business endpoints for any of the eight modules.
- No tenant isolation middleware/helpers, RBAC, audit logging, or rate limiting.
- No request ID middleware, structured JSON logging, or global exception
  handlers.
- Redis is running in Compose but not used by the application code.
- No test files, no CI workflow, and no seed/demo data.
- No error response envelope yet; validation errors still use FastAPI defaults.
- Default secrets and DB credentials are development-only placeholders.
- Docker build/runtime has not been exercised with the Docker daemon running.

## 10. Notes for Maintainers

- Repository-local git identity is set to the original commit author. Adjust it
  if you commit under a different name/email.
- Existing scaffold commit is local and has not been pushed to `origin/main`.
- A local `.venv/` was used for verification and is gitignored.
