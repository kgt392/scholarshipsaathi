"""Reusable UI pieces: badges, scholarship cards, action buttons, reminder popover, detail dialog."""
from __future__ import annotations

from datetime import date, timedelta
from html import escape

import streamlit as st

from frontend import api_client as api
from frontend.i18n import NATIVE, T, content_lang, pick_name, pick_text, t
from frontend.state import add_to_compare

DISCLAIMER = (
    "Scholarship information is provided for discovery purposes. Please verify the latest eligibility "
    "criteria and application status on the official government website before applying."
)
NOT_STATED = "Not officially stated"


# ------------------------------------------------------------------ small helpers
def e(value) -> str:
    """HTML-escape anything that goes into unsafe_allow_html markup."""
    return escape(str(value)) if value is not None else ""


def fmt_date(value: str | None) -> str | None:
    if not value:
        return None
    try:
        return date.fromisoformat(str(value)[:10]).strftime("%d %b %Y")
    except ValueError:
        return str(value)


def truncate(text: str | None, n: int = 260) -> str:
    if not text:
        return ""
    text = " ".join(text.split())
    return text if len(text) <= n else text[: n - 1].rsplit(" ", 1)[0] + "…"


def safe_url(url: str | None) -> str | None:
    if url and str(url).lower().startswith(("https://", "http://")):
        return str(url)
    return None


def flash(kind: str, message: str) -> None:
    st.session_state.setdefault("_flash", []).append((kind, message))


def show_flashes() -> None:
    for kind, msg in st.session_state.pop("_flash", []):
        icon = {"ok": "✅", "warn": "⚠️", "err": "❌"}.get(kind, "ℹ️")
        st.toast(msg, icon=icon)


def pill(text: str, color: str = "indigo") -> str:
    return f'<span class="ss-pill {color}">{e(text)}</span>'


def verification_pill(status: str | None) -> str:
    s = (status or "").lower()
    if s == "verified":
        return pill("✓ Verified from official source", "green")
    if s in ("partially_verified", "partial", "partially-verified"):
        return pill("◐ Partially verified", "amber")
    return pill("Pending verification", "gray")


def status_pill(status: str | None) -> str:
    s = (status or "unknown").lower()
    if s == "open":
        return pill("Applications open", "teal")
    if s == "closed":
        return pill("Applications closed", "red")
    return ""  # status not confirmed: show nothing rather than a confusing badge


_HEADER_ICONS = {
    "bookmark": '<path d="M6 3h12a1 1 0 0 1 1 1v17l-7-4-7 4V4a1 1 0 0 1 1-1z"/>',
    "compare": '<path d="M9 3H4v18h5v-2H6V5h3V3zm6 0v2h3v14h-3v2h5V3h-5zM11 1h2v22h-2z"/>',
    "bell": '<path d="M12 22a2.5 2.5 0 0 0 2.5-2.5h-5A2.5 2.5 0 0 0 12 22zm7-6V11a7 7 0 0 0-5.5-6.8V3a1.5 1.5 0 0 0-3 0v1.2A7 7 0 0 0 5 11v5l-2 2v1h18v-1l-2-2z"/>',
    "history": '<path d="M13 3a9 9 0 0 0-9 9H1l4 4 4-4H6a7 7 0 1 1 2.1 5l-1.4 1.4A9 9 0 1 0 13 3zm-1 5v5l4.3 2.5.7-1.2-3.5-2.1V8H12z"/>',
    "info": '<path d="M12 2a10 10 0 1 0 0 20 10 10 0 0 0 0-20zm1 15h-2v-6h2v6zm0-8h-2V7h2v2z"/>',
}


def page_header(title: str, subtitle: str, icon: str = "info") -> None:
    """Compact gradient banner used at the top of every inner page."""
    svg = f'<svg viewBox="0 0 24 24" width="26" height="26" fill="currentColor">{_HEADER_ICONS.get(icon, "")}</svg>'
    st.markdown(
        f'<div class="ss-pagehead"><div class="ss-pagehead-ic">{svg}</div>'
        f'<div><div class="ss-pagehead-t">{e(title)}</div><div class="ss-pagehead-s">{e(subtitle)}</div></div></div>',
        unsafe_allow_html=True,
    )


def section_title(text: str, sub: str | None = None) -> None:
    st.markdown(f'<div class="ss-h">{e(text)}</div>' + (f'<div class="ss-h-sub">{e(sub)}</div>' if sub else ""),
                unsafe_allow_html=True)


def banner(kind: str, html_text: str) -> None:
    st.markdown(f'<div class="ss-banner {kind}">{html_text}</div>', unsafe_allow_html=True)


