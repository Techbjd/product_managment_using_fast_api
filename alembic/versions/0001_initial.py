"""Initial schema: categories, subcategories, products.

Revision ID: 0001_initial
Revises:
Create Date: 2026-12-02
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0001_initial"
down_revision: str | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Create the initial product catalogue schema."""
    op.execute("CREATE SCHEMA IF NOT EXISTS prod")

    op.create_table(
        "categories",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("name", sa.String(length=50), nullable=False),
        sa.PrimaryKeyConstraint("id", name="categories_pkey"),
        sa.UniqueConstraint("name", name="categories_name_key"),
        schema="prod",
    )

    op.create_table(
        "subcategories",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("category_id", sa.Integer(), nullable=False),
        sa.Column("name", sa.String(length=50), nullable=False),
        sa.ForeignKeyConstraint(
            ["category_id"],
            ["prod.categories.id"],
            name="subcategories_category_id_fkey",
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id", name="subcategories_pkey"),
        sa.UniqueConstraint(
            "category_id", "name", name="subcategories_category_id_name_key"
        ),
        schema="prod",
    )

    op.create_table(
        "products",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("name", sa.String(length=100), nullable=False),
        sa.Column("price", sa.Numeric(precision=10, scale=2), nullable=False),
        sa.Column("stock", sa.Integer(), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(),
            server_default=sa.text("now()"),
            nullable=True,
        ),
        sa.Column("subcategory_id", sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(
            ["subcategory_id"],
            ["prod.subcategories.id"],
            name="fk_products_subcategory",
        ),
        sa.PrimaryKeyConstraint("id", name="products_pkey"),
        schema="prod",
    )

    # The bootstrap script may not have run; grant DML if the app role exists.
    op.execute(
        """
        DO $$
        BEGIN
            IF EXISTS (SELECT FROM pg_roles WHERE rolname = 'product_app') THEN
                GRANT SELECT, INSERT, UPDATE, DELETE
                    ON ALL TABLES IN SCHEMA prod TO product_app;
                GRANT USAGE, SELECT
                    ON ALL SEQUENCES IN SCHEMA prod TO product_app;
            END IF;
        END
        $$;
        """
    )


def downgrade() -> None:
    """Drop the catalogue tables."""
    op.drop_table("products", schema="prod")
    op.drop_table("subcategories", schema="prod")
    op.drop_table("categories", schema="prod")
