"""SQLAlchemy implementation of the category repository."""

from __future__ import annotations

from sqlalchemy.orm import Session, selectinload

from server.models.category import Category, Subcategory


class SQLAlchemyCategoryRepository:
    """Query-only data access for categories and subcategories.

    Args:
        db: Request-scoped SQLAlchemy session.
    """

    def __init__(self, db: Session) -> None:
        self.db = db

    def list(self, limit: int = 50, offset: int = 0) -> list[Category]:
        """Return categories ordered by name with subcategories loaded."""
        return (
            self.db.query(Category)
            .options(selectinload(Category.subcategories))
            .order_by(Category.name)
            .offset(offset)
            .limit(limit)
            .all()
        )

    def get(self, category_id: int) -> Category | None:
        """Return a category by id, or ``None``."""
        return self.db.get(Category, category_id)

    def get_by_name(self, name: str) -> Category | None:
        """Return a category by exact name, or ``None``."""
        return self.db.query(Category).filter(Category.name == name).first()

    def add(self, name: str) -> Category:
        """Insert and return a category."""
        category = Category(name=name)
        self.db.add(category)
        self.db.commit()
        self.db.refresh(category)
        return category

    def add_subcategory(self, category: Category, name: str) -> Subcategory:
        """Insert a subcategory under ``category`` and return it."""
        subcategory = Subcategory(category_id=category.id, name=name)
        self.db.add(subcategory)
        self.db.commit()
        self.db.refresh(subcategory)
        return subcategory

    def get_subcategory(self, subcategory_id: int) -> Subcategory | None:
        """Return a subcategory by id, or ``None``."""
        return self.db.get(Subcategory, subcategory_id)

    def subcategory_exists_for_category(self, category_id: int, name: str) -> bool:
        """Return whether ``name`` already exists in the category."""
        return (
            self.db.query(Subcategory)
            .filter(
                Subcategory.category_id == category_id,
                Subcategory.name == name,
            )
            .first()
            is not None
        )