def empty_state(icon: str, title: str, text: str) -> None:
    st.markdown(
        f'<div class="ss-empty"><div class="ic">{icon}</div><div class="t">{e(title)}</div><div>{e(text)}</div></div>',
        unsafe_allow_html=True,
    )


def field(label: str, value: str | None) -> str:
    return f'<div class="ss-field"><div class="k">{e(label)}</div><div class="v">{e(value or "Not stated")}</div></div>'


# ------------------------------------------------------------------ actions
def _toggle_save(sid: str, saved: bool) -> None:
    uid = st.session_state["user_id"]
    res = api.remove_bookmark(uid, sid) if saved else api.add_bookmark(uid, sid)
    st.session_state.pop("_saved_cache", None)
    if res.ok:
        flash("ok", "Removed from saved scholarships." if saved else "Saved! Find it under Saved Scholarships.")
    else:
        flash("err", res.error)


def _compare(sid: str) -> None:
    err = add_to_compare(sid)
    flash("warn", err) if err else flash("ok", "Added to comparison. Open Compare Scholarships to view.")


def _open_detail(sid: str) -> None:
    st.session_state["detail_id"] = sid


def reminder_popover(s: dict, key: str) -> None:
    deadline = s.get("application_deadline")
    with st.popover(t("card.remind"), width="stretch", icon=":material/notifications:"):
        st.markdown(f"**Reminder for:** {s['name']}")
        if deadline:
            st.caption(f"Application deadline: {fmt_date(deadline)}")
            choice = st.radio("When should we remind you?",
                              ["7 days before", "3 days before", "1 day before", "Custom date"], key=f"{key}_rchoice")
        else:
            st.caption("No official deadline is listed yet, so please pick your own reminder date.")
            choice = "Custom date"
        custom = None
        if choice == "Custom date":
            max_d = date.fromisoformat(deadline) if deadline else None
            custom = st.date_input("Reminder date", value=min(date.today() + timedelta(days=7), max_d) if max_d and max_d >= date.today() else date.today() + timedelta(days=7),
                                   min_value=date.today(), key=f"{key}_rdate")
        note = st.text_input("Note (optional)", max_chars=300, key=f"{key}_rnote")
        if st.button("Set reminder", key=f"{key}_rset", type="primary"):
            days = {"7 days before": 7, "3 days before": 3, "1 day before": 1}.get(choice)
            res = api.create_reminder(st.session_state["user_id"], s["id"], days_before=days,
                                      custom_date=custom.isoformat() if custom and days is None else None, note=note or None)
            if res.ok:
                st.success(f"Reminder set for {fmt_date(res.data['reminder_date'])}. See Deadline Reminders.")
            else:
                st.error(res.error)
        st.caption("In-app reminders only — no email or SMS is sent.")


def action_row(s: dict, key: str, saved_ids: set[str], show_compare: bool = True) -> None:
    sid = s["id"]
    saved = sid in saved_ids
    cols = st.columns(4 if show_compare else 3)
    cols[0].button(t("card.details"), key=f"{key}_detail", on_click=_open_detail, args=(sid,), width="stretch",
                   icon=":material/description:")
    cols[1].button(t("card.saved") if saved else t("card.save"), key=f"{key}_save", on_click=_toggle_save, args=(sid, saved),
                   width="stretch", icon=":material/bookmark_added:" if saved else ":material/bookmark_border:", help="Click to remove from saved" if saved else "Save for later")
    i = 2
    if show_compare:
        in_cmp = sid in st.session_state["compare_ids"]
        cols[2].button(t("card.incompare") if in_cmp else t("card.compare"), key=f"{key}_cmp", on_click=_compare, args=(sid,),
                       disabled=in_cmp, width="stretch", icon=":material/compare_arrows:")
        i = 3
    with cols[i]:
        reminder_popover(s, key)


# ------------------------------------------------------------------ card
def deadline_chip(deadline: str | None) -> str:
    """Countdown chip computed from the official deadline date (plain date arithmetic)."""
    if not deadline:
        return ""
    try:
        days = (date.fromisoformat(str(deadline)[:10]) - date.today()).days
    except ValueError:
        return ""
    if days < 0:
        return f'<span class="ss-due past">{e(t("card.closed"))}</span>'
    if days == 0:
        return f'<span class="ss-due hot">{e(t("card.last_day"))}</span>'
    tone = "hot" if days <= 7 else "warm" if days <= 30 else "cool"
    return f'<span class="ss-due {tone}"><i></i>{e(t("card.days_left", n=days))}</span>'


