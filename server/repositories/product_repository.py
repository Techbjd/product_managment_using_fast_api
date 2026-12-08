"""SQLAlchemy implementation of the product repository."""

from __future__ import annotations

from sqlalchemy import func
from sqlalchemy.orm import Query, Session, joinedload

from server.models.category import Category, Subcategory
from server.models.product import Product


class SQLAlchemyProductRepository:
    """Query-only data access for :class:`Product`.

    Args:
        db: Request-scoped SQLAlchemy session.
    """

    def __init__(self, db: Session) -> None:
        self.db = db

    def _with_relations(self, query: Query) -> Query:
        """Eager-load subcategory and category to avoid N+1 queries."""
        return query.options(
            joinedload(Product.subcategory).joinedload(Subcategory.category)
        )

    def get(self, product_id: int) -> Product | None:
        """Return a product by id with its category tree loaded."""
        return (
            self._with_relations(self.db.query(Product))
            .filter(Product.id == product_id)
            .first()
        )

    def list(
        self,
        search: str | None = None,
        category: str | None = None,
        subcategory: str | None = None,
        limit: int = 20,
        offset: int = 0,
    ) -> list[Product]:
        """Return products filtered by name/category/subcategory.

        Args:
            search: Case-insensitive substring matched against the name.
            category: Category name (case-insensitive, exact match).
            subcategory: Subcategory name (case-insensitive, exact match).
            limit: Maximum rows to return.
            offset: Number of rows to skip.

        Returns:
            Matching products ordered deterministically by id.
        """
        query = (
            self.db.query(Product)
            .join(Product.subcategory)
            .join(Subcategory.category)
        )
        if search:
            query = query.filter(Product.name.ilike(f"%{search}%"))
        if category:
            query = query.filter(func.lower(Category.name) == category.lower())
        if subcategory:
            query = query.filter(func.lower(Subcategory.name) == subcategory.lower())
        return (
            self._with_relations(query)
            .order_by(Product.id)
            .offset(offset)
            .limit(limit)
            .all()
        )

    def add(self, data: dict) -> Product:
        """Insert a product from validated field data."""
        product = Product(**data)
        self.db.add(product)
        self.db.commit()
        self.db.refresh(product)
        return self.get(product.id)

    def update(self, product: Product, data: dict) -> Product:
        """Apply partial updates and return the refreshed product."""
        for field, value in data.items():
            setattr(product, field, value)
        self.db.commit()
        self.db.refresh(product)
        return self.get(product.id)

    def delete(self, product: Product) -> None:
        """Delete a product row."""
        self.db.delete(product)
        self.db.commit()
