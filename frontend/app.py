"""ScholarshipSaathi — Streamlit frontend.

Run from the project root:   streamlit run frontend/app.py
The backend must be running:  uvicorn backend.main:app --reload
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import streamlit as st  # noqa: E402

st.set_page_config(page_title="ScholarshipSaathi — Find scholarships in your language", page_icon="🎓",
                   layout="wide", initial_sidebar_state="expanded")

from frontend.components.cards import detail_dialog, show_flashes  # noqa: E402
from frontend.state import (  # noqa: E402
    ABOUT, COMPARE, DISCOVER, HISTORY, REMINDERS, SAVED, get_user_id, init_state,
)
from frontend.i18n import UI_LANGS, t  # noqa: E402
from frontend.styles import inject_css  # noqa: E402
from frontend.views import about, compare, discover, history, reminders, saved  # noqa: E402

inject_css()
init_state()
get_user_id()
show_flashes()

# (page key, view, nav text key, material icon, url path)
_PAGE_SPECS = [
    (DISCOVER, discover.render, "nav.discover", ":material/travel_explore:", "discover"),
    (SAVED, saved.render, "nav.saved", ":material/bookmark:", "saved"),
    (COMPARE, compare.render, "nav.compare", ":material/compare_arrows:", "compare"),
    (REMINDERS, reminders.render, "nav.reminders", ":material/notifications:", "reminders"),
    (HISTORY, history.render, "nav.history", ":material/history:", "history"),
    (ABOUT, about.render, "nav.about", ":material/info:", "about"),
]
pages = {
    key: st.Page(view, title=key, icon=icon, url_path=url, default=(key == DISCOVER))
    for key, view, title, icon, url in _PAGE_SPECS
}
nav = st.navigation(list(pages.values()), position="hidden")

goto = st.session_state.pop("_goto", None)
if goto in pages and pages[goto] is not nav:
    st.switch_page(pages[goto])

# ---------------------------------------------------------------- sidebar
with st.sidebar:
    st.markdown(
        '<div class="ss-brand"><span class="ss-logo">🎓</span><div><div class="ss-brand-name">ScholarshipSaathi</div>'
        f'<div class="ss-tagline">{t("tagline")}</div></div></div>',
        unsafe_allow_html=True,
    )
    st.markdown(f'<div class="ss-nav-label">{t("nav.menu")}</div>', unsafe_allow_html=True)
    n_cmp = len(st.session_state["compare_ids"])
    current_url = next((u for k, _v, _t, _i, u in _PAGE_SPECS if pages[k] is nav), "discover")
    # Highlight the current page (page links carry no "active" marker of their own).
    st.markdown(f"<style>.st-key-nav_{current_url} [data-testid='stPageLink-NavLink']{{"
                "background:linear-gradient(90deg,rgba(94,234,212,.18),rgba(129,140,248,.10));"
                "box-shadow:inset 0 0 0 1px rgba(255,255,255,.07);}}"
                f".st-key-nav_{current_url} [data-testid='stPageLink-NavLink']::before{{transform:scaleY(1)!important;}}"
                f".st-key-nav_{current_url} [data-testid='stPageLink-NavLink'] *{{color:#fff!important;font-weight:700!important;}}"
                "</style>", unsafe_allow_html=True)
    with st.container(key="ss_nav"):
        for key, _view, title, icon, url in _PAGE_SPECS:
            label = f"{t(title)}  ·  {n_cmp}/3" if key == COMPARE and n_cmp else t(title)
            with st.container(key=f"nav_{url}"):
                st.page_link(pages[key], label=label, icon=icon)
    st.markdown(
        f'<div class="ss-side-foot">{t("side.foot")}</div>',
        unsafe_allow_html=True,
    )

# ---------------------------------------------------------------- page
# ---------------------------------------------------------------- top bar: app language (every page)
with st.container(key="ss_topbar", horizontal=True, horizontal_alignment="right", vertical_alignment="center"):
    st.markdown(f'<div class="ss-top-lang"><span class="material-symbols-rounded">translate</span>{t("nav.lang")}</div>',
                unsafe_allow_html=True)
    st.segmented_control(t("nav.lang"), list(UI_LANGS), format_func=UI_LANGS.get, key="ui_lang",
                         label_visibility="collapsed")

nav.run()

detail_id = st.session_state.pop("detail_id", None)
st.session_state["detail_id"] = None
if detail_id:
    detail_dialog(detail_id)
