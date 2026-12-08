"""Category and subcategory endpoint tests."""

from fastapi.testclient import TestClient

from tests.helpers import create_subcategory, unique


def test_list_categories(client: TestClient) -> None:
    response = client.get("/api/v1/categories", params={"limit": 5})

    assert response.status_code == 200
    assert len(response.json()) <= 5
    assert "subcategories" in response.json()[0]


def test_create_category(client: TestClient) -> None:
    name = unique("Category")
    response = client.post("/api/v1/categories", json={"name": name})

    assert response.status_code == 201
    assert response.json()["name"] == name


def test_duplicate_category_returns_409(client: TestClient) -> None:
    name = unique("Duplicate")
    assert client.post("/api/v1/categories", json={"name": name}).status_code == 201

    response = client.post("/api/v1/categories", json={"name": name})

    assert response.status_code == 409
    assert response.json()["error"]["code"] == "conflict"


def test_create_subcategory(client: TestClient) -> None:
    category_id, subcategory_id, _, subcategory_name = create_subcategory(client)

    assert subcategory_id > 0
    assert subcategory_name


def test_subcategory_for_missing_category_returns_404(client: TestClient) -> None:
    response = client.post(
        "/api/v1/categories/999999/subcategories", json={"name": "Nope"}
    )

    assert response.status_code == 404
    assert response.json()["error"]["code"] == "not_found"


def test_duplicate_subcategory_returns_409(client: TestClient) -> None:
    category_id, _, _, subcategory_name = create_subcategory(client)

    response = client.post(
        f"/api/v1/categories/{category_id}/subcategories",
        json={"name": subcategory_name},
    )

    assert response.status_code == 409
    assert response.json()["error"]["code"] == "conflict"
