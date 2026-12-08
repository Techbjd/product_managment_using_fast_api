# Product Management API

FastAPI + PostgreSQL product catalogue with categories, subcategories, validation,
pagination, consistent errors, and Alembic migrations.

## Features

- Create, read, update, and delete products.
- Search products by name (case-insensitive substring).
- Filter by category or subcategory (case-insensitive).
- Paginated product and category listings (`limit` max 100, `offset`).
- Server-side validation with Pydantic v2.
- Nested category tree: `category -> subcategory -> product`.
- Consistent error envelope for every failure.
- Request ids, access logs, and security headers.
- Optional API-key protection for write endpoints.
- Database constraints, foreign-key indexes, and timezone-aware timestamps.
- Alembic migrations; the runtime app user cannot run DDL.
- Pytest suite with transaction rollback (no leftover test data).

## Stack

| Layer | Technology |
| --- | --- |
| API | FastAPI 0.165, Uvicorn |
| Validation | Pydantic v2, pydantic-settings |
| ORM | SQLAlchemy 2.1 (typed `Mapped` models) |
| Database | PostgreSQL 15 |
| Migrations | Alembic |
| Tests | pytest, httpx TestClient |

## Project layout

```
.
├── server/
│   ├── main.py                 # create_app() composition root
│   ├── dependencies.py         # shared FastAPI dependencies (API key)
│   ├── exception.py            # domain errors + HTTP handlers
│   ├── config/
│   │   ├── config.py           # typed settings
│   │   └── db/database.py      # engine, session, Base, get_db
│   ├── models/                 # SQLAlchemy models
│   ├── schemas/                # Pydantic request/response DTOs
│   ├── repositories/           # query-only data access
│   ├── services/               # business rules
│   ├── routes/                 # HTTP endpoints
│   └── middleware/             # request id, timing, logging, headers
├── alembic/                    # migrations
├── tests/                      # pytest suite
├── init_db.sql                 # Docker bootstrap: schema, role, grants
├── seed.py                     # fake catalogue data
├── docker-compose.yml
└── requirements.txt
```

See [ARCHITECTURE.md](ARCHITECTURE.md) for the layer rules and request flow.

## Setup

### 1. Start PostgreSQL

```bash
docker compose up -d db
```

The container exposes PostgreSQL on host port `5433` and runs `init_db.sql`
only when the data volume is empty. It creates the `prod` schema, the
`product_app` runtime role, and default DML grants.

### 2. Install dependencies

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
```

### 3. Configure environment

```bash
cp .env.example .env
```

Edit `.env` if needed. Required values:

| Variable | Purpose |
| --- | --- |
| `DATABASE_URL` | Runtime URL (DML-only `product_app` user). |
| `MIGRATION_DATABASE_URL` | Privileged URL used only by Alembic. |
| `SECRET_KEY` | Application secret. |
| `API_KEY` | If non-empty, write endpoints require `X-API-Key`. |
| `BACKEND_CORS_ORIGINS` | Comma-separated allowed origins. |

### 4. Run migrations

```bash
alembic upgrade head
```

Alembic uses `MIGRATION_DATABASE_URL` when set, otherwise `DATABASE_URL`.
The app user must never be used for migrations.

### 5. Seed fake data (optional)

```bash
python seed.py --reset 200
```

### 6. Run the API

```bash
uvicorn server.main:app --reload
```

- Docs: <http://127.0.0.1:8000/docs>
- Health: <http://127.0.0.1:8000/health>

## API

Base path: `/api/v1`

| Method | Path | Description |
| --- | --- | --- |
| `GET` | `/products` | List products. Query: `search`, `category`, `subcategory`, `limit`, `offset`. |
| `POST` | `/products` | Create a product. |
| `GET` | `/products/{id}` | Get one product. |
| `PUT` | `/products/{id}` | Partial update; send at least one field. |
| `DELETE` | `/products/{id}` | Delete a product (`204`). |
| `GET` | `/categories` | List categories with subcategories. Query: `limit`, `offset`. |
| `POST` | `/categories` | Create a category. |
| `POST` | `/categories/{id}/subcategories` | Create a subcategory. |
| `GET` | `/health` | Database-backed health check. |

### Example

```bash
curl -X POST http://127.0.0.1:8000/api/v1/products \
  -H "Content-Type: application/json" \
  -H "X-API-Key: your-key-if-configured" \
  -d '{"name": "Wireless Keyboard", "subcategory_id": 1, "price": 49.99, "stock": 20}'
```

### Pagination

`limit` defaults to `20` for products and `50` for categories, is capped at
`100`, and `offset` defaults to `0`. Results are ordered by id (products) or
name (categories) for deterministic paging.

### Error format

Every error uses one envelope:

```json
{
  "error": {
    "code": "not_found",
    "message": "Product with id 42 was not found"
  }
}
```

Validation errors add `details`:

```json
{
  "error": {
    "code": "validation_error",
    "message": "Invalid request",
    "details": [{"loc": ["body", "price"], "msg": "Input should be greater than or equal to 0", "type": "greater_than_equal"}]
  }
}
```

Status codes: `200`, `201`, `204`, `401`, `404`, `409`, `422`, `500`, `503`.

## Tests

```bash
pytest
```

The suite runs against the real PostgreSQL database but wraps each test in an
outer transaction with savepoints, so repository commits are rolled back.

## Migrations

```bash
alembic revision --autogenerate -m "describe change"
alembic upgrade head
alembic downgrade -1
alembic current
```

Review autogenerated files before committing. The app role has no `CREATE`
privilege on `prod`, so migrations must run with `MIGRATION_DATABASE_URL`.

## Docker API (optional)

```bash
docker compose --profile app up --build
```

Inside Compose the API connects to host `db:5432`. Run migrations once:

```bash
docker compose --profile app run --rm app alembic upgrade head
```

## Notes

- Prices are stored as `NUMERIC(10, 2)` and returned as decimal strings
  (`"19.99"`) to avoid floating-point rounding.
- Timestamps are timezone-aware (`TIMESTAMPTZ`) and stored in UTC.
- `SQL_ECHO=true` logs SQL; keep it off in production.
