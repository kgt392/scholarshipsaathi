"""Home / Discover page: hero, search, filters, results, and the browse list."""
from __future__ import annotations

import streamlit as st

from frontend import api_client as api
from frontend.components.cards import banner, e, empty_state, saved_ids, scholarship_card, section_title
from frontend.i18n import NATIVE, NEEDS, UI_LANGS, content_lang, lang, t

# All 22 scheduled Indian languages + English (what Param 2 Embedding supports).
LANGUAGES = ["Auto", 'English', 'Hindi', 'Marathi', 'Bengali', 'Tamil', 'Telugu', 'Gujarati', 'Kannada', 'Malayalam', 'Punjabi', 'Odia', 'Urdu', 'Assamese', 'Bodo', 'Dogri', 'Kashmiri', 'Konkani', 'Maithili', 'Manipuri', 'Nepali', 'Sanskrit', 'Santali', 'Sindhi']
LEVELS = ["School", "Undergraduate", "Postgraduate", "PhD", "Diploma", "Other"]
EXAMPLES = [
    "I need a scholarship for my master's degree",
    "मुझे उच्च शिक्षा के लिए आर्थिक सहायता चाहिए",
    "महाराष्ट्रात इंजिनिअरिंगच्या शिक्षणासाठी शिष्यवृत्ती",
    "PG scholarship for low-income families",
    "उच्च शिक्षणासाठी शिष्यवृत्ती",
    "Financial support for college fees",
]
PAGE_SIZE = 10


@st.cache_data(ttl=60, show_spinner=False)
def _facets():
    return api.facets()


@st.cache_data(ttl=20, show_spinner=False)
def _status():
    return api.search_status()


def _run_example(text: str) -> None:
    st.session_state["q_text"] = text
    st.session_state["q_lang"] = "Auto"
    st.session_state["pending_search"] = True


def _run_need(key: str) -> None:
    ss = st.session_state
    for k, _icon, filters, queries, _label in NEEDS:
        if k == key:
            ss["f_state"] = filters.get("state", "All")
            ss["f_level"] = filters.get("education_level", "All")
            ss["f_category"] = filters.get("category", "All")
            ss["q_text"] = queries.get(lang(), queries["en"])
            ss["q_lang"] = "Auto"
            ss["pending_search"] = True
            ss["browse_page"] = 1


def _request_search() -> None:
    st.session_state["pending_search"] = True


def current_filters() -> dict:
    ss = st.session_state
    f = {
        "state": None if ss["f_state"] == "All" else ss["f_state"],
        "education_level": None if ss["f_level"] == "All" else ss["f_level"],
        "category": None if ss["f_category"] == "All" else ss["f_category"],
        "max_family_income_inr": int(ss["f_income"]) if ss.get("f_income") else None,
        "open_only": bool(ss["f_open"]),
    }
    return {k: v for k, v in f.items() if v not in (None, False)}


def _execute_search() -> None:
    ss = st.session_state
    query = " ".join((ss.get("q_text") or "").split())
    filters = current_filters()
    ss["browse_page"] = 1
    if len(query) < 2:
        ss["last_search"] = {"kind": "error", "message": t("q.short")}
        return
    with st.spinner(t("q.spinner")):
        res = api.search(query, ss["q_lang"].lower(), filters, ss["user_id"])
    if res.ok:
        ss["last_search"] = {"kind": "semantic", "response": res.data}
    elif res.status_code == 503:
        ss["last_search"] = {"kind": "browse", "query": query, "reason": res.error}
    else:
        ss["last_search"] = {"kind": "error", "message": res.error}


_ICONS = {
    "cap": '<path d="M12 3 1 9l11 6 9-4.9V17h2V9L12 3z"/><path d="M5 13.2v4L12 21l7-3.8v-4L12 17l-7-3.8z"/>',
    "pin": '<path d="M12 2a7 7 0 0 0-7 7c0 5.2 7 13 7 13s7-7.8 7-13a7 7 0 0 0-7-7zm0 9.5A2.5 2.5 0 1 1 12 6.5a2.5 2.5 0 0 1 0 5z"/>',
    "layers": '<path d="m12 2 10 5-10 5L2 7l10-5z"/><path d="m2 12 10 5 10-5-2-1-8 4-8-4-2 1z"/><path d="m2 17 10 5 10-5-2-1-8 4-8-4-2 1z"/>',
    "globe": '<circle cx="12" cy="12" r="9" fill="none" stroke="currentColor" stroke-width="2"/><path d="M3 12h18M12 3c2.5 2.6 3.8 5.6 3.8 9s-1.3 6.4-3.8 9c-2.5-2.6-3.8-5.6-3.8-9S9.5 5.6 12 3z" fill="none" stroke="currentColor" stroke-width="2"/>',
}


