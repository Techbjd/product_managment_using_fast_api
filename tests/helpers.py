"""Helpers shared by API tests."""

from __future__ import annotations

import uuid

from fastapi.testclient import TestClient


def unique(prefix: str) -> str:
    """Return a short unique name to avoid collisions with seeded data."""
    return f"{prefix}{uuid.uuid4().hex[:8]}"


def create_subcategory(
    client: TestClient,
    category_name: str | None = None,
) -> tuple[int, int, str, str]:
    """Create a category + subcategory and return their ids and names."""
    category_name = category_name or unique("Cat")
    subcategory_name = unique("Sub")

    response = client.post("/api/v1/categories", json={"name": category_name})
    assert response.status_code == 201, response.text
    category_id = response.json()["id"]

    response = client.post(
        f"/api/v1/categories/{category_id}/subcategories",
        json={"name": subcategory_name},
    )
    assert response.status_code == 201, response.text
    return category_id, response.json()["id"], category_name, subcategory_name


def create_product(
    client: TestClient,
    subcategory_id: int,
    name: str | None = None,
    price: float = 19.99,
    stock: int = 10,
) -> dict:
    """Create a product and return its JSON body."""
    response = client.post(
        "/api/v1/products",
        json={
            "name": name or unique("Product"),
            "subcategory_id": subcategory_id,
            "price": price,
            "stock": stock,
        },
    )
    assert response.status_code == 201, response.text
    return response.json()
