"""Product business rules."""

from __future__ import annotations

from server.exception import ProductNotFound, SubcategoryNotFound
from server.models.product import Product
from server.repositories.base import CategoryRepository, ProductRepository
from server.schemas.product import ProductCreate, ProductUpdate


class ProductService:
    """Application service for product use-cases.

    Args:
        repo: Product data-access implementation.
        category_repo: Category data-access implementation used to validate
            that a product's subcategory exists.
    """

    def __init__(
        self,
        repo: ProductRepository,
        category_repo: CategoryRepository,
    ) -> None:
        self.repo = repo
        self.category_repo = category_repo

    def list(
        self,
        search: str | None = None,
        category: str | None = None,
        subcategory: str | None = None,
        limit: int = 20,
        offset: int = 0,
    ) -> list[Product]:
        """Return a filtered, paginated list of products."""
        return self.repo.list(search, category, subcategory, limit, offset)

    def get(self, product_id: int) -> Product:
        """Return one product.

        Raises:
            ProductNotFound: If ``product_id`` does not exist.
        """
        product = self.repo.get(product_id)
        if product is None:
            raise ProductNotFound(product_id)
        return product

    def create(self, data: ProductCreate) -> Product:
        """Create a product after validating its subcategory.

        Raises:
            SubcategoryNotFound: If ``data.subcategory_id`` does not exist.
        """
        self._ensure_subcategory(data.subcategory_id)
        return self.repo.add(data.model_dump())

    def update(self, product_id: int, data: ProductUpdate) -> Product:
        """Apply a partial update to a product.

        Raises:
            ProductNotFound: If ``product_id`` does not exist.
            SubcategoryNotFound: If the new subcategory does not exist.
        """
        product = self.get(product_id)
        if data.subcategory_id is not None:
            self._ensure_subcategory(data.subcategory_id)
        return self.repo.update(product, data.model_dump(exclude_unset=True))

    def delete(self, product_id: int) -> None:
        """Delete a product.

        Raises:
            ProductNotFound: If ``product_id`` does not exist.
        """
        product = self.get(product_id)
        self.repo.delete(product)

    def _ensure_subcategory(self, subcategory_id: int) -> None:
        """Raise when the subcategory does not exist."""
        if self.category_repo.get_subcategory(subcategory_id) is None:
            raise SubcategoryNotFound(subcategory_id)
