"""Cross-cutting API behaviour tests."""

from fastapi.testclient import TestClient

from server.config.config import settings
from tests.helpers import create_product, create_subcategory


def test_health(client: TestClient) -> None:
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_root(client: TestClient) -> None:
    response = client.get("/")

    assert response.status_code == 200
    assert "message" in response.json()


def test_not_found_error_shape(client: TestClient) -> None:
    response = client.get("/api/v1/products/999999")

    assert response.status_code == 404
    body = response.json()
    assert body["error"]["code"] == "not_found"
    assert "message" in body["error"]


def test_request_id_header_is_echoed(client: TestClient) -> None:
    response = client.get("/health", headers={"X-Request-ID": "test-request-id"})

    assert response.headers["X-Request-ID"] == "test-request-id"


def test_api_key_is_enforced_when_configured(
    client: TestClient, monkeypatch
) -> None:
    # Arrange data while the key is disabled (the default).
    _, subcategory_id, _, _ = create_subcategory(client)
    created = create_product(client, subcategory_id)
    monkeypatch.setattr(settings, "API_KEY", "secret-key")

    denied = client.put(f"/api/v1/products/{created['id']}", json={"stock": 5})
    allowed = client.put(
        f"/api/v1/products/{created['id']}",
        json={"stock": 5},
        headers={"X-API-Key": "secret-key"},
    )

    assert denied.status_code == 401
    assert denied.json()["error"]["code"] == "unauthorized"
    assert allowed.status_code == 200
