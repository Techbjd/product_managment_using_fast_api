"""Pydantic DTOs for product requests and responses."""

from __future__ import annotations

from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field, model_validator


class CategoryRef(BaseModel):
    """Minimal category representation nested in a product response."""

    id: int
    name: str

    model_config = ConfigDict(from_attributes=True)


class SubcategoryRef(BaseModel):
    """Minimal subcategory representation nested in a product response."""

    id: int
    name: str
    category: CategoryRef

    model_config = ConfigDict(from_attributes=True)


class ProductBase(BaseModel):
    """Fields shared by product create and response models."""

    name: str = Field(min_length=1, max_length=100, description="Product name.")
    subcategory_id: int = Field(description="Id of an existing subcategory.")
    price: Decimal = Field(
        ge=0,
        decimal_places=2,
        description="Unit price; stored as NUMERIC(10, 2).",
    )
    stock: int = Field(ge=0, description="Units currently in stock.")


class ProductCreate(ProductBase):
    """Payload for creating a product."""


class ProductUpdate(BaseModel):
    """Payload for a partial product update."""

    name: str | None = Field(default=None, min_length=1, max_length=100)
    subcategory_id: int | None = None
    price: Decimal | None = Field(default=None, ge=0, decimal_places=2)
    stock: int | None = Field(default=None, ge=0)

    @model_validator(mode="after")
    def require_at_least_one_field(self) -> "ProductUpdate":
        """Reject an empty update body instead of silently doing nothing."""
        if not self.model_fields_set:
            raise ValueError("At least one field must be provided")
        return self


class ProductResponse(ProductBase):
    """Product returned by the API, including its category tree."""

    id: int
    created_at: datetime | None = None
    updated_at: datetime | None = None
    subcategory: SubcategoryRef

    model_config = ConfigDict(from_attributes=True)
