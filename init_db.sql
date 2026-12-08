-- ==========================================
-- PostgreSQL bootstrap: schema, role, grants.
-- Table DDL is owned by Alembic migrations.
-- Runs automatically only on an empty Docker volume.
-- ==========================================

-- 1. Schema
CREATE SCHEMA IF NOT EXISTS prod;

-- 2. Application role (PostgreSQL has no CREATE ROLE IF NOT EXISTS)
DO $$
BEGIN
    IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname = 'product_app') THEN
        CREATE ROLE product_app LOGIN PASSWORD 'product_app_secure';
    END IF;
END
$$;

-- 3. Connect + use the schema, but never create objects in it.
GRANT CONNECT ON DATABASE product_management TO product_app;
GRANT USAGE ON SCHEMA prod TO product_app;
REVOKE CREATE ON SCHEMA prod FROM product_app;

-- 4. Future tables/sequences created by the migration user are usable by the app.
ALTER DEFAULT PRIVILEGES IN SCHEMA prod
    GRANT SELECT, INSERT, UPDATE, DELETE ON TABLES TO product_app;
ALTER DEFAULT PRIVILEGES IN SCHEMA prod
    GRANT USAGE, SELECT ON SEQUENCES TO product_app;

-- 5. Make unqualified names resolve to the prod schema.
ALTER USER product_app SET search_path TO prod;

-- 6. Confirmation
SELECT '✅ Database bootstrap complete!' AS status;
SELECT 'App user: product_app (DML only)' AS user_type;
SELECT 'Migrations: run `alembic upgrade head` with the privileged URL' AS next_step;
