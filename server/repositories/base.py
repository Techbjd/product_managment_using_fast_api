"""Repository contracts used by the service layer."""

from typing import Protocol

from server.models.category import Category, Subcategory
from server.models.product import Product


class ProductRepository(Protocol):
    """Data-access contract for products."""

    def get(self, product_id: int) -> Product | None:
        """Return a product by id, or ``None``."""
        ...

    def list(
        self,
        search: str | None = None,
        category: str | None = None,
        subcategory: str | None = None,
        limit: int = 20,
        offset: int = 0,
    ) -> list[Product]:
        """Return a filtered, paginated product list."""
        ...

    def add(self, data: dict) -> Product:
        """Insert and return a product."""
        ...

    def update(self, product: Product, data: dict) -> Product:
        """Apply ``data`` to ``product`` and return the refreshed row."""
        ...

    def delete(self, product: Product) -> None:
        """Delete ``product``."""
        ...


class CategoryRepository(Protocol):
    """Data-access contract for categories and subcategories."""

    def list(self, limit: int = 50, offset: int = 0) -> list[Category]:
        """Return categories with their subcategories eager-loaded."""
        ...

    def get(self, category_id: int) -> Category | None:
        """Return a category by id, or ``None``."""
        ...

    def get_by_name(self, name: str) -> Category | None:
        """Return a category by exact name, or ``None``."""
        ...

    def add(self, name: str) -> Category:
        """Insert and return a category."""
        ...

    def add_subcategory(self, category: Category, name: str) -> Subcategory:
        """Insert a subcategory under ``category`` and return it."""
        ...

    def get_subcategory(self, subcategory_id: int) -> Subcategory | None:
        """Return a subcategory by id, or ``None``."""
        ...

    def subcategory_exists_for_category(self, category_id: int, name: str) -> bool:
        """Return whether ``name`` already exists in the category."""
        ...
