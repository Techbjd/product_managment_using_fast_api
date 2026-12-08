"""HTTP routes for categories and subcategories."""

from __future__ import annotations

from fastapi import APIRouter, Depends, Query, status

from server.config.db.database import get_db
from server.dependencies import require_api_key
from server.repositories.category_repository import SQLAlchemyCategoryRepository
from server.schemas.category import (
    CategoryCreate,
    CategoryResponse,
    SubcategoryCreate,
    SubcategoryResponse,
)
from server.services.category_service import CategoryService

router = APIRouter(prefix="/categories", tags=["categories"])


def get_service(db=Depends(get_db)) -> CategoryService:
    """Build a :class:`CategoryService` with its repository."""
    return CategoryService(SQLAlchemyCategoryRepository(db))


@router.get("", response_model=list[CategoryResponse], summary="List categories")
def list_categories(
    limit: int = Query(
        default=50,
        ge=1,
        le=100,
        description="Maximum number of categories to return.",
    ),
    offset: int = Query(
        default=0,
        ge=0,
        description="Number of categories to skip.",
    ),
    service: CategoryService = Depends(get_service),
) -> list[CategoryResponse]:
    """List categories with their subcategories."""
    return service.list(limit, offset)


@router.post(
    "",
    response_model=CategoryResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a category",
    dependencies=[Depends(require_api_key)],
)
def create_category(
    data: CategoryCreate,
    service: CategoryService = Depends(get_service),
) -> CategoryResponse:
    """Create a top-level category."""
    return service.create(data.name)


@router.post(
    "/{category_id}/subcategories",
    response_model=SubcategoryResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a subcategory",
    dependencies=[Depends(require_api_key)],
)
def create_subcategory(
    category_id: int,
    data: SubcategoryCreate,
    service: CategoryService = Depends(get_service),
) -> SubcategoryResponse:
    """Create a subcategory under an existing category."""
    return service.add_subcategory(category_id, data.name)
