import csv
import io

from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)


def test_summary_counts_statuses():
    storage.clear()
    client.post("/items", json={"title": "Перший"})
    client.post("/items", json={"title": "Другий"})

    assert client.get("/reports/summary").json()["new"] == 2


def test_export_contains_every_item(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    storage.clear()

    titles = ['Аудиторія, "А-101"', "Друга аудиторія"]

    for title in titles:
        response = client.post("/items", json={"title": title})
        assert response.status_code == 201

    response = client.get("/reports/export.csv")

    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/csv")

    rows = list(csv.DictReader(io.StringIO(response.text)))

    assert [row["title"] for row in rows] == titles
    assert (tmp_path / "exports" / "items.csv").exists()


def test_export_rejects_path_traversal(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    storage.clear()

    response = client.get(
        "/reports/export.csv",
        params={"filename": "../outside.csv"},
    )

    assert not (tmp_path / "outside.csv").exists()
    assert response.status_code == 422


def test_export_rejects_absolute_path(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    storage.clear()

    target = tmp_path / "outside.csv"

    response = client.get(
        "/reports/export.csv",
        params={"filename": str(target)},
    )

    assert not target.exists()
    assert response.status_code == 422