def is_missing(value) -> bool:
    return not value or str(value).strip().lower().startswith(("not stated", "not officially stated", "n/a"))


def field_html(value, s: dict) -> str:
    """Show the stored official text, or — when the source did not state it — a link to the official page
    instead of a bare "Not stated" (we never invent amounts or eligibility)."""
    if not is_missing(value):
        return e(value)
    link = safe_url(s.get("source_url")) or safe_url(s.get("application_url"))
    text = e(t("card.missing"))
    if link:
        text += f' <a class="ss-missing-link" href="{e(link)}" target="_blank" rel="noopener">{e(t("card.missing_link"))}</a>'
    return f'<span class="ss-missing">{text}</span>'


def _ordered_passages(passages: list[dict], want: str) -> list[dict]:
    """Show passages written in the wanted language first (they come from the official dataset)."""
    return sorted(passages, key=lambda p: (p.get("language", "english") != want, -float(p.get("score", 0))))


def scholarship_card(s: dict, key: str, saved_ids: set[str], score: float | None = None,
                     passages: list[dict] | None = None, show_compare: bool = True,
                     want: str | None = None, rank: int | None = None, top_score: float | None = None) -> None:
    """``score`` must only be passed for genuine Param 2 results; passage scores follow the same rule.
    ``want`` is the content language to show (english / hindi / marathi)."""
    want = want or content_lang(None, None)
    ns = t("card.not_stated")
    with st.container(border=True, key=f"card_{key}"):
        ribbon = f'<div class="ss-ribbon">★ {e(t("res.top"))}</div>' if rank == 0 and score is not None else ""
        meter = ""
        if score is not None:
            rel = max(0.05, min(1.0, score / top_score)) if top_score else 1.0
            meter = (f'<div class="ss-meter" title="How closely this matches your search compared with the best result. '
                     f'Not a probability of eligibility. Raw relevance {score:.2f}"><span style="width:{rel*100:.0f}%"></span></div>')
        pills = status_pill(s.get("application_status")) + deadline_chip(s.get("application_deadline"))
        if s.get("category"):
            pills += pill(s["category"], "indigo")
        if s.get("is_mock"):
            pills += pill("MOCK TEST RECORD", "red")
        title, subtitle = pick_name(s, want)
        body, body_lang = pick_text(s, want)
        lang_tag = (f'<span class="ss-langtag">{e(t("card.official_en"))}</span>'
                    if body_lang != want and want != "english" else "")
        meta = "".join(
            f'<div class="m"><span class="mk">{e(label)}</span><span class="mv">{e(value)}</span></div>'
            for label, value in (
                (t("card.level"), ", ".join(s.get("education_levels") or []) or ns),
                (t("card.where"), ", ".join(s.get("states") or []) or ns),
                (t("card.deadline"), fmt_date(s.get("application_deadline")) or t("card.deadline_ns")),
            )
        )
        boxes = "".join(
            f'<div class="ss-box"><div class="k">{e(label)}</div><div class="v">{field_html(value, s)}</div></div>'
            for label, value in ((t("card.benefits"), s.get("benefits")), (t("card.who"), s.get("eligibility")))
        )
        links = []
        if safe_url(s.get("application_url")):
            links.append(f'<a class="primary" href="{e(s["application_url"])}" target="_blank" rel="noopener">{e(t("card.apply"))}</a>')
        if safe_url(s.get("source_url")):
            links.append(f'<a href="{e(s["source_url"])}" target="_blank" rel="noopener">{e(t("card.source"))}</a>')
        initials = "".join(w[0] for w in (s.get("sponsoring_authority") or "Govt").replace("(", " ").split()
                           if w[:1].isupper())[:3] or "GOV"
        st.markdown(
            f"""{ribbon}<div class="ss-card-top"><div class="ss-avatar">{e(initials)}</div><div class="ss-card-head">
<div class="ss-card-title">{e(title)}</div>
{f'<div class="ss-card-sub">{e(subtitle)}</div>' if subtitle else ''}
<div class="ss-card-auth">{e(s.get('sponsoring_authority') or ns)}</div></div></div>
{meter}<div class="ss-pills">{pills}</div>
<div class="ss-card-desc">{lang_tag}{e(body)}</div>
<div class="ss-meta">{meta}</div>
<div class="ss-two">{boxes}</div>
<div class="ss-links">{''.join(links)}</div>""",
            unsafe_allow_html=True,
        )
        if passages:
            with st.expander(t("card.why"), icon=":material/manage_search:"):
                for p in _ordered_passages(passages, want):
                    rel = f" · {float(p.get('score', 0)):.2f}" if score is not None else ""
                    sec = p.get("section", "")
                    sec_label = t(f"card.sec.{sec}") if f"card.sec.{sec}" in T else sec
                    st.markdown(
                        f'<div class="ss-passage"><div class="sec">{e(sec_label)}{rel}</div>{e(p.get("text", ""))}</div>',
                        unsafe_allow_html=True,
                    )
        action_row(s, key, saved_ids, show_compare)


