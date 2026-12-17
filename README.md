# ScholarshipSaathi

**Your Education Deserves Every Opportunity.**

ScholarshipSaathi is a multilingual scholarship discovery platform for Indian students. Students describe what they need in their own words, in English, Hindi, Marathi or another Indian language. The app finds matching government scholarships and educational-benefit schemes, even when the official information is written in another language.

Built for the **BharatGen Embeddathon 2026, IIT Bombay**. The only AI model in the application is **BharatGen Param 2 Embedding**.

---

> **Videos (YouTube):** [▶ 2-minute explainer](https://youtu.be/gCtuUg9QxAU) · [▶ 7-minute app demo](https://youtu.be/r_s9TyE8ZGQ): Hindi and Marathi questions on the English page, filters, then the full walkthrough. Also in [`extra/`](extra/) · **Evaluation:** [results](evaluation/evaluation_results.md), including a keyword-search comparison

## Contents
1. [The problem](#the-problem)
2. [Key features](#key-features)
3. [Technology stack](#technology-stack)
4. [System architecture](#system-architecture)
5. [Every model call this application makes](#every-model-call-this-application-makes)
6. [Embedding workflow](#embedding-workflow)
7. [About the model](#about-the-model-param-2-embedding) · [Param 2 integration status](#param-2-integration-status)
8. [Development mock mode](#development-mock-mode)
9. [Data sources and verification](#data-sources-and-verification)
10. [Database schema](#database-schema)
11. [API endpoints](#api-endpoints)
12. [Setup on Windows 11](#setup-on-windows-11)
13. [Environment variables](#environment-variables)
14. [Testing](#testing)
15. [Evaluation methodology](#evaluation-methodology)
16. [Repository layout](#repository-layout) · [Languages tested](#languages-tested) · [Competition compliance](#competition-compliance)
17. [Credits](#credits)
18. [Running with Param 2 (fresh setup)](#running-with-param-2-fresh-setup)
19. [Known limitations](#known-limitations)

---

## The problem

Information about Indian scholarships is scattered across many places: the National Scholarship Portal, state portals such as MahaDBT, ministry websites, UGC/AICTE notices and guideline PDFs. Students who don't already know a scheme's official name rarely find it.

Language is a second barrier. A student who searches *"मुझे उच्च शिक्षा के लिए आर्थिक सहायता चाहिए"* should still find the *Central Sector Scheme of Scholarship for College and University Students*, even though its official text is in English.

ScholarshipSaathi solves this with **multilingual semantic retrieval**. It embeds both the student's question and the official scheme text with Param 2, compares them by cosine similarity, and returns the **original official information with a link to its source**. It does not generate answers.

## Key features

| Area | What it does |
|---|---|
| **Discover** | Natural-language search box, language selector, example queries, dataset statistics, and optional filters for state, education level, category, family income, "verified only" and "open only". |
| **Result cards** | Scheme name, sponsoring authority, description, level, states, benefits, eligibility highlights, deadline (only if verified), verification date, official link, match score (real Param 2 search only), and the official passages that matched. |
| **Details** | Every stored field: eligibility, benefits, income criteria, documents, process, deadline, official application URL, source document and excerpt. Shown with a verification disclaimer. |
| **Saved** | Bookmarks stored in the backend database: save, remove, open, compare, set reminders. |
| **Compare** | Two or three schemes side by side, with differences highlighted. |
| **Deadline reminders** | 7/3/1 days before a verified deadline, or a custom date. Shows upcoming, due-today and overdue states. In-app only: **no email or SMS is sent**. |
| **Search history** | Stored in the backend. View, repeat, delete one entry, or clear all. |
| **Languages** | Interface in English, हिन्दी and मराठी (hand-written text). Queries are accepted in all 22 scheduled Indian languages plus English. "Show results in" shows a scheme's Hindi or Marathi summary (and its official Marathi name, for Maharashtra schemes) when the dataset has one, and the official English text otherwise, with a label. The Hindi/Marathi summaries were written by the team from the official English text while preparing the dataset (with an AI coding assistant at build time, then stored as data); the running app never translates anything. |
| **Quick start** | One-click "describe yourself" tiles (girl student, SC/ST, OBC, disability, merit, PhD, school, Maharashtra) fill in the question and filters. |
| **About** | How the product works, how Param 2 is used, and where the data comes from. |
| **Transparency** | A search-mode banner always shows whether genuine Param 2 search, the development mock, or "search unavailable" is active. |

## Technology stack

| Layer | Technology |
|---|---|
| Backend | Python 3.10+, FastAPI, Pydantic v2, SQLAlchemy 2, SQLite |
| Frontend | Streamlit with custom CSS |
| Retrieval | BharatGen **Param 2 Embedding** API, NumPy cosine similarity, metadata filtering |
| HTTP | HTTPX (backend to Param 2), Requests (frontend to backend) |
| Testing | Pytest, FastAPI TestClient (HTTPX) |

There is no vector database. About 50 schemes, a few hundred passages, fit easily in a NumPy matrix. FAISS can be added later if the dataset grows.

## System architecture

```
┌──────────────────────────┐   HTTP/JSON   ┌─────────────────────────────────────────────┐
│  Streamlit frontend      │ ────────────▶ │  FastAPI backend (backend/main.py)          │
│  frontend/app.py         │               │                                             │
│  views/: discover, saved,│               │  routes/  → services/ → repositories/ → DB  │
│  compare, reminders,     │               │                                             │
│  history, about          │               │  search_service ── embedding_service ───────┼──▶ BharatGen Param 2
└──────────────────────────┘               │        │                (query embedding)   │    Embedding API
                                           │        ▼                                    │
                                           │  NumPy cosine similarity + filters          │
                                           │        │                                    │
                                           │        ▼                                    │
                                           │  SQLite: scholarships, chunks, embeddings,  │
                                           │  bookmarks, search_history, reminders       │
                                           └─────────────────────────────────────────────┘
        Offline pipeline:  data/scholarships_official.json
             → scripts/validate_dataset.py → scripts/import_scholarships.py (chunks)
             → scripts/generate_embeddings.py ──▶ Param 2 (passage embeddings) → SQLite
```

More detail is in [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).

```
backend/
  main.py  config.py  database.py  models.py  schemas.py
  routes/        search, scholarships, bookmarks, comparison, reminders, history
  services/      embedding_service, search_service, scholarship_service,
                 bookmark_service, reminder_service, history_service
  repositories/  scholarship_repository, bookmark_repository
  utils/         similarity.py (NumPy), text_processing.py (normalise + chunk),
                 language.py (rule-based script detection, no model)
frontend/        app.py, api_client.py, state.py, styles.py, i18n.py (EN/HI/MR text), views/, components/
scripts/         validate_dataset.py, import_scholarships.py, generate_embeddings.py
data/            scholarships_official.json, source_registry.json
evaluation/      eval_queries.json, run_evaluation.py
tests/           pytest suite
docs/            API.md, ARCHITECTURE.md
```

## Every model call this application makes

The application calls exactly **one** AI model, BharatGen **Param 2 Embedding**, in exactly **two** places:

| # | Where | When | Input | Output |
|---|---|---|---|---|
| 1 | `scripts/generate_embeddings.py` → `Param2EmbeddingProvider.embed_texts` | Offline, when scholarship records are added or changed | Official scheme passages (chunks) | One vector per passage, stored in `chunk_embeddings` |
| 2 | `backend/services/search_service.py` → `provider.embed_text(query)` | Once per `POST /api/v1/search` | The student's query text | One query vector, compared with the stored vectors |

`evaluation/run_evaluation.py` uses call #2 once for each evaluation query.

The application does **not** use:

- an LLM or any answer generation
- a reranker
- machine translation
- a second embedding model
- OpenAI, Claude, Gemini or Hugging Face inference
- any other outside API: no web fonts, no CDN, no analytics (Streamlit usage statistics are switched off in `.streamlit/config.toml`)

**Network calls at run time:** the Streamlit frontend calls only our own backend (`BACKEND_URL`, local), and the backend calls only the Param 2 Embedding API (`PARAM2_API_URL`). Links to official government portals open only when the student clicks them.

Ranking uses plain NumPy cosine similarity. Filters use structured database fields.
Language handling uses no model at all: the question's language is guessed from its Unicode script
(plus a short Hindi/Marathi word list for Devanagari) in `backend/utils/language.py`, interface text
comes from a fixed table in `frontend/i18n.py`, and Hindi/Marathi scheme text is shown only where the
dataset already holds it. The dataset's Hindi and Marathi summaries are stored as separate passages
(`summary_hindi`, `summary_marathi`), so Param 2 can match a Hindi question to the Hindi passage directly. Claude Code was used only as a coding assistant during development.

## Embedding workflow

**A. Indexing scholarships (offline)**
1. `validate_dataset.py` checks required fields, URLs, duplicates, dates and allowed values.
2. `import_scholarships.py` normalises whitespace and Unicode (NFC) without changing wording. It then splits each scheme into section-aware passages (overview, eligibility, benefits, process). Each passage is prefixed with the scheme name and authority, and long sections are split on sentence boundaries, including Devanagari `।`.
3. `generate_embeddings.py` sends the passages to Param 2 in batches. It validates every vector (numeric, finite, non-zero, consistent dimensions) and stores it with `model_id`, the actual `dimensions` and a hash of the source text.
4. If a scheme's text changes, its passage hash changes and the old vector is treated as stale. Re-running `generate_embeddings` updates only what changed. `--rebuild` re-embeds everything, for example after a model version change.

**B. Searching (online)**
1. The query is validated (2–500 characters, supported language, filters within range).
2. Param 2 embeds the query (model call #2).
3. Cosine similarity is computed against every stored passage vector from **the same model id**.
4. Structured filters are applied: state (All-India schemes are always included), level, category, income ceiling, verified only, open only.
5. Passages are grouped by scholarship. A scholarship's score is its best passage, and its top two passages are returned as the explanation.
6. Results below `SEARCH_MIN_SCORE` are hidden. If nothing passes, the user sees an honest "no relevant results" message.
7. The search is saved to the user's history.

## About the model: Param 2 Embedding

| | |
|---|---|
| Model | **Param 2 Embedding 1B** by BharatGen (Hugging Face card: `bharatgenai/Param2-Embedding-1.4B`) |
| What it does | Search by meaning across 22 scheduled Indian languages and English |
| Output | 2,048-dimension vectors (can be cut to 1,024 / 512 / 256; we use the full 2,048) |
| Max input | 2,048 tokens (our passages are at most ~900 characters, queries at most 500) |
| Strong / weak languages | Strongest in Hindi, Bengali, Gujarati; still weak in Manipuri. We evaluate English, Hindi and Marathi |
| Official pages | [Model page](https://bharatgen.com/models/text/param-2-embedding/) · [Model card](https://huggingface.co/bharatgenai/Param2-Embedding-1.4B) · [Event page](https://bharatgen.com/events/embeddathon/) |

## Param 2 integration status

**Live.** `Param2EmbeddingProvider` in `backend/services/embedding_service.py` follows only official sources:

| Detail | Value | Source |
|---|---|---|
| Endpoint | `POST <PARAM2_API_URL>` (an OpenAI-style `/v1/embeddings` URL, kept in `.env`) | BharatGen event API example |
| Authentication | `Authorization: Bearer <PARAM2_API_KEY>` (kept in `.env`, never committed) | BharatGen event API example |
| Request body | `{"model": "param2-embedding", "input": [texts...]}` | BharatGen event API example |
| Query instruction | Queries add `"instruction": "Retrieve text based on user query."`; scheme passages get **no** instruction | [Model card](https://huggingface.co/bharatgenai/Param2-Embedding-1.4B) |
| Response | `{"data": [{"index": i, "embedding": [...]}]}`, sorted by `index` | OpenAI-style format named in the model card |
| Vectors | 2048 dimensions, L2-normalised; similarity = dot product = cosine | Model card; confirmed from live responses |

It also handles batching (16 texts per call), retries with exponential backoff, `Retry-After` on HTTP 429, timeouts, 401/403 auth errors, 5xx errors and invalid-response detection. If the URL or key is missing, search returns **HTTP 503**. It never falls back to another model.

## Development mock mode

To test the UI before API access, set `EMBEDDING_PROVIDER=mock` in development only. `MockEmbeddingProvider`:

- is **not an AI model**. It hashes character trigrams, so it only matches shared spelling and **cannot** match Hindi queries to English text.
- is **refused** when `APP_MODE=competition`.
- **never writes vectors to the database**. Its vectors exist only in memory.
- labels every response `is_mock: true`, `mode: "mock"`, and the UI shows a "DEVELOPMENT MOCK MODE" banner.

Mock results must never be presented as semantic search, and mock evaluations are saved separately (`results_mock.json`, stamped "MOCK — NOT A REAL EVALUATION").

## Data sources and verification

All **117 records** in `data/scholarships_official.json` are linked to an **official government source**:
- the National Scholarship Portal, MahaDBT and Telangana ePASS;
- central ministries, UGC, AICTE and state departments.

No aggregators or blogs are used as sources. Each record stores its official `source_url`, `source_title`, an excerpt and a `verification_status`:

| Status | Meaning | Count (17 Dec 2026) |
|---|---|---|
| `verified` | All key fields confirmed on the official source on `verified_on` | 5 |
| `partially_verified` | Specific fields (quoted in `source_excerpt`) confirmed on an official page | 51 |
| `unverified` | Taken from official programme information but not yet re-checked by hand on the live page | 61 |

56 records carry a `verified_on` date. **18 records** had gaps (documents, deadlines, process) filled from a web search of public sources on 16 Dec 2026. Their `source_title` says so, and they are counted as `unverified` (see [`data/README_DATA.md`](data/README_DATA.md)).

**Why not everything is verified yet:** many official portals refused automated access. The errors included HTTP 403/503, timeouts and TLS certificate errors on sites such as education.gov.in, socialjustice.gov.in, tribal.nic.in, aicte-india.org and myscheme.gov.in. Every attempt and its result is logged in [`data/source_registry.json`](data/source_registry.json).

How the app handles this:
- Application status: 24 schemes are marked open and 6 closed (closed ones are labelled), from their official pages. The other 87 are `unknown`.
- Deadlines: 28 schemes have a specific deadline date. The rest carry a `deadline_note` describing the usual cycle; no dates are invented.
- Generic document lists are labelled "Usually required: …".
- The UI badges every record with its verification status and always links to the official page, so students confirm details at the source before applying.

**Updating records (admin process):**
1. Edit or add a record in `data/scholarships_official.json` (same field names; `id` is a stable slug).
2. Set `verification_status`, `verified_on` and `source_excerpt` after checking the official page by hand.
3. Run `python -m scripts.validate_dataset`, then `python -m scripts.import_scholarships`, then `python -m scripts.generate_embeddings`.

## Database schema

SQLite tables are created by SQLAlchemy (`backend/models.py`). Foreign keys are enforced, and deletes cascade.

| Table | Key columns | Constraints / indexes |
|---|---|---|
| `scholarships` | `id` (slug PK), name, sponsoring_authority, description, eligibility, education_levels_json, category, states_json, benefits, income_criteria, income_limit_inr, required_documents, application_process, application_deadline, deadline_note, application_url, source_url, source_title, source_excerpt, verified_on, verification_status, application_status, is_mock, content_hash, created_at, updated_at | unique name; idx category, deadline, verification_status, is_mock |
| `scholarship_chunks` | id, scholarship_id → scholarships, chunk_index, section, text, text_hash | unique (scholarship_id, chunk_index) |
| `chunk_embeddings` | id, chunk_id → chunks, model_id, dimensions, vector_json, source_text_hash, created_at | unique (chunk_id, model_id); idx model_id |
| `bookmarks` | id, user_id, scholarship_id → scholarships, created_at | unique (user_id, scholarship_id) |
| `search_history` | id, user_id, query, language, filters_json, result_count, search_mode, created_at | idx user_id, created_at |
| `reminders` | id, user_id, scholarship_id → scholarships, reminder_date, deadline_date, note, status, created_at | unique (user_id, scholarship_id, reminder_date) |

Vector dimensions are **read from the model's actual response** and stored for each row; they are never hard-coded.

## API endpoints

Interactive docs are at `http://127.0.0.1:8000/docs` once the backend is running. Full reference: [docs/API.md](docs/API.md).

| Method | Path | Purpose |
|---|---|---|
| GET | `/health` | Liveness check and current search mode |
| GET | `/api/v1/scholarships` | Paginated list with filters (`state`, `education_level`, `category`, `max_family_income_inr`, `verified_only`, `open_only`, `q`) |
| GET | `/api/v1/scholarships/facets` | Filter options and dataset statistics |
| GET | `/api/v1/scholarships/{id}` | Full scholarship detail |
| GET | `/api/v1/search/status` | Search mode: `param2` / `mock` / `unavailable`, plus indexing progress |
| POST | `/api/v1/search` | Semantic search (503 if Param 2 is not configured) |
| GET / POST | `/api/v1/bookmarks` | List / add a bookmark (`user_id` required) |
| DELETE | `/api/v1/bookmarks/{scholarship_id}` | Remove a bookmark |
| POST | `/api/v1/compare` | Compare 2–3 scholarships |
| GET / POST | `/api/v1/reminders` | List / create reminders |
| DELETE | `/api/v1/reminders/{reminder_id}` | Remove a reminder |
| GET / DELETE | `/api/v1/history` | List / clear search history |
| DELETE | `/api/v1/history/{history_id}` | Delete one history entry |

## Setup on Windows 11

Run these in the VS Code terminal (PowerShell) from the project folder.

```powershell
# 1. Create the virtual environment (once)
python -m venv .venv

# 2. Activate it (every new terminal)
.\.venv\Scripts\Activate.ps1
#    If PowerShell blocks scripts:  Set-ExecutionPolicy -Scope CurrentUser RemoteSigned

# 3. Install dependencies (once)
pip install -r requirements.txt

# 4. Create your local config (once). Then edit .env.
copy .env.example .env

# 5. Validate the data, create the SQLite database and import the scholarships
python -m scripts.validate_dataset
python -m scripts.import_scholarships

# 6. (After Param 2 is configured) generate passage embeddings
python -m scripts.generate_embeddings

# 7. Start the backend (terminal 1)
uvicorn backend.main:app --reload

# 8. Start the frontend (terminal 2, after activating .venv)
streamlit run frontend/app.py

# 9. Run the tests
pytest
```

The backend runs at http://127.0.0.1:8000 (docs at `/docs`) and the frontend at http://localhost:8501. The frontend finds the backend through `BACKEND_URL`.

**Starting again after restarting VS Code:** open two terminals and run `.\.venv\Scripts\Activate.ps1` in each. Then run `uvicorn backend.main:app --reload` in one and `streamlit run frontend/app.py` in the other. The database persists in `data/scholarshipsaathi.db`.

**Git:**
```powershell
git init
git add .
git commit -m "ScholarshipSaathi initial commit"
git branch -M main
git remote add origin https://github.com/<your-username>/scholarshipsaathi.git
git push -u origin main
```
`.env` and `*.db` are in `.gitignore`. Never commit API keys.

## Environment variables

| Variable | Default | Description |
|---|---|---|
| `APP_MODE` | `development` | `competition` forbids the mock provider |
| `EMBEDDING_PROVIDER` | `param2` | `param2`, `mock` (dev only) or `none` |
| `PARAM2_API_URL` | *(empty)* | From the official Param 2 documentation |
| `PARAM2_API_KEY` | *(empty)* | Secret, kept in `.env` only |
| `PARAM2_MODEL` | *(empty)* | Official model identifier; stored with every vector |
| `PARAM2_TIMEOUT_SECONDS` | `30` | HTTP timeout |
| `PARAM2_MAX_RETRIES` | `3` | Retries on timeout, 429 and 5xx |
| `PARAM2_BATCH_SIZE` | `16` | Passages per request (follow the official limit) |
| `DATABASE_URL` | `sqlite:///data/scholarshipsaathi.db` | SQLAlchemy URL |
| `SEARCH_MIN_SCORE` | `0.30` | Hides weak matches; calibrate with the threshold sweep |
| `SEARCH_DEFAULT_TOP_K` | `10` | Default number of results |
| `CHUNK_MAX_CHARS` | `900` | Maximum passage length |
| `CORS_ORIGINS` | `http://localhost:8501,http://127.0.0.1:8501` | Allowed frontend origins |
| `BACKEND_URL` | `http://127.0.0.1:8000` | Used by the Streamlit frontend |

## Testing

```powershell
pytest
```

The suite uses an in-memory SQLite database, so your real database is never touched. It covers:

- scholarship create, read, list, pagination, filters and facets
- relationships and cascades, unique and foreign-key constraints
- bookmarks, comparison, reminders (including date logic) and history
- cosine similarity, vector validation (zero, NaN, dimension mismatch) and text normalisation/chunking with Devanagari
- embedding-provider gating: Param 2 not configured → 503, and the mock refused in competition mode
- Param 2 HTTP error handling (401/403, 429 with retry, timeout, 5xx, malformed vectors) using `httpx.MockTransport`
- search ranking, grouping, filters, thresholds and stale or foreign-model vectors
- ingestion validation and import idempotency, plus a guard that the mock can never write embeddings
- evaluation-metric maths

Ranking tests use a test-only keyword-count `FakeProvider` defined in `tests/conftest.py`. It checks the grouping and filtering logic only and says nothing about retrieval quality.

## Evaluation methodology

`evaluation/eval_queries.json` holds **64 labelled queries**: 11 English, 26 Hindi (including romanised Hinglish) and 27 Marathi. 26 are **cross-language** (Hindi/Marathi question, English scheme text) and 6 are off-topic **no-result** queries such as "best biryani recipe in Hyderabad". Each query lists its expected relevant scholarship IDs.

```powershell
python -m evaluation.run_evaluation                     # real Param 2 run → evaluation/results_param2.json
python -m evaluation.run_evaluation --sweep-thresholds  # metrics at thresholds 0.10–0.70
```

| Metric | Definition |
|---|---|
| Recall@5 | Fraction of a query's expected schemes found in the top 5 |
| MRR@10 | Mean of 1 / rank of the first expected scheme in the top 10 |
| Cross-language success | Share of cross-language queries with at least one expected scheme in the top 5 |
| No-result accuracy | Share of off-topic queries that return zero results above the threshold |

### Results (real Param 2 run, 16 Dec 2026, 117 schemes, 514 passages, threshold 0.55)

| | Recall@5 | MRR@10 | n |
|---|---|---|---|
| **All answerable queries** | **0.739** | **0.826** | 58 |
| English | 0.748 | 0.838 | 8 |
| Hindi (incl. Hinglish) | 0.701 | 0.758 | 24 |
| Marathi | 0.772 | 0.886 | 26 |

- **Cross-language success: 0.885.** A Hindi or Marathi question finds a correct English-language scheme in the top 5 in 23 of 26 cases.
- **No-result accuracy: 1.0.** All 6 off-topic questions correctly return nothing.

### Compared with keyword search (same queries, same passages)

`python -m evaluation.keyword_baseline` ranks the same 514 passages with BM25 keyword matching, with no model (`evaluation/results_keyword_bm25.json`).

| | Param 2 Embedding | Keyword search (BM25) |
|---|---|---|
| Recall@5 (all) | **0.739** | 0.403 |
| MRR@10 (all) | **0.826** | 0.526 |
| English Recall@5 | **0.748** | 0.671 |
| Hindi Recall@5 | **0.701** | 0.272 |
| Marathi Recall@5 | **0.772** | 0.440 |
| Cross-language success | **0.885** | 0.500 |
| Off-topic queries correctly answered with nothing | **1.0** | 0.0 |

Keyword search does reasonably on English, because the scheme text is mostly English. It falls apart when the student's words differ from the official words, which is the usual case for Hindi and Marathi questions. It also returns *something* for every off-topic question, because any shared word counts as a match. Param 2 nearly doubles Hindi recall and lets us reject off-topic questions with a similarity cut-off.

**Label update (v2), stated openly.** The first 24 queries were written when the dataset had 46 schemes. After 31 more official schemes were added, 39 of them were added to 19 queries' expected answers where the scheme's own data clearly fits (education level, category, state, purpose). Labels were decided from the scheme data, not from model output, and every addition is listed per query in `labels_added_v2`. With the **original labels** (and the earlier 77-scheme dataset) the scores were Recall@5 0.763, MRR@10 0.759, cross-language 0.769 and no-result 1.0 (`evaluation/results_param2_original_labels.json`). With the v2 labels on 77 schemes they were Recall@5 0.768, MRR@10 0.862. Adding 40 more state schemes (see Data sources) lowered the scores slightly, because more schemes now compete for the top five and the newest state schemes are not yet in the expected-answer lists.

**Threshold choice (`SEARCH_MIN_SCORE = 0.55`).** From the sweep, recall is unchanged from 0.10 up to 0.60, and no-result accuracy reaches 1.0 from 0.50. The best-scoring off-topic query scored 0.46, and the lowest top-1 score of any answerable query was 0.64. 0.55 sits in the middle of that gap. Scores are similarity values, not probabilities of eligibility.

**Limitations seen.** Romanised Hindi/Marathi queries ("mujhe engineering ke liye scholarship chahiye") are the weakest group. Broad queries ("scholarship for girls") have many correct answers, so Recall@5 is capped by the five slots. For engineering queries, the AICTE schemes (Pragati, Swanath) ranked 10th and 12th in our spot check. Their text says "technical education", not "engineering". Full per-query results are in `evaluation/results_param2.json`. A spot check with six plain-language queries, ranks included, is in [`evaluation/evaluation_results.md`](evaluation/evaluation_results.md).

## Repository layout

| Checklist location | In this repo |
|---|---|
| `README.md` | this file |
| `.env.example` | variable names only (the key goes in the form, never in the repo) |
| `.gitignore` | lists `.env` and `.env.*` |
| `requirements.txt` | Python dependencies |
| `src/` (all code) | **`backend/`** (FastAPI API, search, Param 2 client, database) and **`frontend/`** (Streamlit interface), plus `scripts/` (import, embed, validate) and `tests/` (127 tests). See [`src/README.md`](src/README.md) |
| `evaluation/` | 64 labelled queries, Param 2 outputs and results, keyword-search (BM25) comparison |
| `extra/` | explainer and app demo videos |

## Languages tested

- **Evaluated with labelled queries:** English (11), Hindi including romanised Hinglish (26), Marathi (27). 64 queries in total, see [Evaluation](#evaluation-methodology).
- **Supported for search:** all 22 scheduled Indian languages plus English, because Param 2 Embedding is multilingual and the app auto-detects the script. We did not evaluate the other 19 languages with labelled queries. BharatGen notes that Manipuri is still weak for this model.
- **App interface:** English, Hindi and Marathi. All interface text was written by us; no translation model is used.

## Competition compliance

- ✅ The only AI model is BharatGen Param 2 Embedding. Every call site is listed [above](#every-model-call-this-application-makes).
- ✅ No LLM, reranker, translation service, or OpenAI/Claude/Gemini/Hugging Face inference.
- ✅ No guessed Param 2 API details. The integration is completed only from the official documentation.
- ✅ No silent fallback: an unconfigured Param 2 returns HTTP 503.
- ✅ The mock is dev-only, refused in competition mode, never persisted, and always labelled.
- ✅ Vectors are tagged with `model_id`, and vectors from other models are never mixed in.
- ✅ Secrets live only in `.env`, which is git-ignored. `.env.example` holds placeholders only. The event API access is used only by this team and is never committed or shared.
- ✅ AI coding tools (Claude Code) were used to help write the code, which the rules allow. Nothing from them runs inside the product.
- ✅ Original work. Open-source libraries and public data are credited below.

## Credits

**Open-source libraries** (installed from PyPI, used under their own licences):

| Library | Used for | Licence |
|---|---|---|
| [FastAPI](https://fastapi.tiangolo.com/) | Backend API | MIT |
| [Uvicorn](https://www.uvicorn.org/) | ASGI server | BSD-3-Clause |
| [Pydantic](https://docs.pydantic.dev/) | Request and response validation | MIT |
| [SQLAlchemy](https://www.sqlalchemy.org/) | Database access (SQLite) | MIT |
| [NumPy](https://numpy.org/) | Cosine similarity and vector maths | BSD-3-Clause |
| [Streamlit](https://streamlit.io/) | Frontend | Apache-2.0 |
| [HTTPX](https://www.python-httpx.org/) | Param 2 API client | BSD-3-Clause |
| [Requests](https://requests.readthedocs.io/) | Frontend → backend calls | Apache-2.0 |
| [python-dotenv](https://github.com/theskumar/python-dotenv) | Loading `.env` | BSD-3-Clause |
| [pytest](https://pytest.org/) | Tests | MIT |

**Fonts and icons:** the device's own system fonts (no web-font service is called), and Material Symbols (Apache-2.0, bundled with Streamlit and served locally).

**AI model:** BharatGen Param 2 Embedding 1B ([model page](https://bharatgen.com/models/text/param-2-embedding/)), accessed through the event-only API provided for the Embeddathon.

**Scholarship data:** public information from official Government of India and state government portals. The main ones are:
- National Scholarship Portal (scholarships.gov.in)
- MahaDBT Maharashtra (mahadbt.maharashtra.gov.in)
- Ministry of Tribal Affairs (tribal.nic.in)
- Department of Social Justice and Empowerment (dosje.gov.in)
- AICTE
- UGC

Every record links to its own official source. The full list, with access dates, is in [`data/source_registry.json`](data/source_registry.json). Scheme names, eligibility and amounts belong to the issuing departments. ScholarshipSaathi only organises and links to them.

## Running with Param 2 (fresh setup)

1. Copy `.env.example` to `.env` and fill in `PARAM2_API_URL` and `PARAM2_API_KEY` from the BharatGen access email. Set `APP_MODE=competition`.
2. `python -m scripts.import_scholarships`, then `python -m scripts.generate_embeddings`. The second command embeds every passage once and stores the vectors; only new or changed passages are embedded again later.
3. Start the backend and frontend. `GET /api/v1/search/status` should show `"mode": "param2"` with all passages embedded.
4. Optional: `python -m evaluation.run_evaluation --sweep-thresholds` to re-check the threshold.

## Known limitations

- **Anonymous session identity.** Bookmarks, reminders and history use a random ID generated by the browser session. This is **not authentication or security**: anyone who knows an ID can read that ID's data, and clearing the session loses access to it. No personal information is collected.
- **Reminders are in-app only.** No email or SMS is sent.
- **Data verification.** Most records are still `unverified` (see above). For 18 schemes, gaps in benefits, eligibility and income rules were filled from a web search of public pages (16 Dec 2026), and those records are labelled as such in `source_title`. In 71 records the document list is a general checklist, not the scheme's official list. Always check the official website before applying.
- **Event-only API.** Search needs live Param 2 API access. If the API is unavailable, search returns HTTP 503 with a clear message. Browsing, filters, bookmarks, comparison and reminders still work.
- **Link checks.** Some government portals reject automated checks (certificate-chain errors, timeouts, 403) but open in a normal browser.
- **Exact-match filters.** The state, level and category filters use exact structured values. Schemes whose official text doesn't state a numeric income ceiling are never excluded by the income filter.

---

*Scholarship information is provided for discovery purposes. Please verify the latest eligibility criteria and application status on the official government website before applying.*
