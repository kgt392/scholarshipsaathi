"""Bookmarks and comparison endpoints."""
from tests.conftest import OTHER_USER, TEST_USER


def test_bookmark_lifecycle(client, seeded_db):
    r = client.post("/api/v1/bookmarks", json={"user_id": TEST_USER, "scholarship_id": "test-pg-merit"})
    assert r.status_code == 201
    assert r.json()["scholarship"]["id"] == "test-pg-merit"
    # idempotent
    r2 = client.post("/api/v1/bookmarks", json={"user_id": TEST_USER, "scholarship_id": "test-pg-merit"})
    assert r2.status_code == 200 and r2.json()["id"] == r.json()["id"]

    client.post("/api/v1/bookmarks", json={"user_id": TEST_USER, "scholarship_id": "test-phd-fellowship"})
    items = client.get("/api/v1/bookmarks", params={"user_id": TEST_USER}).json()
    assert {b["scholarship_id"] for b in items} == {"test-pg-merit", "test-phd-fellowship"}
    # isolation between sessions
    assert client.get("/api/v1/bookmarks", params={"user_id": OTHER_USER}).json() == []

    d = client.delete("/api/v1/bookmarks/test-pg-merit", params={"user_id": TEST_USER})
    assert d.status_code == 200 and d.json()["deleted"] == 1
    assert client.delete("/api/v1/bookmarks/test-pg-merit", params={"user_id": TEST_USER}).status_code == 404
    items = client.get("/api/v1/bookmarks", params={"user_id": TEST_USER}).json()
    assert [b["scholarship_id"] for b in items] == ["test-phd-fellowship"]


def test_bookmark_unknown_scholarship(client, seeded_db):
    r = client.post("/api/v1/bookmarks", json={"user_id": TEST_USER, "scholarship_id": "nope"})
    assert r.status_code == 404


def test_bookmark_invalid_user_id(client, seeded_db):
    assert client.post("/api/v1/bookmarks", json={"user_id": "bad id!", "scholarship_id": "test-pg-merit"}).status_code == 422
    assert client.get("/api/v1/bookmarks", params={"user_id": "short"}).status_code == 422
    assert client.get("/api/v1/bookmarks").status_code == 422


def test_compare_two(client, seeded_db):
    r = client.post("/api/v1/compare", json={"scholarship_ids": ["test-pg-merit", "test-phd-fellowship"]})
    assert r.status_code == 200
    body = r.json()
    assert [s["id"] for s in body["scholarships"]] == ["test-pg-merit", "test-phd-fellowship"]
    rows = {row["field"]: row for row in body["rows"]}
    assert rows["name"]["differs"] is True
    assert rows["verification_status"]["differs"] is False  # both verified
    assert rows["income_criteria"]["values"][1] is None
    assert rows["income_criteria"]["differs"] is True  # known vs unknown counts as a difference


def test_compare_three(client, seeded_db):
    ids = ["test-pg-merit", "test-phd-fellowship", "test-school-girls"]
    r = client.post("/api/v1/compare", json={"scholarship_ids": ids})
    assert r.status_code == 200
    assert all(len(row["values"]) == 3 for row in r.json()["rows"])


def test_compare_validation(client, seeded_db):
    assert client.post("/api/v1/compare", json={"scholarship_ids": ["test-pg-merit"]}).status_code == 422
    four = ["test-pg-merit", "test-phd-fellowship", "test-school-girls", "x"]
    assert client.post("/api/v1/compare", json={"scholarship_ids": four}).status_code == 422
    dup = ["test-pg-merit", "test-pg-merit"]
    assert client.post("/api/v1/compare", json={"scholarship_ids": dup}).status_code == 422
    unknown = ["test-pg-merit", "nope"]
    assert client.post("/api/v1/compare", json={"scholarship_ids": unknown}).status_code == 404