def _stat(icon: str, tone: str, value, label: str) -> str:
    svg = f'<svg viewBox="0 0 24 24" width="20" height="20" fill="currentColor">{_ICONS[icon]}</svg>'
    return (f'<div class="ss-stat"><div class="ic {tone}">{svg}</div>'
            f'<div><div class="v">{e(value)}</div><div class="l">{e(label)}</div></div></div>')


SOURCES = ["National Scholarship Portal", "MahaDBT", "Ministry of Education", "UGC", "AICTE",
           "Social Justice & Empowerment", "Tribal Affairs", "Minority Affairs"]


def _sanitize(key: str, options: list[str]) -> None:
    if st.session_state.get(key) not in options:
        st.session_state[key] = "All"


def _render_semantic(resp: dict, bookmarks: set[str]) -> None:
    results = resp.get("results") or []
    is_param2 = resp.get("mode") == "param2" and not resp.get("is_mock")
    if resp.get("is_mock"):
        banner("warn", "<b>DEVELOPMENT MOCK MODE</b> – these results come from a spelling-based test function, "
                       "<b>not</b> real semantic search. Relevance scores are hidden.")
    detected = resp.get("detected_language") or "english"
    section_title(t("res.found", n=len(results), q=resp.get("query")))

    # Which language to show the official content in (no translation: only text that exists).
    opts = ["same", "en", "hi", "mr"]
    labels = {"same": t("res.same"), **UI_LANGS}
    c1, c2 = st.columns([3, 2], vertical_alignment="center")
    with c1:
        choice = st.segmented_control(t("res.show_in"), opts, format_func=labels.get, key="res_lang_choice",
                                      default="same")
    want = content_lang(None if choice in (None, "same") else choice, detected)
    st.session_state["view_lang"] = want
    c2.markdown(f'<div class="ss-detected"><span class="dot"></span>{e(t("res.detected", lang=NATIVE.get(detected, detected)))}</div>',
                unsafe_allow_html=True)
    if not results:
        empty_state("", t("res.none"), resp.get("notice") or t("res.none.d"))
        return
    if want != "english" and any(want not in (r["scholarship"].get("summaries") or {}) for r in results):
        st.caption(t("res.lang_note", lang=NATIVE.get(want, want)))
    st.caption(t("res.caption"))
    top = float(results[0].get("score") or 0) or None
    for i, r in enumerate(results):
        scholarship_card(r["scholarship"], key=f"res{i}_{r['scholarship']['id']}", saved_ids=bookmarks,
                         score=r.get("score") if is_param2 else None, passages=r.get("passages"),
                         want=want, rank=i, top_score=top if is_param2 else None)


