from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_delete_item():
    response = client.post(
        "/items",
        json={"title": "Test booking"},
    )
    assert response.status_code == 201
    item_id = response.json()["id"]

    response = client.delete(f"/items/{item_id}")
    assert response.status_code == 204

    response = client.get("/items")
    assert all(
        item["id"] != item_id for item in response.json()
    )

    response = client.delete(f"/items/{item_id}")
    assert response.status_code == 404