# ------------------------------------------------------------------ detail dialog
def _section(title: str, body: str | None, s: dict | None = None) -> None:
    st.markdown(f'<div class="ss-section-h">{e(title)}</div>', unsafe_allow_html=True)
    st.markdown(field_html(body, s or {}), unsafe_allow_html=True)


@st.dialog("Scholarship details", width="large")
def detail_dialog(sid: str) -> None:
    with st.spinner("Loading official information…"):
        res = api.get_scholarship(sid)
    if not res.ok:
        st.error(res.error)
        return
    s = res.data
    want = st.session_state.get("view_lang") or content_lang(None, None)
    title, subtitle = pick_name(s, want)
    st.markdown(f'<div class="ss-card-title" style="font-size:1.35rem">{e(title)}</div>'
                + (f'<div class="ss-card-sub">{e(subtitle)}</div>' if subtitle else "")
                + f'<div class="ss-card-auth">{e(s.get("sponsoring_authority") or "Sponsoring authority not stated")}</div>'
                f'<div>{status_pill(s.get("application_status"))}{deadline_chip(s.get("application_deadline"))}'
                f'{pill(s["category"], "indigo") if s.get("category") else ""}</div>', unsafe_allow_html=True)
    if s.get("is_mock"):
        st.error("This is a MOCK test record for development, not a real scholarship.")

    c1, c2, c3 = st.columns(3)
    c1.markdown(field("Education level", ", ".join(s.get("education_levels") or []) or None), unsafe_allow_html=True)
    c2.markdown(field("Where it applies", ", ".join(s.get("states") or []) or None), unsafe_allow_html=True)
    c3.markdown(field("Application deadline", fmt_date(s.get("application_deadline")) or NOT_STATED), unsafe_allow_html=True)
    if s.get("deadline_note"):
        st.caption(f"Deadline note: {s['deadline_note']}")

    summaries = s.get("summaries") or {}
    if len(summaries) > 1:
        st.markdown('<div class="ss-section-h">About the scheme</div>', unsafe_allow_html=True)
        order = sorted(summaries, key=lambda k: k != want)
        for tab, k in zip(st.tabs([NATIVE.get(k, k) for k in order]), order):
            tab.markdown(e(summaries[k]), unsafe_allow_html=True)
    else:
        _section("About the scheme", next(iter(summaries.values()), None) or s.get("description"))
    _section("Who can apply (eligibility)", s.get("eligibility"), s)
    _section("Financial assistance", s.get("benefits"), s)
    income = s.get("income_criteria")
    if s.get("income_limit_inr"):
        income = (income or "") + f" (Annual family income limit: ₹{int(s['income_limit_inr']):,})"
    _section("Family income criteria", income, s)
    _section("Documents required", s.get("required_documents"), s)
    _section("How to apply", s.get("application_process"), s)

    st.markdown('<div class="ss-section-h">Official source</div>', unsafe_allow_html=True)
    if s.get("source_title"):
        st.markdown(f"**{e(s['source_title'])}**", unsafe_allow_html=True)
    if s.get("source_excerpt"):
        st.markdown(f'<div class="ss-passage"><div class="sec">Excerpt from the official source</div>{e(s["source_excerpt"])}</div>',
                    unsafe_allow_html=True)
    if s.get("verified_on"):
        st.caption(f"Information checked on {fmt_date(s['verified_on'])}")
    lc1, lc2 = st.columns(2)
    if safe_url(s.get("application_url")):
        lc1.link_button("Apply on official portal ↗", s["application_url"], width="stretch", type="primary")
    if safe_url(s.get("source_url")):
        lc2.link_button("Open official source ↗", s["source_url"], width="stretch")
    st.markdown(f'<div class="ss-disclaimer">{e(DISCLAIMER)}</div>', unsafe_allow_html=True)


def saved_ids() -> set[str]:
    """Saved scholarship ids, cached in the session; refreshed after Save/Unsave."""
    cached = st.session_state.get("_saved_cache")
    if cached is not None:
        return cached
    res = api.list_bookmarks(st.session_state["user_id"])
    if not res.ok:
        return set()
    ids = {b["scholarship_id"] for b in (res.data or [])}
    st.session_state["_saved_cache"] = ids
    return ids
