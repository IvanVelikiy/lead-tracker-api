import pytest
from fastapi.testclient import TestClient

import main

H = {"X-API-Key": "test-key"}


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setenv("DB_PATH", str(tmp_path / "test.db"))
    monkeypatch.setenv("API_KEY", "test-key")
    main.db.init_db()
    return TestClient(main.app)


def add(client, name="Anna", classification="hot"):
    return client.post(
        "/leads",
        headers=H,
        json={"name": name, "message": "Need a CRM next week", "classification": classification},
    )


def test_health(client):
    assert client.get("/health").json() == {"status": "ok"}


def test_requires_key(client):
    assert client.get("/leads").status_code == 401
    assert client.get("/leads", headers={"X-API-Key": "wrong"}).status_code == 401


def test_create_and_get(client):
    r = add(client)
    assert r.status_code == 201
    lead = r.json()
    assert lead["status"] == "new"
    assert client.get(f"/leads/{lead['id']}", headers=H).json()["name"] == "Anna"


def test_rejects_invalid_classification(client):
    assert add(client, classification="lukewarm").status_code == 422


def test_filter_by_classification(client):
    add(client, "A", "hot")
    add(client, "B", "cold")
    add(client, "C", "hot")
    r = client.get("/leads", headers=H, params={"classification": "hot"})
    assert [x["name"] for x in r.json()] == ["C", "A"]


def test_update_status(client):
    lead_id = add(client).json()["id"]
    r = client.patch(f"/leads/{lead_id}", headers=H, json={"status": "contacted"})
    assert r.json()["status"] == "contacted"
    assert client.patch("/leads/999", headers=H, json={"status": "closed"}).status_code == 404


def test_not_found(client):
    assert client.get("/leads/999", headers=H).status_code == 404


def test_stats(client):
    add(client, "A", "hot")
    add(client, "B", "hot")
    add(client, "C", "cold")
    assert client.get("/stats", headers=H).json() == {"total": 3, "hot": 2, "warm": 0, "cold": 1}
