# Next Plan

> Last updated: 2026-12-25
> Starting point: scaffold commit `c9d28a0` (Docker, core config, DB layer,
> Alembic baseline, health endpoints).

This is the working plan for what to build next. It picks up from
[`IMPLEMENTED.md`](IMPLEMENTED.md) and follows the phases in
[`PLAN.md`](PLAN.md). Each step is small enough to finish and commit on its
own.

## Before Starting: Decisions Needed

These are still open from `PLAN.md` §13. If there is no preference, use the
recommended defaults below and move on.

| # | Question | Recommended default to unblock work |
|---|---|---|
| 1 | Scale (tenants, SKUs, movements/day) | Assume small-to-medium; no queues in MVP |
| 2 | Product variants at launch | Flatten to SKU-level `Product` for now |
| 3 | Reservations in MVP | Yes, but keep it simple (`reserved` quantity + release) |
| 4 | First external integration | Generic webhook/API-key first, Shopify/WooCommerce later |
| 5 | Inventory valuation in MVP | No; design movement rows so costing can be added later |
| 6 | Deployment target | Local Docker first; keep containers cloud-ready |
| 7 | Repository layout | Keep this single-repo modular monolith |

## Milestone A — Finish Phase 0 Foundations

Goal: a clean, testable, runnable backend skeleton with auth working.

### A1. Verify Docker stack end to end
- Start Docker Desktop and run `docker compose up --build`.
- Confirm `api` starts, `/health/live` and `/health/ready` respond 200, and the
  db/redis healthchecks pass.
- Fix any Dockerfile/Compose issues found.

**Done when:** `docker compose up --build` works from a clean checkout and
`curl http://localhost:8000/health/ready` returns `{"status":"ready"}`.

### A2. Error handling + logging
- Add `app/core/exceptions.py` with app exception types (not found, conflict,
  permission denied, validation) and handlers.
- Standard error shape: `{ "error": { "code", "message", "details" } }`.
- Add a request-ID middleware and structured (JSON) logging in development and
  production modes.
- Add logging configuration for startup/shutdown.

**Done when:** unknown routes/errors return the standard envelope with a
request ID; logs are JSON lines with request IDs.

### A3. Shared base models + pagination
- Add `app/shared/base_model.py`: UUID primary key, `created_at`, `updated_at`,
  and a tenant mixin (`tenant_id`) for tenant-scoped tables.
- Add `app/shared/pagination.py`: `limit`/`offset` query params and a generic
  page response (`items`, `total`, `limit`, `offset`).

**Done when:** unit tests cover pagination params and the models are reusable
by modules.

### A4. Identity: models + first migration
- `app/modules/tenants/models.py`: `Tenant`.
- `app/modules/users/models.py`: `User`, `Membership` (tenant + user + role),
  `RefreshToken` (hashed, rotating).
- Register models in `app/db/base.py` import path so Alembic can see them.
- Generate first Alembic revision and apply it.

**Done when:** `alembic upgrade head` creates the tables from an empty database
and `alembic downgrade base` removes them cleanly.

### A5. Auth endpoints + dependencies
- Schemas/services/repositories for users and tenants.
- Endpoints under `/api/v1`:
  - `POST /auth/register`
  - `POST /auth/login`
  - `POST /auth/refresh`
  - `GET /users/me`
  - `GET/POST/PATCH /users` (admin only for now)
- FastAPI dependencies: `get_current_user`, `get_current_tenant`,
  `require_permission(...)`.
- RBAC skeleton with role → permission map (`owner`, `admin`,
  `inventory_manager`, `warehouse_staff`, `viewer`).
- Wire `app/core/security.py` helpers into these flows; store refresh tokens
  hashed.

**Done when:** integration tests cover register → login → refresh → `/users/me`
and an unauthorized request is rejected with the standard error shape.

### A6. Test harness
- Add `tests/conftest.py` with async test client and a test database strategy
  (Docker Postgres or testcontainers).
- Add first unit + integration tests for config, health, and auth.
- Add coverage threshold target for the identity module.

**Done when:** `pytest` runs green locally and in CI.

### A7. CI pipeline
- Add GitHub Actions workflow: install deps, `ruff check .`, `pytest`,
  `alembic upgrade head` check against a Postgres service container.
