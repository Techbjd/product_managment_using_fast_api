"""Hardening: timezone-aware timestamps, updated_at, FK indexes, checks.

Revision ID: 0002_hardening
Revises: 0001_initial
Create Date: 2026-12-02
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0002_hardening"
down_revision: str | None = "0001_initial"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Apply production hardening to the catalogue schema."""
    # 1. Timezone-aware timestamps.
    op.alter_column(
        "products",
        "created_at",
        existing_type=sa.DateTime(),
        type_=sa.DateTime(timezone=True),
        existing_nullable=True,
        postgresql_using="created_at AT TIME ZONE 'UTC'",
        schema="prod",
    )
    op.add_column(
        "products",
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        schema="prod",
    )

    # 2. Foreign-key indexes (Postgres does not create these automatically).
    op.create_index(
        "ix_products_subcategory_id",
        "products",
        ["subcategory_id"],
        schema="prod",
    )
    op.create_index(
        "ix_subcategories_category_id",
        "subcategories",
        ["category_id"],
        schema="prod",
    )

    # 3. Database-level guards in addition to Pydantic validation.
    op.create_check_constraint(
        "ck_products_price_non_negative",
        "products",
        "price >= 0",
        schema="prod",
    )
    op.create_check_constraint(
        "ck_products_stock_non_negative",
        "products",
        "stock >= 0",
        schema="prod",
    )

    # 4. The runtime app user must not be able to run DDL.
    op.execute("REVOKE CREATE ON SCHEMA prod FROM product_app")


def downgrade() -> None:
    """Revert the hardening changes."""
    op.drop_constraint(
        "ck_products_stock_non_negative", "products", schema="prod", type_="check"
    )
    op.drop_constraint(
        "ck_products_price_non_negative", "products", schema="prod", type_="check"
    )
    op.drop_index("ix_subcategories_category_id", table_name="subcategories", schema="prod")
    op.drop_index("ix_products_subcategory_id", table_name="products", schema="prod")
    op.drop_column("products", "updated_at", schema="prod")
    op.alter_column(
        "products",
        "created_at",
        existing_type=sa.DateTime(timezone=True),
        type_=sa.DateTime(),
        existing_nullable=True,
        schema="prod",
    )
    op.execute("GRANT CREATE ON SCHEMA prod TO product_app")
