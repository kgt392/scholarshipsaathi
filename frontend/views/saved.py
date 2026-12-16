"""Saved scholarships (bookmarks stored in the backend database)."""
import streamlit as st

from frontend.i18n import t

from frontend import api_client as api
from frontend.components.cards import empty_state, scholarship_card, page_header
from frontend.state import DISCOVER, go_to


def render() -> None:
    page_header(t('pg.saved.t'), t('pg.saved.s'), 'bookmark')
    with st.spinner("Loading your saved scholarships…"):
        res = api.list_bookmarks(st.session_state["user_id"])
    if not res.ok:
        st.error(res.error)
        return
    items = res.data or []
    if not items:
        empty_state("🔖", "Nothing saved yet", "Tap “Save” on any scholarship to keep it here for later.")
        st.button("Discover scholarships", on_click=go_to, args=(DISCOVER,), type="primary")
        return
    st.caption(f"{len(items)} saved scholarship{'s' if len(items) != 1 else ''}")
    ids = {b["scholarship_id"] for b in items}
    for b in items:
        scholarship_card(b["scholarship"], key=f"sv_{b['scholarship_id']}", saved_ids=ids)