- Use the `dev` optional dependency group.

**Done when:** workflow passes on push/PR.

## Milestone B — Core Inventory (Phase 1)

Goal: products, locations, and a trustworthy stock ledger.

### B1. Catalog module
- `Product` model and CRUD (soft delete, `sku` unique per tenant, price stored
  as integer minor units + currency).
- `app/api/v1/catalog/router.py` endpoints from `PLAN.md` §7.
- `GET /products/by-sku/{sku}`.

**Done when:** CRUD tests pass and soft-deleted products are hidden by default
but still queryable for history.

### B2. Locations
- `Location` model (supports parent/child nesting), CRUD, soft delete.
- Routed under inventory API.

### B3. Stock ledger + balances
- `StockItem` (product, location, `on_hand`, `reserved`, `version`).
- `StockMovement` (immutable, reasons: receipt, sale, transfer_out,
  transfer_in, adjustment, return).
- `InventoryService.record_movement(...)` updates balance and writes ledger row
  in one transaction; rejects negative stock unless `allow_negative_stock`.
- `GET /stock`, `GET /stock/{product_id}/{location_id}`,
  `POST /stock/movements` (idempotency key), `GET /stock/movements`.
- `POST /stock/adjustments` creates adjustment movements.

**Done when:** tests prove balances match ledger sums, negative stock is
blocked by default, movements cannot be edited, and concurrent updates don't
lose writes (optimistic locking on `version`).

## Milestone C — Procurement & Transfers (Phase 2)

### C1. Suppliers + purchase orders
- Supplier CRUD, purchase order + lines, statuses (`draft`, `ordered`,
  `partially_received`, `received`, `cancelled`).
- `POST /purchase-orders/{id}/receive` creates `receipt` movements and respects
  ordered vs received quantities (unless `over_receive`).

### C2. Stock transfers
- Transfer + lines, statuses (`draft`, `in_transit`, `received`, `cancelled`).
- `ship` creates `transfer_out`; `receive` creates `transfer_in`.
- Basic reservation support for in-transit quantities.

### C3. Reports
- `GET /reports/stock-summary`, `/reports/low-stock`,
  `/reports/movements-summary`.

**Done when:** integration tests cover the full PO receive and transfer
ship/receive flows.

## Milestone D — Integrations & Hardening (Phase 3)

- API keys (hashed at rest, prefix-identifiable, scoped, revocable).
- Webhook subscriptions + background delivery (ARQ or Celery with Redis).
- Audit log on all writes.
- Rate limiting on auth endpoints.
- Idempotency store for stock-mutating endpoints.
- Seed/demo script and final API docs polish.

## Milestone E — Ecosystem Expansion (Phase 4)

- E-commerce/POS connectors (start with generic webhook, then Shopify or
  WooCommerce based on priority).
- Reorder points and auto-purchase suggestions.
- Barcode lookup endpoints.
- FIFO / weighted-average inventory valuation.
- Analytics and event streaming.

## Immediate Order of Work

1. Run `docker compose up --build` and confirm the stack is healthy (A1).
2. Add shared base models + pagination (A3).
3. Add tenant/user/membership models and the first Alembic migration (A4).
4. Add auth endpoints and RBAC dependencies (A5).
5. Add error handling/logging (A2) and tests (A6).
6. Add CI workflow (A7).
7. Start Catalog and the stock ledger (B1–B3).

## Suggested Commit Breakdown

Small, focused commits work best here:

1. `Add exception handlers, request IDs, and JSON logging`
2. `Add shared base models and pagination helpers`
3. `Add tenant, user, and membership models with first migration`
4. `Add auth endpoints with JWT and RBAC dependencies`
5. `Add test harness and initial health/auth tests`
6. `Add CI workflow for lint, tests, and migrations`

## Definition of Done for the Next Milestone

- `docker compose up --build` works from a fresh clone with only `.env` copied.
- Auth flow works end to end with tests.
- First Alembic migration applies and rolls back cleanly.
- `pytest`, `ruff check .`, and the CI workflow are green.
- `README.md`, `IMPLEMENTED.md`, and this file are updated to match reality.
