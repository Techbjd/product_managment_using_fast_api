"""Product endpoint tests covering the required behaviours."""

from fastapi.testclient import TestClient

from tests.helpers import create_product, create_subcategory, unique


def test_create_product(client: TestClient) -> None:
    _, subcategory_id, _, _ = create_subcategory(client)
    body = create_product(client, subcategory_id, name=unique("Widget"))

    assert body["id"] > 0
    assert body["subcategory"]["id"] == subcategory_id
    assert body["subcategory"]["category"]["name"]
    assert body["price"] == "19.99"


def test_list_products_is_paginated(client: TestClient) -> None:
    response = client.get("/api/v1/products", params={"limit": 5, "offset": 0})

    assert response.status_code == 200
    assert len(response.json()) == 5


def test_get_product(client: TestClient) -> None:
    _, subcategory_id, _, _ = create_subcategory(client)
    created = create_product(client, subcategory_id)

    response = client.get(f"/api/v1/products/{created['id']}")

    assert response.status_code == 200
    assert response.json()["id"] == created["id"]


def test_update_product(client: TestClient) -> None:
    _, subcategory_id, _, _ = create_subcategory(client)
    created = create_product(client, subcategory_id, price=10.0, stock=3)

    response = client.put(
        f"/api/v1/products/{created['id']}",
        json={"price": 12.5, "stock": 7},
    )

    assert response.status_code == 200
    assert response.json()["price"] == "12.50"
    assert response.json()["stock"] == 7


def test_delete_product(client: TestClient) -> None:
    _, subcategory_id, _, _ = create_subcategory(client)
    created = create_product(client, subcategory_id)

    assert client.delete(f"/api/v1/products/{created['id']}").status_code == 204
    assert client.get(f"/api/v1/products/{created['id']}").status_code == 404


def test_search_by_name(client: TestClient) -> None:
    _, subcategory_id, _, _ = create_subcategory(client)
    name = unique("Searchable")
    create_product(client, subcategory_id, name=name)

    response = client.get("/api/v1/products", params={"search": name.lower()})

    assert response.status_code == 200
    assert any(item["name"] == name for item in response.json())


def test_filter_by_category_case_insensitive(client: TestClient) -> None:
    category_id, subcategory_id, category_name, _ = create_subcategory(client)
    product = create_product(client, subcategory_id)

    response = client.get(
        "/api/v1/products", params={"category": category_name.lower()}
    )

    assert response.status_code == 200
    assert any(item["id"] == product["id"] for item in response.json())
    assert category_id > 0


def test_filter_by_subcategory(client: TestClient) -> None:
    _, subcategory_id, _, subcategory_name = create_subcategory(client)
    product = create_product(client, subcategory_id)

    response = client.get(
        "/api/v1/products", params={"subcategory": subcategory_name.lower()}
    )

    assert response.status_code == 200
    assert any(item["id"] == product["id"] for item in response.json())


def test_validation_rejects_negative_price(client: TestClient) -> None:
    _, subcategory_id, _, _ = create_subcategory(client)

    response = client.post(
        "/api/v1/products",
        json={
            "name": "Bad Price",
            "subcategory_id": subcategory_id,
            "price": -1,
            "stock": 1,
        },
    )

    assert response.status_code == 422
    assert response.json()["error"]["code"] == "validation_error"


def test_missing_subcategory_returns_404(client: TestClient) -> None:
    response = client.post(
        "/api/v1/products",
        json={
            "name": "Orphan",
            "subcategory_id": 999999,
            "price": 1,
            "stock": 1,
        },
    )

    assert response.status_code == 404
    assert response.json()["error"]["code"] == "not_found"


def test_empty_update_is_rejected(client: TestClient) -> None:
    _, subcategory_id, _, _ = create_subcategory(client)
    created = create_product(client, subcategory_id)

    response = client.put(f"/api/v1/products/{created['id']}", json={})

    assert response.status_code == 422
    assert response.json()["error"]["code"] == "validation_error"


def test_limit_is_capped(client: TestClient) -> None:
    response = client.get("/api/v1/products", params={"limit": 101})

    assert response.status_code == 422
