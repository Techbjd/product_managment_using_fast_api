"""HTTP routes for products."""

from __future__ import annotations

from fastapi import APIRouter, Depends, Query, status

from server.config.db.database import get_db
from server.dependencies import require_api_key
from server.repositories.category_repository import SQLAlchemyCategoryRepository
from server.repositories.product_repository import SQLAlchemyProductRepository
from server.schemas.product import ProductCreate, ProductResponse, ProductUpdate
from server.services.product_services import ProductService

router = APIRouter(prefix="/products", tags=["products"])


def get_service(db=Depends(get_db)) -> ProductService:
    """Build a :class:`ProductService` with its repositories."""
    return ProductService(
        SQLAlchemyProductRepository(db),
        SQLAlchemyCategoryRepository(db),
    )


@router.post(
    "",
    response_model=ProductResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a product",
    dependencies=[Depends(require_api_key)],
)
def create_product(
    data: ProductCreate,
    service: ProductService = Depends(get_service),
) -> ProductResponse:
    """Create a product under an existing subcategory."""
    return service.create(data)


@router.get("", response_model=list[ProductResponse], summary="List products")
def list_products(
    search: str | None = Query(
        default=None,
        description="Case-insensitive substring match on the product name.",
    ),
    category: str | None = Query(
        default=None,
        description="Exact category name (case-insensitive).",
    ),
    subcategory: str | None = Query(
        default=None,
        description="Exact subcategory name (case-insensitive).",
    ),
    limit: int = Query(
        default=20,
        ge=1,
        le=100,
        description="Maximum number of products to return.",
    ),
    offset: int = Query(
        default=0,
        ge=0,
        description="Number of products to skip.",
    ),
    service: ProductService = Depends(get_service),
) -> list[ProductResponse]:
    """List products with optional search, filters, and pagination."""
    return service.list(search, category, subcategory, limit, offset)


@router.get(
    "/{product_id}",
    response_model=ProductResponse,
    summary="Get one product",
)
def get_product(
    product_id: int,
    service: ProductService = Depends(get_service),
) -> ProductResponse:
    """Return a single product by id."""
    return service.get(product_id)


@router.put(
    "/{product_id}",
    response_model=ProductResponse,
    summary="Update a product",
    dependencies=[Depends(require_api_key)],
)
def update_product(
    product_id: int,
    data: ProductUpdate,
    service: ProductService = Depends(get_service),
) -> ProductResponse:
    """Partially update a product; only provided fields change."""
    return service.update(product_id, data)


@router.delete(
    "/{product_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a product",
    dependencies=[Depends(require_api_key)],
)
def delete_product(
    product_id: int,
    service: ProductService = Depends(get_service),
) -> None:
    """Delete a product by id."""
    service.delete(product_id)
