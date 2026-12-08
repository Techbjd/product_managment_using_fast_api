"""Pydantic DTOs for category requests and responses."""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field


class CategoryBase(BaseModel):
    """Shared category/subcategory name field."""

    name: str = Field(min_length=1, max_length=50, description="Display name.")


class CategoryCreate(CategoryBase):
    """Payload for creating a category."""


class SubcategoryCreate(CategoryBase):
    """Payload for creating a subcategory."""


class SubcategoryResponse(BaseModel):
    """Subcategory returned by the API."""

    id: int
    name: str
    category_id: int

    model_config = ConfigDict(from_attributes=True)


class CategoryResponse(BaseModel):
    """Category returned by the API, including its subcategories."""

    id: int
    name: str
    subcategories: list[SubcategoryResponse] = Field(default_factory=list)

    model_config = ConfigDict(from_attributes=True)
