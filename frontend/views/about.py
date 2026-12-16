"""About ScholarshipSaathi."""
import streamlit as st

from frontend.i18n import t

from frontend.components.cards import DISCLAIMER, e, page_header


def render() -> None:
    page_header(t('pg.about.t'), t('pg.about.s'), 'info')

    st.markdown("""
### What ScholarshipSaathi does
Scholarship information in India is spread across many government portals, ministry websites and PDF documents —
often in a language or wording that students don't search with. ScholarshipSaathi lets you **describe your need in
your own words and language** and shows matching government scholarships and education schemes, with a direct link
to the **official source** for every result.

### Why multilingual search matters
A student in Pune may type *"उच्च शिक्षणासाठी शिष्यवृत्ती"* while the scheme document is written in English.
Keyword search would find nothing. ScholarshipSaathi matches the **meaning** of your query, so a Marathi or Hindi
question can find an English scheme description — **without translating your query through any other service.**

### How BharatGen Param 2 Embedding is used
ScholarshipSaathi uses **exactly one AI model: BharatGen Param 2 Embedding.**

1. Each scholarship's official text is split into short passages (overview, eligibility, benefits, how to apply).
2. Param 2 turns each passage into an *embedding* — a list of numbers that represents its meaning. These are stored in the database.
3. When you search, Param 2 turns your query into an embedding too.
4. We compare your query with every passage using **cosine similarity** (simple maths with NumPy) and show the closest scholarships, together with the passages that matched.
5. Your filters (state, education level, income, category) are then applied to the matched records.

**What we do *not* do:** no chatbot, no large language model, no AI-written answers, no AI translation, no AI re-ranking.
Everything you read on a result card is the stored official information — never generated text.
The relevance number shows how closely a scheme matches your words; it is **not** a probability that you are eligible.
""")

    st.markdown("### Where the information comes from")
    st.markdown("""
Records are collected from **official Indian government sources only** — for example the National Scholarship Portal
(scholarships.gov.in), MahaDBT Maharashtra, the Ministry of Education, UGC, AICTE, the Ministry of Social Justice and
Empowerment, the Ministry of Tribal Affairs and the Ministry of Minority Affairs. No third-party aggregators or blogs are used.
Every scholarship links to its official source so you can confirm the details before applying.
""")
    st.markdown(f'<div class="ss-disclaimer">{e(DISCLAIMER)}</div>', unsafe_allow_html=True)
