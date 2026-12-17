# Evaluation results — ScholarshipSaathi

**Run:** 16 Dec 2026. Live Param 2 Embedding API (`param2:param2-embedding`, 2048 dimensions). 117 schemes, 514 passages, threshold 0.55.
Nothing in this file was estimated or edited by hand. The numbers come from `python -m evaluation.run_evaluation` (stored in `results_param2.json`) and from live calls to `POST /api/v1/search`.

## 1. Labelled test set (58 answerable + 6 off-topic queries)

| | Recall@5 | MRR@10 | n |
|---|---|---|---|
| **All answerable queries** | **0.739** | **0.826** | 58 |
| English | 0.748 | 0.838 | 8 |
| Hindi (incl. Hinglish) | 0.701 | 0.758 | 24 |
| Marathi | 0.772 | 0.886 | 26 |

- **Cross-language success:** 0.885. A Hindi or Marathi question found a correct English-text scheme in the top 5 in 23 of 26 cases.
- **No-result behaviour:** 1.0. All 6 off-topic queries returned no results.

The query set and expected scheme IDs are in `eval_queries.json`. Definitions and the label history are in the README section "Evaluation methodology".

## 1b. Compared with keyword search (BM25, no model)

Same 64 queries, same 514 passages (`python -m evaluation.keyword_baseline`, `results_keyword_bm25.json`).

| | Param 2 Embedding | Keyword search (BM25) |
|---|---|---|
| Recall@5 (all) | **0.739** | 0.403 |
| MRR@10 (all) | **0.826** | 0.526 |
| English / Hindi / Marathi Recall@5 | **0.748 / 0.701 / 0.772** | 0.671 / 0.272 / 0.440 |
| Cross-language success | **0.885** | 0.500 |
| Off-topic correctly answered with nothing | **1.0** | 0.0 |

## 1c. All 22 scheduled languages + English

`python -m evaluation.run_22lang` asks the same three needs in **all 22 scheduled Indian languages and English**, using real Param 2 calls: a PhD research fellowship, a scholarship for students with disabilities, and an engineering scholarship for girls. A question passes if a correct scheme appears in the top 5 above the 0.55 threshold. The questions are in `eval_queries_22lang.json` and the full outputs in `results_22lang.json`.

**Result: 62/69 passed (90%), MRR 0.8691.** Every language passed at least 2 of 3 questions. 16 languages passed all 3.

| Language | Passed |
|---|---|
| English | 3/3 |
| Assamese | 3/3 |
| Bengali | 3/3 |
| Bodo | 2/3 |
| Dogri | 3/3 |
| Gujarati | 3/3 |
| Hindi | 3/3 |
| Kannada | 3/3 |
| Kashmiri | 2/3 |
| Konkani | 2/3 |
| Maithili | 3/3 |
| Malayalam | 3/3 |
| Manipuri | 3/3 |
| Marathi | 3/3 |
| Nepali | 2/3 |
| Odia | 3/3 |
| Punjabi | 3/3 |
| Sanskrit | 2/3 |
| Santali | 3/3 |
| Sindhi | 2/3 |
| Tamil | 2/3 |
| Telugu | 3/3 |
| Urdu | 3/3 |

The 7 misses were all one need: the "engineering scholarship for girls" question in Bodo, Kashmiri, Konkani, Nepali, Sindhi and Tamil, plus the PhD question in Sanskrit. In each case the app still returned a related professional-course or girls' scheme, but not one of the three expected ones. The questions were written by us; not every language was checked by a native speaker.

## 2. Spot check: six plain-language queries

For each query, "relevant" means the scheme's own data matches the request (education level, purpose and target group). The rank given is the first relevant result.

| # | Query | Language | Relevant result in top 5? | First relevant (rank) | Notes |
|---|---|---|---|---|---|
| 1 | Scholarships for postgraduate students | English | Yes (5/5 are PG-eligible) | National Scholarship for PG Studies (1) | Also PG Single Girl Child (3), ICAR PGS (4) |
| 2 | मुझे उच्च शिक्षा के लिए छात्रवृत्ति चाहिए | Hindi | Yes | Eklavya Scholarship, UG/PG (1) | National PG Scholarship at 5 |
| 3 | मला पदव्युत्तर शिक्षणासाठी शिष्यवृत्ती हवी आहे | Marathi | Yes | Eklavya Scholarship, UG/PG (1) | National PG Scholarship at 3 |
| 4 | Financial assistance for engineering students | English | Partly | NEC support for higher professional courses (1) | **Weakness:** AICTE technical-education schemes ranked 10 (Swanath) and 12 (Pragati) |
| 5 | कम आय वाले विद्यार्थियों के लिए आर्थिक सहायता | Hindi | Yes | Minority higher/professional scholarship, means-based (1) | Also GoI Post-Matric SC (4), Rajarshi Shahu fee scheme (5) |
| 6 | विद्यार्थ्यांसाठी शैक्षणिक आर्थिक मदत | Marathi | Yes | Minority higher/professional scholarship (1) | General query; all 5 results are financial aid for education |
| – | best pizza recipe with cheese | English (off-topic) | Correctly none | – | "No sufficiently relevant scholarships found" |
| – | आज क्रिकेट मैच का स्कोर क्या है | Hindi (off-topic) | Correctly none | – | Same message |

No result list contained a duplicate scheme. Response time was 0.3–2.6 s per query on a 4 GB RAM laptop; almost all of it is the Param 2 API call.

## 3. Known weaknesses

- Romanised Hindi/Marathi (Hinglish) is the weakest query group.
- Broad queries have more than five correct answers, so Recall@5 is capped by the five slots.
- Topic words that the scheme text doesn't use (e.g. "engineering" vs "technical education") can push the best scheme below rank 5.
