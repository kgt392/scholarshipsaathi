"""Test the same three needs in all 22 scheduled Indian languages + English, with real Param 2 calls.

    python -m evaluation.run_22lang        -> evaluation/results_22lang.json

Pass = at least one expected scheme in the top 5 above SEARCH_MIN_SCORE (0.55).
Questions were written by the team; not every language was reviewed by a native speaker.
"""
from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

from backend.config import settings
from backend.database import SessionLocal, init_db
from backend.schemas import SearchRequest
from backend.services import search_service
from backend.services.embedding_service import get_embedding_provider
from evaluation.run_evaluation import reciprocal_rank

HERE = Path(__file__).resolve().parent


def main() -> int:
    spec = json.loads((HERE / "eval_queries_22lang.json").read_text(encoding="utf-8"))
    provider = get_embedding_provider()
    if provider is None:
        raise SystemExit("Param 2 is not configured.")
    init_db()
    thr = settings.search_min_score
    rows, per_lang = [], {}
    with SessionLocal() as db:
        for lang, qs in spec["queries"].items():
            hits = []
            for need, q in qs.items():
                resp = search_service.search(db, SearchRequest(query=q, language="auto", top_k=10, user_id=None),
                                             provider=provider)
                ranked = [(r.scholarship.id, round(r.score, 4)) for r in resp.results if r.score >= thr]
                ids = [i for i, _ in ranked]
                exp = spec["expected"][need]
                hit = bool(set(ids[:5]) & set(exp))
                hits.append(hit)
                rows.append({"language": lang, "need": need, "query": q, "detected": resp.detected_language,
                             "pass": hit, "reciprocal_rank": round(reciprocal_rank(ids, exp), 4),
                             "top5": ranked[:5]})
                print(f"{lang:10s} {need:18s} {'PASS' if hit else 'fail'}  top1={ranked[0] if ranked else None}", flush=True)
            per_lang[lang] = f"{sum(hits)}/{len(hits)}"
    passed = sum(r["pass"] for r in rows)
    out = {"generated_at": datetime.now(timezone.utc).isoformat(), "threshold": thr,
           "passed": passed, "total": len(rows), "pass_rate": round(passed / len(rows), 4),
           "mrr": round(sum(r["reciprocal_rank"] for r in rows) / len(rows), 4),
           "per_language": per_lang, "rows": rows}
    (HERE / "results_22lang.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"\nPASSED {passed}/{len(rows)} = {out['pass_rate']}  MRR {out['mrr']}")
    print(per_lang)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
