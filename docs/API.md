# ScholarshipSaathi API reference

Base URL: `http://127.0.0.1:8000`. Interactive OpenAPI docs: `/docs`.

All responses are JSON. Errors use FastAPI's shape, `{"detail": "..."}`, or a list of validation errors for 422.

`user_id` is an anonymous session identifier: 8–64 characters from `[A-Za-z0-9_-]`. It is **not authentication**.

## Health

### `GET /health`
```json
{"status": "ok", "app_mode": "development", "search_mode": "unavailable | mock | param2"}
```

## Scholarships (database browsing — no model calls)

### `GET /api/v1/scholarships`
| Query param | Type | Notes |
|---|---|---|
| `page` | int ≥ 1 | default 1 |
| `page_size` | 1–100 | default 20 |
| `state` | str | Selecting a state also includes All-India schemes; `All India` returns only national schemes; `All` means no filter |
| `education_level` | str | School, Undergraduate, Postgraduate, PhD, Diploma, Other |
| `category` | str | case-insensitive exact match |
| `max_family_income_inr` | int | Excludes only schemes whose stated numeric ceiling is lower |
| `verified_only` | bool | `verification_status == "verified"` |
| `open_only` | bool | `application_status == "open"` |
| `q` | str ≤ 100 | plain keyword match on name, description, authority and eligibility (not AI) |

Response: `{"items": [ScholarshipSummary], "total": int, "page": int, "page_size": int}`

### `GET /api/v1/scholarships/facets`
Returns `states`, `education_levels`, `categories`, `total_scholarships`, `verified_scholarships`, `states_covered` and `with_deadline`.

### `GET /api/v1/scholarships/{id}`
Returns a `ScholarshipDetail` (all fields), or 404.

## Search (one Param 2 call per request)

### `GET /api/v1/search/status`
```json
{"mode": "param2|mock|unavailable", "app_mode": "...", "provider_configured": true,
 "model_id": "param2:<model>", "embedded_chunks": 180, "total_chunks": 180, "message": "..."}
```

### `POST /api/v1/search`
```json
{
  "query": "महाराष्ट्र में इंजीनियरिंग की पढ़ाई के लिए छात्रवृत्ति",
  "language": "auto",
  "filters": {"state": "Maharashtra", "education_level": "Undergraduate", "category": null,
              "max_family_income_inr": 300000, "verified_only": false, "open_only": false},
  "top_k": 10,
  "user_id": "a1b2c3d4e5f6"
}
```

Validation:

- `query` is 2–500 characters after trimming whitespace.
- `language` must be one of `auto, english, hindi, marathi, tamil, bengali, gujarati, telugu, kannada, malayalam, punjabi, odia, urdu, assamese`. It is recorded only; no translation is done.
- `top_k` is between 1 and 50.

Response:
```json
{
  "query": "...", "language": "auto", "mode": "param2", "model_id": "param2:<model>", "is_mock": false,
  "results": [
    {"scholarship": {"id": "...", "name": "...", "...": "..."},
     "score": 0.71,
     "passages": [{"section": "eligibility", "text": "...", "score": 0.71}]}
  ],
  "total_candidates": 46, "min_score": 0.3, "notice": null
}
```
`score` is cosine similarity between the query and the best-matching official passage. **It is not a probability of eligibility.**

| Status | Meaning |
|---|---|
| 200 | OK (`results` may be empty, with an explanatory `notice`) |
| 422 | Invalid input |
| 429 | Param 2 rate limit |
| 502 | Param 2 auth or upstream error |
| 503 | Param 2 not configured, or nothing embedded yet (no fallback) |
| 504 | Param 2 timeout |

## Bookmarks
| Method | Path | Body / params | Result |
|---|---|---|---|
| GET | `/api/v1/bookmarks?user_id=` | | `[BookmarkOut]`, newest first |
| POST | `/api/v1/bookmarks` | `{"user_id", "scholarship_id"}` | 201 created / 200 already saved / 404 unknown scholarship |
| DELETE | `/api/v1/bookmarks/{scholarship_id}?user_id=` | | 200, or 404 |

## Compare
`POST /api/v1/compare` with body `{"scholarship_ids": ["a", "b", "c"]}` (2–3 unique IDs).

The response contains `scholarships` (full details) and `rows`: `[{field, label, values[], differs}]`.

- `differs` is true when the known values differ, or when some schemes state the field and others don't.
- Returns 404 if any ID is unknown, and 422 for fewer than 2, more than 3, or duplicate IDs.

## Reminders (in-app only)
| Method | Path | Notes |
|---|---|---|
| GET | `/api/v1/reminders?user_id=` | Sorted by reminder date. `state`: `upcoming`, `due_today`, `overdue` or `deadline_passed` |
| POST | `/api/v1/reminders` | `{"user_id", "scholarship_id", "days_before": 1/3/7}` **or** `{"custom_date": "YYYY-MM-DD"}`, plus an optional `note` |
| DELETE | `/api/v1/reminders/{id}?user_id=` | 404 if not found or owned by another user |

The POST returns 422 when:

- `days_before` is used on a scheme without a verified deadline
- the reminder date is in the past
- the reminder date is after the deadline
- the reminder is a duplicate
- both options, or neither, are given

## Search history
| Method | Path | Result |
|---|---|---|
| GET | `/api/v1/history?user_id=` | Latest 100 searches: query, language, filters, result_count, search_mode, created_at |
| DELETE | `/api/v1/history?user_id=` | Clears all; returns `deleted` |
| DELETE | `/api/v1/history/{id}?user_id=` | Deletes one entry, or 404 |
