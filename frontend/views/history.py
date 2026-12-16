"""Search history (stored in the backend)."""
from datetime import datetime

import streamlit as st

from frontend.i18n import t

from frontend import api_client as api
from frontend.components.cards import e, empty_state, flash, pill, page_header
from frontend.state import DISCOVER, go_to
from frontend.views.discover import LANGUAGES

_FILTER_KEYS = {"state": "f_state", "education_level": "f_level", "category": "f_category"}


def _fmt_time(ts: str) -> str:
    try:
        return datetime.fromisoformat(ts.replace("Z", "+00:00")).astimezone().strftime("%d %b %Y, %I:%M %p")
    except ValueError:
        return ts


def _search_again(h: dict) -> None:
    ss = st.session_state
    ss["q_text"] = h["query"]
    lang = next((l for l in LANGUAGES if l.lower() == (h.get("language") or "auto")), "Auto")
    ss["q_lang"] = lang
    f = h.get("filters") or {}
    for api_key, ss_key in _FILTER_KEYS.items():
        ss[ss_key] = f.get(api_key) or "All"
    ss["f_income"] = f.get("max_family_income_inr")
    ss["f_verified"] = bool(f.get("verified_only"))
    ss["f_open"] = bool(f.get("open_only"))
    ss["pending_search"] = True
    go_to(DISCOVER)


def _delete(hid: int) -> None:
    res = api.delete_history(st.session_state["user_id"], hid)
    flash("ok", "Removed from history.") if res.ok else flash("err", res.error)


def _clear() -> None:
    res = api.clear_history(st.session_state["user_id"])
    flash("ok", "Search history cleared.") if res.ok else flash("err", res.error)


def render() -> None:
    page_header(t('pg.hist.t'), t('pg.hist.s'), 'history')
    with st.spinner("Loading history…"):
        res = api.list_history(st.session_state["user_id"])
    if not res.ok:
        st.error(res.error)
        return
    items = res.data or []
    if not items:
        empty_state("🕘", "No searches yet", "Your smart searches will appear here.")
        st.button("Start searching", on_click=go_to, args=(DISCOVER,), type="primary")
        return

    top1, top2 = st.columns([3, 1])
    top1.caption(f"{len(items)} recent search{'es' if len(items) != 1 else ''}")
    with top2.popover("🗑 Clear all", width="stretch"):
        st.write("Delete your entire search history?")
        st.button("Yes, clear history", on_click=_clear, type="primary", key="hist_clear")

    for h in items:
        with st.container(border=True):
            c1, c2, c3 = st.columns([5, 1.3, 1])
            f = h.get("filters") or {}
            fl = "".join(pill(f"{k.replace('_', ' ')}: {v}", "indigo") for k, v in f.items())
            mode_pill = pill("mock test mode", "amber") if h.get("search_mode") == "mock" else ""
            c1.markdown(
                f'<div class="ss-card-title">“{e(h["query"])}”</div>'
                f'<div class="ss-card-auth">🕒 {e(_fmt_time(h["created_at"]))} · 🌐 {e((h.get("language") or "auto").title())}'
                f' · {h["result_count"]} result{"s" if h["result_count"] != 1 else ""}</div>{fl}{mode_pill}',
                unsafe_allow_html=True)
            c2.button("🔁 Search again", key=f"ha_{h['id']}", on_click=_search_again, args=(h,), width="stretch")
            c3.button("🗑", key=f"hd_{h['id']}", on_click=_delete, args=(h["id"],), width="stretch", help="Remove")
