"""Category and subcategory business rules."""

from __future__ import annotations

from server.exception import CategoryNotFound, DuplicateError
from server.models.category import Category, Subcategory
from server.repositories.base import CategoryRepository


class CategoryService:
    """Application service for category use-cases.

    Args:
        repo: Category data-access implementation.
    """

    def __init__(self, repo: CategoryRepository) -> None:
        self.repo = repo

    def list(self, limit: int = 50, offset: int = 0) -> list[Category]:
        """Return categories with their subcategories."""
        return self.repo.list(limit, offset)

    def create(self, name: str) -> Category:
        """Create a category.

        Raises:
            DuplicateError: If the name already exists.
        """
        if self.repo.get_by_name(name):
            raise DuplicateError(f"Category {name!r} already exists")
        return self.repo.add(name)

    def add_subcategory(self, category_id: int, name: str) -> Subcategory:
        """Create a subcategory under an existing category.

        Raises:
            CategoryNotFound: If ``category_id`` does not exist.
            DuplicateError: If the subcategory name already exists in the
                category.
        """
        category = self.repo.get(category_id)
        if category is None:
            raise CategoryNotFound(category_id)
        if self.repo.subcategory_exists_for_category(category_id, name):
            raise DuplicateError(
                f"Subcategory {name!r} already exists in category {category.name!r}"
            )
        return self.repo.add_subcategory(category, name)
