from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_partial_update():
    response = client.post(
        "/items",
        json={
            "title": "Test booking",
            "description": "Room 101",
        },
    )

    assert response.status_code == 201
    item_id = response.json()["id"]

    response = client.patch(
        f"/items/{item_id}",
        json={"status": "done"},
    )

    assert response.status_code == 200
    assert response.json()["status"] == "done"
    assert response.json()["title"] == "Test booking"
    assert response.json()["description"] == "Room 101"


def test_update_missing_item():
    response = client.patch(
        "/items/999999",
        json={"status": "done"},
    )

    assert response.status_code == 404
