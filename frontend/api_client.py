"""Thin HTTP client for the ScholarshipSaathi FastAPI backend.

Every call returns an ``ApiResult`` (data, error, status_code) instead of raising, so pages can
show friendly messages. The frontend never calls any AI model directly — only this backend.
"""
from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Any

import requests

BACKEND_URL = os.getenv("BACKEND_URL", "http://127.0.0.1:8000").rstrip("/")
TIMEOUT = float(os.getenv("BACKEND_TIMEOUT_SECONDS", "45"))
API = f"{BACKEND_URL}/api/v1"


@dataclass
class ApiResult:
    data: Any = None
    error: str | None = None
    status_code: int | None = None

    @property
    def ok(self) -> bool:
        return self.error is None


_FRIENDLY = {
    404: "We couldn't find that item. It may have been removed.",
    429: "The search service is busy right now. Please wait a moment and try again.",
    503: "Smart search is not available yet.",
    504: "The search service took too long to respond. Please try again.",
}


def _detail(resp: requests.Response) -> str | None:
    try:
        body = resp.json()
    except ValueError:
        return None
    detail = body.get("detail") if isinstance(body, dict) else None
    if isinstance(detail, list):  # FastAPI validation errors
        msgs = []
        for d in detail:
            loc = ".".join(str(x) for x in d.get("loc", []) if x not in ("body", "query"))
            msgs.append(f"{loc}: {d.get('msg')}" if loc else str(d.get("msg")))
        return "; ".join(msgs)
    return str(detail) if detail else None


def _request(method: str, url: str, **kwargs) -> ApiResult:
    try:
        resp = requests.request(method, url, timeout=TIMEOUT, **kwargs)
    except requests.ConnectionError:
        return ApiResult(error=(
            f"Cannot reach the ScholarshipSaathi server at {BACKEND_URL}. "
            "Start it with:  uvicorn backend.main:app --reload"
        ), status_code=0)
    except requests.Timeout:
        return ApiResult(error="The server took too long to respond. Please try again.", status_code=0)
    except requests.RequestException as exc:
        return ApiResult(error=f"Network error: {exc}", status_code=0)

    if resp.status_code >= 400:
        detail = _detail(resp)
        if resp.status_code == 422:
            msg = detail or "Some of the information entered is not valid."
        elif resp.status_code in _FRIENDLY:
            msg = _FRIENDLY[resp.status_code] + (f" ({detail})" if detail and resp.status_code != 404 else "")
            if resp.status_code == 404 and detail:
                msg = detail
        else:
            msg = detail or f"Something went wrong on the server (HTTP {resp.status_code})."
        return ApiResult(error=msg, status_code=resp.status_code)
    try:
        return ApiResult(data=resp.json(), status_code=resp.status_code)
    except ValueError:
        return ApiResult(error="The server sent an unexpected response.", status_code=resp.status_code)


def _clean(params: dict) -> dict:
    return {k: v for k, v in params.items() if v not in (None, "", False)}


# ------------------------------------------------------------------ endpoints
def health() -> ApiResult:
    return _request("GET", f"{BACKEND_URL}/health")


def search_status() -> ApiResult:
    return _request("GET", f"{API}/search/status")


def facets() -> ApiResult:
    return _request("GET", f"{API}/scholarships/facets")


def list_scholarships(page: int = 1, page_size: int = 20, filters: dict | None = None, q: str | None = None) -> ApiResult:
    params = {"page": page, "page_size": page_size, **_clean(filters or {})}
    if q:
        params["q"] = q[:100]
    return _request("GET", f"{API}/scholarships", params=params)


def get_scholarship(scholarship_id: str) -> ApiResult:
    return _request("GET", f"{API}/scholarships/{requests.utils.quote(scholarship_id, safe='')}")


def search(query: str, language: str, filters: dict, user_id: str, top_k: int = 10) -> ApiResult:
    body = {"query": query, "language": language, "filters": _clean(filters), "top_k": top_k, "user_id": user_id}
    return _request("POST", f"{API}/search", json=body)


def list_bookmarks(user_id: str) -> ApiResult:
    return _request("GET", f"{API}/bookmarks", params={"user_id": user_id})


def add_bookmark(user_id: str, scholarship_id: str) -> ApiResult:
    return _request("POST", f"{API}/bookmarks", json={"user_id": user_id, "scholarship_id": scholarship_id})


def remove_bookmark(user_id: str, scholarship_id: str) -> ApiResult:
    return _request("DELETE", f"{API}/bookmarks/{requests.utils.quote(scholarship_id, safe='')}", params={"user_id": user_id})


def compare(ids: list[str]) -> ApiResult:
    return _request("POST", f"{API}/compare", json={"scholarship_ids": ids})


def list_reminders(user_id: str) -> ApiResult:
    return _request("GET", f"{API}/reminders", params={"user_id": user_id})


def create_reminder(user_id: str, scholarship_id: str, days_before: int | None = None,
                    custom_date: str | None = None, note: str | None = None) -> ApiResult:
    body: dict[str, Any] = {"user_id": user_id, "scholarship_id": scholarship_id}
    if days_before is not None:
        body["days_before"] = days_before
    if custom_date is not None:
        body["custom_date"] = custom_date
    if note:
        body["note"] = note
    return _request("POST", f"{API}/reminders", json=body)


def delete_reminder(user_id: str, reminder_id: int) -> ApiResult:
    return _request("DELETE", f"{API}/reminders/{int(reminder_id)}", params={"user_id": user_id})


def list_history(user_id: str) -> ApiResult:
    return _request("GET", f"{API}/history", params={"user_id": user_id})


def clear_history(user_id: str) -> ApiResult:
    return _request("DELETE", f"{API}/history", params={"user_id": user_id})


def delete_history(user_id: str, history_id: int) -> ApiResult:
    return _request("DELETE", f"{API}/history/{int(history_id)}", params={"user_id": user_id})
