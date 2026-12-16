"""Side-by-side comparison of up to three scholarships."""
import streamlit as st

from frontend.i18n import t

from frontend import api_client as api
from frontend.components.cards import e, empty_state, fmt_date, safe_url, page_header
from frontend.state import MAX_COMPARE


@st.cache_data(ttl=60, show_spinner=False)
def _all_scholarships() -> dict[str, str]:
    out, page = {}, 1
    while True:
        res = api.list_scholarships(page=page, page_size=100)
        if not res.ok:
            return out
        out.update({s["id"]: s["name"] for s in res.data["items"]})
        if page * 100 >= res.data["total"]:
            return out
        page += 1


def _sync() -> None:
    st.session_state["compare_ids"] = list(st.session_state["cmp_select"])


def _cell(field: str, value: str | None) -> str:
    if value is None:
        return '<span style="color:#94a3b8">Not stated</span>'
    if field == "application_url" and safe_url(value):
        return f'<a href="{e(value)}" target="_blank" rel="noopener">Official portal ↗</a>'
    if field == "application_deadline":
        return e(fmt_date(value))
    return e(value).replace("\n", "<br>")


def render() -> None:
    page_header(t("pg.compare.t"), t("pg.compare.s"), "compare")
    options = _all_scholarships()
    if not options:
        empty_state("⚖️", "No scholarships available", "Scholarship records could not be loaded from the server.")
        return
    st.session_state["compare_ids"] = [i for i in st.session_state["compare_ids"] if i in options][:MAX_COMPARE]
    st.session_state["cmp_select"] = list(st.session_state["compare_ids"])
    st.multiselect("Scholarships to compare", list(options), format_func=lambda i: options.get(i, i),
                   key="cmp_select", max_selections=MAX_COMPARE, on_change=_sync,
                   placeholder="Choose 2 or 3 scholarships")
    ids = st.session_state["compare_ids"]
    if len(ids) < 2:
        empty_state("➕", "Choose at least two scholarships",
                    "Use “Compare” on any scholarship card, or pick them in the box above.")
        return
    with st.spinner("Comparing…"):
        res = api.compare(ids)
    if not res.ok:
        st.error(res.error)
        return
    data = res.data
    head = "".join(f"<th>{e(s['name'])}</th>" for s in data["scholarships"])
    body = ""
    for row in data["rows"]:
        if row["field"] == "name":
            continue
        cls = ' class="diff"' if row["differs"] else ""
        cells = "".join(f"<td>{_cell(row['field'], v)}</td>" for v in row["values"])
        body += f'<tr{cls}><td class="lbl">{e(row["label"])}</td>{cells}</tr>'
    st.markdown(f'<div style="overflow-x:auto"><table class="ss-compare"><thead><tr><th></th>{head}</tr></thead>'
                f"<tbody>{body}</tbody></table></div>", unsafe_allow_html=True)
    st.caption("🟨 Highlighted rows differ between the selected scholarships. "
               "Always confirm details on the official website before applying.")
    if st.button("Clear comparison"):
        st.session_state["compare_ids"] = []
        st.rerun()
