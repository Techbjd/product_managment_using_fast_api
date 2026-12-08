-- ==========================================
-- LEGACY one-off migration (pre-Alembic installs only).
-- New installs use `alembic upgrade head`; do not run this afterwards.
-- One-time migration: flat category -> categories/subcategories
-- Run as the DB admin:
--   docker exec -i product_db psql -U admin -d product_management < migrate_categories.sql
-- ==========================================

BEGIN;

CREATE TABLE IF NOT EXISTS prod.categories (
    id SERIAL PRIMARY KEY,
    name VARCHAR(50) NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS prod.subcategories (
    id SERIAL PRIMARY KEY,
    category_id INTEGER NOT NULL REFERENCES prod.categories(id) ON DELETE CASCADE,
    name VARCHAR(50) NOT NULL,
    UNIQUE (category_id, name)
);

ALTER TABLE prod.products ADD COLUMN IF NOT EXISTS subcategory_id INTEGER;

-- Turn each distinct old category into a real category row
INSERT INTO prod.categories (name)
SELECT DISTINCT initcap(category) FROM prod.products
ON CONFLICT (name) DO NOTHING;

-- Give every category a fallback subcategory so existing rows can be linked
INSERT INTO prod.subcategories (category_id, name)
SELECT c.id, 'General'
FROM prod.categories c
ON CONFLICT (category_id, name) DO NOTHING;

-- Link existing products to their category's General subcategory
UPDATE prod.products p
SET subcategory_id = s.id
FROM prod.subcategories s
JOIN prod.categories c ON c.id = s.category_id
WHERE lower(p.category) = lower(c.name)
  AND p.subcategory_id IS NULL;

ALTER TABLE prod.products ALTER COLUMN subcategory_id SET NOT NULL;

ALTER TABLE prod.products DROP COLUMN IF EXISTS category;

DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM pg_constraint WHERE conname = 'fk_products_subcategory'
    ) THEN
        ALTER TABLE prod.products
            ADD CONSTRAINT fk_products_subcategory
            FOREIGN KEY (subcategory_id) REFERENCES prod.subcategories(id);
    END IF;
END
$$;

GRANT SELECT, INSERT, UPDATE, DELETE
    ON prod.categories, prod.subcategories, prod.products
    TO product_app;
GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA prod TO product_app;

COMMIT;
