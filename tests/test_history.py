"""Search history endpoints."""
from backend.services.history_service import record_search
from tests.conftest import OTHER_USER, TEST_USER


def _seed(db):
    record_search(db, TEST_USER, "postgraduate scholarship", "english", {}, 3, "param2")
    record_search(db, TEST_USER, "उच्च शिक्षणासाठी शिष्यवृत्ती", "marathi", {"state": "Maharashtra"}, 2, "param2")
    record_search(db, OTHER_USER, "other user", "auto", {}, 0, "param2")


def test_list_history(client, db):
    _seed(db)
    items = client.get("/api/v1/history", params={"user_id": TEST_USER}).json()
    assert [i["query"] for i in items] == ["उच्च शिक्षणासाठी शिष्यवृत्ती", "postgraduate scholarship"]
    assert items[0]["filters"] == {"state": "Maharashtra"} and items[0]["language"] == "marathi"


def test_delete_one(client, db):
    _seed(db)
    items = client.get("/api/v1/history", params={"user_id": TEST_USER}).json()
    hid = items[0]["id"]
    assert client.delete(f"/api/v1/history/{hid}", params={"user_id": OTHER_USER}).status_code == 404
    assert client.delete(f"/api/v1/history/{hid}", params={"user_id": TEST_USER}).status_code == 200
    assert len(client.get("/api/v1/history", params={"user_id": TEST_USER}).json()) == 1


def test_clear(client, db):
    _seed(db)
    r = client.delete("/api/v1/history", params={"user_id": TEST_USER})
    assert r.status_code == 200 and r.json()["deleted"] == 2
    assert client.get("/api/v1/history", params={"user_id": TEST_USER}).json() == []
    assert len(client.get("/api/v1/history", params={"user_id": OTHER_USER}).json()) == 1


def test_history_requires_valid_user(client):
    assert client.get("/api/v1/history").status_code == 422
    assert client.delete("/api/v1/history", params={"user_id": "x"}).status_code == 422
