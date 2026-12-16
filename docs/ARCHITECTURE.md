# Architecture

```mermaid
flowchart LR
    subgraph Frontend [Streamlit frontend]
        UI[Discover / Saved / Compare / Reminders / History / About]
        AC[api_client.py]
        UI --> AC
    end

    subgraph Backend [FastAPI backend]
        R[routes/*] --> S[services/*]
        S --> REPO[repositories/*]
        REPO --> DB[(SQLite)]
        S --> SS[search_service]
        SS --> ES[embedding_service<br/>Param2EmbeddingProvider]
        SS --> SIM[utils/similarity.py<br/>NumPy cosine]
    end

    AC -- HTTP JSON --> R
    ES -- "query embedding (1 call / search)" --> P2[(BharatGen Param 2<br/>Embedding API)]

    subgraph Offline [Offline data pipeline]
        J[data/scholarships_official.json] --> V[validate_dataset.py]
        V --> I[import_scholarships.py<br/>normalise + chunk]
        I --> DB
        G[generate_embeddings.py] -- "passage embeddings" --> P2
        G --> DB
    end
```

## Layers

| Layer | Responsibility |
|---|---|
| `routes/` | HTTP only: parse and validate input (Pydantic), map exceptions to status codes |
| `services/` | Business logic: search, ranking, comparison, reminder date rules, history |
| `repositories/` | SQLAlchemy queries and the shared metadata-filter function |
| `utils/similarity.py` | Vector validation and cosine similarity (pure NumPy) |
| `utils/text_processing.py` | NFC/whitespace normalisation, section-aware sentence chunking |
| `services/embedding_service.py` | Provider interface, Param 2 HTTP client (retries, errors), dev-only mock, factory |

## Search sequence

```
Student ──query──▶ Streamlit ──POST /api/v1/search──▶ FastAPI
  FastAPI: validate → provider = get_embedding_provider()   (None → 503)
         → index = cached matrix of L2-normalised passage vectors for provider.model_id
           (stale vectors, whose text hash changed, and other models' vectors are excluded)
         → q = Param2.embed_text(query)                     ◀── the only model call
         → scores = matrix · q̂
         → keep passages of scholarships passing filters, score ≥ SEARCH_MIN_SCORE
         → group by scholarship (best passage = score, top 2 passages shown)
         → save history → JSON response
```

## Design decisions

- **NumPy instead of a vector DB.** About 50 schemes and a few hundred passages fit in memory, so a brute-force dot product takes well under 1 ms. The index is cached and rebuilt only when the stored embeddings change.
- **Section-aware chunks with a name prefix.** Eligibility and benefit passages still carry the scheme's identity, which helps retrieval and also gives explainable "matched passages".
- **Filters applied after scoring.** The dataset is small enough that all passages are scored and the filters are then applied.
- **Model-tagged vectors.** `chunk_embeddings` has a unique (chunk_id, model_id) key. Search only reads vectors for the active model, so a model change never mixes vector spaces.
- **No silent fallback.** If Param 2 is not configured, search returns 503, while browsing with structured filters keeps working.
