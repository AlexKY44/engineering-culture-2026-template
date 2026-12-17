from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_create_rejects_long_description():
    response = client.post(
        "/items",
        json={"title": "Test booking", "description": "a" * 1001},
    )

    assert response.status_code == 422


def test_update_rejects_long_description():
    response = client.post("/items", json={"title": "Test booking"})
    item_id = response.json()["id"]

    response = client.patch(
        f"/items/{item_id}",
        json={"description": "a" * 1001},
    )

    assert response.status_code == 422