def _render_browse(title: str, subtitle: str | None, bookmarks: set[str]) -> None:
    st.session_state["view_lang"] = content_lang(None, None)
    section_title(title, subtitle)
    kw = st.text_input(t("br.kw"), key="browse_kw", placeholder="e.g. post matric, AICTE, girls",
                       max_chars=100)
    page = st.session_state.get("browse_page", 1)
    with st.spinner("Loading scholarships…"):
        res = api.list_scholarships(page=page, page_size=PAGE_SIZE, filters=current_filters(), q=kw.strip() or None)
    if not res.ok:
        st.error(res.error)
        return
    data = res.data
    if not data["items"]:
        empty_state("", t("res.none"), t("res.none.d"))
        return
    total_pages = max(1, -(-data["total"] // PAGE_SIZE))
    st.caption(t("br.showing", a=len(data["items"]), b=data["total"], p=page, t=total_pages))
    for s in data["items"]:
        scholarship_card(s, key=f"br_{s['id']}", saved_ids=bookmarks)
    c1, c2, c3 = st.columns([1, 2, 1])
    if c1.button(t("br.prev"), disabled=page <= 1, width="stretch", key="br_prev"):
        st.session_state["browse_page"] = page - 1
        st.rerun()
    if c3.button(t("br.next"), disabled=page >= total_pages, width="stretch", key="br_next"):
        st.session_state["browse_page"] = page + 1
        st.rerun()


ROTATING = [
    ("English", "scholarship for my master's degree"),
    ("हिन्दी", "मुझे इंजीनियरिंग के लिए छात्रवृत्ति चाहिए"),
    ("मराठी", "मुलींसाठी कोणती शिष्यवृत्ती आहे?"),
    ("বাংলা", "স্নাতক পড়াশোনার জন্য বৃত্তি"),
    ("தமிழ்", "கல்லூரி படிப்புக்கு உதவித்தொகை"),
    ("ગુજરાતી", "વિદ્યાર્થીઓ માટે શિષ્યવૃત્તિ"),
]


def _hero() -> None:
    rot = "".join(f'<div class="ss-rot" style="animation-delay:{i * 3}s"><span class="lg">{e(lg)}</span>{e(q)}</div>'
                  for i, (lg, q) in enumerate(ROTATING))
    # All 23 language names, each in its own script, floating faintly behind the hero.
    floats = []
    for i, name in enumerate(NATIVE.values()):
        row, col = divmod(i, 6)           # even 6 x 4 grid with a little jitter
        left = col * 16.4 + (i * 7 % 5) - 1 + (6 if row % 2 else 0)
        top = row * 24 + (i * 11 % 7) + 2
        size = 0.95 + (i * 7 % 5) * 0.22  # 0.95–1.83rem
        dur = 16 + (i * 5 % 9)            # 16–24s
        floats.append(f'<span class="ss-float f{i % 3}" style="left:{left}%;top:{top}%;font-size:{size:.2f}rem;'
                      f'animation-duration:{dur}s;animation-delay:-{i * 1.7:.1f}s">{e(name)}</span>')
    glyphs = '<div class="ss-floats" aria-hidden="true">' + "".join(floats) + "</div>"
    st.markdown(
        f"""<div class="ss-hero">{glyphs}<div class="ss-hero-inner"><div class="ss-hero-copy">
<span class="ss-kicker"><span class="pulse"></span>{e(t("hero.kicker"))}</span>
<h1>{e(t("hero.h1a"))}<br><span class="hl">{e(t("hero.h1b"))}</span></h1>
<p>{e(t("hero.p"))}</p></div>
<div class="ss-asking"><div class="cap">{e(t("hero.typing"))}</div><div class="ss-rot-wrap">{rot}</div>
<div class="ss-arrow">→ <b>Param 2</b> → <span>NSP · MahaDBT · UGC · AICTE</span></div></div>
</div></div>""",
        unsafe_allow_html=True,
    )


def render() -> None:
    _hero()

    fres = _facets()
    if not fres.ok:
        st.error(fres.error)
        if fres.status_code == 0:
            st.info("The backend server is not running. Open a terminal in the project folder and run:\n\n"
                    "`.venv\\Scripts\\activate` then `uvicorn backend.main:app --reload`")
            if st.button("Try again", icon=":material/refresh:"):
                st.cache_data.clear()
                st.rerun()
        return
    fac = fres.data

    tiles = [
        ("cap", "", fac["total_scholarships"], t("stat.schemes")),
        ("pin", "teal", f'{fac["states_covered"]}+', t("stat.states")),
        ("layers", "amber", "School–PhD", t("stat.levels")),
        ("globe", "rose", len(LANGUAGES) - 1, t("stat.langs")),
    ]
    st.markdown('<div class="ss-stats">' + "".join(_stat(*x) for x in tiles) + "</div>", unsafe_allow_html=True)

    sres = _status()
    mode = sres.data["mode"] if sres.ok else "unavailable"
    st.write("")
    if mode == "param2":
        banner("ok", t("ban.param2"))
    elif mode == "mock":
        banner("warn", "<b>DEVELOPMENT MOCK MODE – not real semantic search.</b> Results are for interface testing only.")
    else:
        banner("info", t("ban.unavail"))

    # ---------------- search form
    _sanitize("f_state", ["All", *fac["states"]])
    _sanitize("f_level", ["All", *LEVELS])
    _sanitize("f_category", ["All", *fac["categories"]])
    if st.session_state.get("q_lang") not in LANGUAGES:
        st.session_state["q_lang"] = "Auto"
    all_label = t("q.all")

    def _opt(x: str) -> str:
        return all_label if x == "All" else x

    def _lang_opt(x: str) -> str:
        return "Auto" if x == "Auto" else f"{NATIVE.get(x.lower(), x)} · {x}" if x != "English" else "English"

    with st.form("search_form", border=True):
        c1, c2 = st.columns([5, 1.5])
        c1.text_input(t("q.label"), key="q_text", max_chars=500, placeholder=t("q.ph"))
        c2.selectbox(t("q.lang"), LANGUAGES, key="q_lang", format_func=_lang_opt, help=t("q.lang.help"))
        with st.expander(t("q.filters"), icon=":material/tune:"):
            f1, f2, f3 = st.columns(3)
            f1.selectbox(t("q.state"), ["All", *fac["states"]], key="f_state", format_func=_opt, help=t("q.state.help"))
            f2.selectbox(t("q.level"), ["All", *LEVELS], key="f_level", format_func=_opt)
            f3.selectbox(t("q.category"), ["All", *fac["categories"]], key="f_category", format_func=_opt)
            g1, g3 = st.columns(2)
            g1.number_input(t("q.income"), min_value=0, max_value=100_000_000, step=50_000, key="f_income",
                            placeholder=t("q.income.ph"), help=t("q.income.help"))
            g3.checkbox(t("q.open"), key="f_open")
        st.form_submit_button(t("q.submit"), icon=":material/search:", type="primary", width="stretch",
                              on_click=_request_search)

    # ---------------- quick starters
    st.markdown(f'<div class="ss-ex-label">{e(t("need.label"))}</div>', unsafe_allow_html=True)
    with st.container(key="ss_needs"):
        cols = st.columns(4)
        for i, (k, icon, _f, _q, label) in enumerate(NEEDS):
            cols[i % 4].button(label.get(lang(), label["en"]), key=f"need_{k}", icon=icon, on_click=_run_need,
                               args=(k,), width="stretch")

    st.markdown(f'<div class="ss-ex-label">{e(t("ex.label"))}</div>', unsafe_allow_html=True)
    with st.container(key="ss_examples"):
        ex_cols = st.columns(3)
        for i, text in enumerate(EXAMPLES):
            ex_cols[i % 3].button(text, key=f"ex_{i}", on_click=_run_example, args=(text,), width="stretch", help=text)

    st.markdown(f'<div class="ss-sources"><span class="t">{e(t("src.label"))}</span>'
                + "".join(f'<span class="ss-src">{e(x)}</span>' for x in SOURCES) + "</div>", unsafe_allow_html=True)

    if st.session_state.get("pending_search"):
        st.session_state["pending_search"] = False
        _execute_search()

    bookmarks = saved_ids()
    last = st.session_state.get("last_search")
    if not last:
        steps = "".join(
            f'<div class="ss-step"><span class="n">{n}</span><div class="h">{e(t(f"how.{n}h"))}</div>'
            f'<div class="d">{e(t(f"how.{n}d"))}</div></div>' for n in (1, 2, 3))
        st.markdown(f'<div class="ss-h">{e(t("how.title"))}</div><div class="ss-steps">{steps}</div>',
                    unsafe_allow_html=True)
    if last and last["kind"] == "semantic":
        _render_semantic(last["response"], bookmarks)
        if st.button(t("res.clear"), icon=":material/close:"):
            st.session_state["last_search"] = None
            st.rerun()
    elif last and last["kind"] == "browse":
        banner("info", t("br.fallback", q=e(last["query"])))
        _render_browse(t("br.title"), None, bookmarks)
    else:
        if last and last["kind"] == "error":
            st.warning(last["message"])
        _render_browse(t("br.title"), t("br.sub"), bookmarks)
