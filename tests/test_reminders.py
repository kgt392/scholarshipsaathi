"""Deadline reminders."""
from datetime import date, timedelta

from tests.conftest import OTHER_USER, TEST_USER

from backend.services.reminder_service import _state


def _post(client, **kw):
    return client.post("/api/v1/reminders", json={"user_id": TEST_USER, **kw})


def test_days_before_deadline(client, seeded_db):
    r = _post(client, scholarship_id="test-pg-merit", days_before=7)
    assert r.status_code == 201
    body = r.json()
    deadline = date.today() + timedelta(days=30)
    assert body["deadline_date"] == deadline.isoformat()
    assert body["reminder_date"] == (deadline - timedelta(days=7)).isoformat()
    assert body["state"] == "upcoming"
    assert body["days_until_deadline"] == 30
    assert body["days_until_reminder"] == 23


def test_custom_date_without_deadline(client, seeded_db):
    d = (date.today() + timedelta(days=5)).isoformat()
    r = _post(client, scholarship_id="test-school-girls", custom_date=d, note="check docs")
    assert r.status_code == 201
    assert r.json()["deadline_date"] is None and r.json()["note"] == "check docs"


def test_days_before_requires_deadline(client, seeded_db):
    r = _post(client, scholarship_id="test-school-girls", days_before=3)
    assert r.status_code == 422
    assert "custom" in r.json()["detail"].lower()


def test_validation_errors(client, seeded_db):
    past = (date.today() - timedelta(days=1)).isoformat()
    assert _post(client, scholarship_id="test-pg-merit", custom_date=past).status_code == 422
    after = (date.today() + timedelta(days=45)).isoformat()
    assert _post(client, scholarship_id="test-pg-merit", custom_date=after).status_code == 422
    assert _post(client, scholarship_id="test-pg-merit").status_code == 422  # neither option
    both = (date.today() + timedelta(days=2)).isoformat()
    assert _post(client, scholarship_id="test-pg-merit", days_before=1, custom_date=both).status_code == 422
    assert _post(client, scholarship_id="test-pg-merit", days_before=5).status_code == 422  # not 1/3/7
    assert _post(client, scholarship_id="nope", days_before=1).status_code == 404


def test_duplicate_reminder(client, seeded_db):
    assert _post(client, scholarship_id="test-pg-merit", days_before=1).status_code == 201
    assert _post(client, scholarship_id="test-pg-merit", days_before=1).status_code == 422


def test_list_and_delete(client, seeded_db):
    a = _post(client, scholarship_id="test-pg-merit", days_before=7).json()
    _post(client, scholarship_id="test-pg-merit", days_before=1)
    items = client.get("/api/v1/reminders", params={"user_id": TEST_USER}).json()
    assert len(items) == 2
    assert items[0]["reminder_date"] <= items[1]["reminder_date"]
    assert items[0]["scholarship_name"] == "Test Postgraduate Merit Scholarship"
    assert client.get("/api/v1/reminders", params={"user_id": OTHER_USER}).json() == []
    # another user cannot delete it
    assert client.delete(f"/api/v1/reminders/{a['id']}", params={"user_id": OTHER_USER}).status_code == 404
    assert client.delete(f"/api/v1/reminders/{a['id']}", params={"user_id": TEST_USER}).status_code == 200
    assert len(client.get("/api/v1/reminders", params={"user_id": TEST_USER}).json()) == 1


def test_state_calculation():
    today = date(2026, 12, 15)
    assert _state(date(2026, 12, 20), date(2026, 12, 31), today) == "upcoming"
    assert _state(date(2026, 12, 15), date(2026, 12, 31), today) == "due_today"
    assert _state(date(2026, 12, 10), date(2026, 12, 31), today) == "overdue"
    assert _state(date(2026, 12, 1), date(2026, 12, 5), today) == "deadline_passed"
    assert _state(date(2026, 12, 20), None, today) == "upcoming"
