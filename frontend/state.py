"""Session state helpers: anonymous user id, navigation, compare tray."""
from __future__ import annotations

import re
import uuid

import streamlit as st

PAGES = ["Discover", "Saved", "Compare", "Reminders", "History", "About"]
DISCOVER, SAVED, COMPARE, REMINDERS, HISTORY, ABOUT = PAGES
MAX_COMPARE = 3
_UID_RE = re.compile(r"^[A-Za-z0-9_-]{8,64}$")


def get_user_id() -> str:
    """Anonymous id: kept in session state and the URL (?uid=...) so it survives a page refresh.
    This is NOT authentication — anyone with the link sees the same saved items."""
    uid = st.session_state.get("user_id")
    if not uid:
        qp = st.query_params.get("uid")
        uid = qp if qp and _UID_RE.match(qp) else uuid.uuid4().hex
        st.session_state["user_id"] = uid
    if st.query_params.get("uid") != uid:
        st.query_params["uid"] = uid
    return uid


def init_state() -> None:
    defaults = {
        "compare_ids": [],
        "detail_id": None,
        "q_text": "",
        "q_lang": "Auto",
        "f_state": "All",
        "f_level": "All",
        "f_category": "All",
        "f_income": None,
        "f_verified": False,
        "f_open": False,
        "pending_search": False,
        "last_search": None,
        "browse_page": 1,
        "ui_lang": "en",
    }
    for k, v in defaults.items():
        st.session_state.setdefault(k, v)
    # Re-assign widget-backed values so they survive while the Discover page is not rendered.
    for k in ("ui_lang", "q_text", "q_lang", "f_state", "f_level", "f_category", "f_income", "f_verified", "f_open"):
        st.session_state[k] = st.session_state[k]


def go_to(page: str) -> None:
    """Request navigation; app.py applies it with st.switch_page at the top of the next run."""
    st.session_state["_goto"] = page


def add_to_compare(sid: str) -> str | None:
    ids: list[str] = st.session_state["compare_ids"]
    if sid in ids:
        return "Already in your comparison list."
    if len(ids) >= MAX_COMPARE:
        return f"You can compare up to {MAX_COMPARE} scholarships. Remove one first."
    ids.append(sid)
    return None


def remove_from_compare(sid: str) -> None:
    ids: list[str] = st.session_state["compare_ids"]
    if sid in ids:
        ids.remove(sid)
