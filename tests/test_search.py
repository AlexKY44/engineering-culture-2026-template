from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)


def test_search_is_case_insensitive():
    storage.clear()
    client.post("/items", json={"title": "Аудиторія А-101"})
    client.post("/items", json={"title": "Семінар"})

    response = client.get("/items", params={"q": "аУдИтОр"})

    assert response.status_code == 200
    assert [item["title"] for item in response.json()] == ["Аудиторія А-101"]


def test_search_with_status_filter():
    storage.clear()
    client.post("/items", json={"title": "Аудиторія А-101", "status": "new"})
    client.post("/items", json={"title": "Аудиторія А-102", "status": "done"})
    client.post("/items", json={"title": "Семінар", "status": "done"})

    response = client.get("/items", params={"q": "аудиторія", "status": "done"})

    assert response.status_code == 200
    assert [item["title"] for item in response.json()] == ["Аудиторія А-102"]


def test_empty_search_returns_all_items():
    storage.clear()
    client.post("/items", json={"title": "Перша"})
    client.post("/items", json={"title": "Друга"})

    response = client.get("/items", params={"q": ""})

    assert response.status_code == 200
    assert response.json() == client.get("/items").json()


def test_search_with_sorting():
    storage.clear()
    client.post("/items", json={"title": "Аудиторія А-101"})
    client.post("/items", json={"title": "Аудиторія А-102"})

    response = client.get("/items", params={"q": "аудиторія", "sort": "-created_at"})

    assert response.status_code == 200
    assert [item["title"] for item in response.json()] == [
        "Аудиторія А-102",
        "Аудиторія А-101",
    ]
