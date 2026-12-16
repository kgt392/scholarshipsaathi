"""Deadline reminders dashboard (in-app only)."""
import streamlit as st

from frontend.i18n import t

from frontend import api_client as api
from frontend.components.cards import banner, e, empty_state, flash, fmt_date, pill, safe_url, page_header
from frontend.state import DISCOVER, SAVED, go_to

_STATE = {
    "upcoming": ("Upcoming", "teal"),
    "due_today": ("Due today", "amber"),
    "overdue": ("Reminder date passed", "red"),
    "deadline_passed": ("Deadline passed", "gray"),
}


def _delete(rid: int) -> None:
    res = api.delete_reminder(st.session_state["user_id"], rid)
    flash("ok", "Reminder removed.") if res.ok else flash("err", res.error)


def render() -> None:
    page_header(t('pg.rem.t'), t('pg.rem.s'), 'bell')
    banner("info", "In-app reminders only — no email/SMS is sent. Check this page regularly.")
    with st.spinner("Loading reminders…"):
        res = api.list_reminders(st.session_state["user_id"])
    if not res.ok:
        st.error(res.error)
        return
    items = res.data or []
    if not items:
        empty_state("⏰", "No reminders yet", "Use “Remind me” on any scholarship card to add one.")
        c1, c2 = st.columns(2)
        c1.button("Discover scholarships", on_click=go_to, args=(DISCOVER,), width="stretch")
        c2.button("Go to saved", on_click=go_to, args=(SAVED,), width="stretch")
        return

    counts = {k: sum(1 for r in items if r["state"] == k) for k in _STATE}
    cols = st.columns(4)
    for col, (k, (label, _)) in zip(cols, _STATE.items()):
        col.markdown(f'<div class="ss-stat"><div class="v">{counts[k]}</div><div class="l">{label}</div></div>',
                     unsafe_allow_html=True)
    st.write("")
    order = {"due_today": 0, "overdue": 1, "upcoming": 2, "deadline_passed": 3}
    for r in sorted(items, key=lambda r: (order.get(r["state"], 9), r["reminder_date"])):
        label, color = _STATE.get(r["state"], ("", "gray"))
        with st.container(border=True):
            c1, c2 = st.columns([5, 1])
            days_r = r["days_until_reminder"]
            when = "today" if days_r == 0 else (f"in {days_r} day{'s' if days_r != 1 else ''}" if days_r > 0
                                                 else f"{-days_r} day{'s' if days_r != -1 else ''} ago")
            dl = fmt_date(r.get("deadline_date")) or "Not officially stated"
            dleft = r.get("days_until_deadline")
            dl_extra = f" · {dleft} days left" if dleft is not None and dleft >= 0 else ""
            link = (f' · <a href="{e(r["application_url"])}" target="_blank" rel="noopener">Apply ↗</a>'
                    if safe_url(r.get("application_url")) else "")
            c1.markdown(
                f'<div class="ss-card-title">{e(r["scholarship_name"])}</div>{pill(label, color)}'
                f'<div class="ss-card-desc">📅 Reminder: <b>{e(fmt_date(r["reminder_date"]))}</b> ({e(when)}) · '
                f'Deadline: <b>{e(dl)}</b>{e(dl_extra)}{link}</div>'
                + (f'<div class="ss-card-auth">📝 {e(r["note"])}</div>' if r.get("note") else ""),
                unsafe_allow_html=True)
            c2.button("🗑 Remove", key=f"rm_{r['id']}", on_click=_delete, args=(r["id"],), width="stretch")
