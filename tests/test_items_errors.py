
from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)


def test_missing_item_returns_404():
    storage.clear()

    response = client.get("/items/999")

    assert response.status_code == 404


def test_empty_title_returns_422():
    storage.clear()

    response = client.post("/items", json={"title": ""})

    assert response.status_code == 422


def test_invalid_status_returns_422():
    storage.clear()

    response = client.post(
        "/items",
        json={"title": "Room 101", "status": "invalid"},
    )

    assert response.status_code == 422


def test_empty_storage_returns_empty_list():
    storage.clear()

    response = client.get("/items")

    assert response.status_code == 200
    assert response.json() == []
