"""Retrieval evaluation for ScholarshipSaathi.

Usage (from the project root, after Param 2 is configured and embeddings are generated):

    python -m evaluation.run_evaluation
    python -m evaluation.run_evaluation --sweep-thresholds
    python -m evaluation.run_evaluation --allow-mock      # DEV ONLY, writes results_mock.json

Metrics (computed from actual search runs — nothing is estimated or invented):
  * Recall@5         – share of a query's expected scholarships found in the top 5
  * MRR@10           – 1 / rank of the first expected scholarship in the top 10 (0 if none)
  * Cross-language   – share of cross-language queries with >=1 expected result in the top 5
  * No-result acc.   – share of off-topic queries that return zero results above the threshold
"""
from __future__ import annotations

import argparse
import dataclasses
import json
import sys
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

from backend.config import settings
from backend.database import SessionLocal, init_db
from backend.schemas import SearchRequest
from backend.services import search_service
from backend.services.embedding_service import get_embedding_provider

HERE = Path(__file__).resolve().parent
QUERIES_PATH = HERE / "eval_queries.json"
MOCK_STAMP = "MOCK — NOT A REAL EVALUATION"


def load_queries(path: Path = QUERIES_PATH) -> list[dict]:
    with open(path, encoding="utf-8") as fh:
        data = json.load(fh)
    return data["queries"] if isinstance(data, dict) else data


def recall_at_k(ranked: list[str], expected: list[str], k: int = 5) -> float:
    if not expected:
        return 0.0
    return len(set(ranked[:k]) & set(expected)) / len(set(expected))


def reciprocal_rank(ranked: list[str], expected: list[str], k: int = 10) -> float:
    for i, sid in enumerate(ranked[:k], start=1):
        if sid in expected:
            return 1.0 / i
    return 0.0


def _mean(xs: list[float]) -> float | None:
    return round(sum(xs) / len(xs), 4) if xs else None


def run_queries(db, provider, queries: list[dict]) -> list[dict]:
    """Run every query once with threshold 0 and keep all scores (thresholds are applied afterwards)."""
    original = search_service.settings
    search_service.settings = dataclasses.replace(original, search_min_score=-1.0)
    try:
        rows = []
        for q in queries:
            resp = search_service.search(db, SearchRequest(query=q["query"], language=q.get("language", "auto"),
                                                           top_k=10, user_id=None), provider=provider)
            rows.append({
                **q,
                "ranked": [(r.scholarship.id, r.score) for r in resp.results],
            })
        return rows
    finally:
        search_service.settings = original


def score(rows: list[dict], threshold: float) -> dict:
    per_query, by_lang, by_type = [], defaultdict(lambda: defaultdict(list)), defaultdict(lambda: defaultdict(list))
    cross_hits, no_result_ok = [], []
    for row in rows:
        ranked = [sid for sid, s in row["ranked"] if s >= threshold]
        expected = row.get("expected_ids") or []
        entry = {"id": row["id"], "query": row["query"], "language": row["language"], "type": row["type"],
                 "top5": [(sid, round(s, 4)) for sid, s in row["ranked"] if s >= threshold][:5]}
        if row["type"] == "no_result":
            ok = len(ranked) == 0
            no_result_ok.append(1.0 if ok else 0.0)
            entry["no_result_correct"] = ok
        else:
            if not expected:
                entry["skipped"] = "no expected_ids"
                per_query.append(entry)
                continue
            r5, rr = recall_at_k(ranked, expected), reciprocal_rank(ranked, expected)
            entry.update(recall_at_5=round(r5, 4), reciprocal_rank=round(rr, 4))
            by_lang[row["language"]]["recall"].append(r5)
            by_lang[row["language"]]["rr"].append(rr)
            by_type[row["type"]]["recall"].append(r5)
            by_type[row["type"]]["rr"].append(rr)
            if row["type"] == "cross_language":
                cross_hits.append(1.0 if set(ranked[:5]) & set(expected) else 0.0)
        per_query.append(entry)

    all_recall = [v for d in by_type.values() for v in d["recall"]]
    all_rr = [v for d in by_type.values() for v in d["rr"]]
    return {
        "threshold": threshold,
        "overall": {"recall_at_5": _mean(all_recall), "mrr_at_10": _mean(all_rr), "queries_scored": len(all_recall)},
        "by_language": {k: {"recall_at_5": _mean(v["recall"]), "mrr_at_10": _mean(v["rr"]), "n": len(v["recall"])}
                        for k, v in sorted(by_lang.items())},
        "by_type": {k: {"recall_at_5": _mean(v["recall"]), "mrr_at_10": _mean(v["rr"]), "n": len(v["recall"])}
                    for k, v in sorted(by_type.items())},
        "cross_language_success_rate": _mean(cross_hits),
        "no_result_accuracy": _mean(no_result_ok),
        "per_query": per_query,
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--allow-mock", action="store_true", help="DEV ONLY: run with the mock provider (labelled MOCK).")
    ap.add_argument("--sweep-thresholds", action="store_true", help="Report metrics for thresholds 0.10–0.70.")
    ap.add_argument("--queries", type=Path, default=QUERIES_PATH)
    args = ap.parse_args(argv)

    init_db()
    provider = get_embedding_provider()
    if provider is None:
        print("Param 2 Embedding is not configured — cannot run a real evaluation. See README 'Competition day checklist'.")
        return 1
    if provider.is_mock and not args.allow_mock:
        print("Refusing to evaluate with the development mock provider. Use --allow-mock for a labelled dev-only run.")
        return 1

    queries = load_queries(args.queries)
    with SessionLocal() as db:
        try:
            rows = run_queries(db, provider, queries)
        except search_service.SearchUnavailable as exc:
            print(f"Search unavailable: {exc}")
            return 1

    report = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "model_id": provider.model_id,
        "is_mock": provider.is_mock,
        "label": MOCK_STAMP if provider.is_mock else "Param 2 Embedding evaluation",
        "num_queries": len(queries),
        "configured_threshold": settings.search_min_score,
        "result": score(rows, settings.search_min_score),
    }
    if args.sweep_thresholds:
        report["threshold_sweep"] = [
            {k: v for k, v in score(rows, round(t, 2)).items() if k != "per_query"}
            for t in [0.10, 0.20, 0.30, 0.40, 0.50, 0.60, 0.70]
        ]

    out = HERE / ("results_mock.json" if provider.is_mock else "results_param2.json")
    out.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")

    r = report["result"]
    if provider.is_mock:
        print(f"*** {MOCK_STAMP} ***")
    print(f"Model: {provider.model_id}   threshold: {settings.search_min_score}")
    print(f"Recall@5: {r['overall']['recall_at_5']}   MRR@10: {r['overall']['mrr_at_10']}   "
          f"(n={r['overall']['queries_scored']})")
    for lang, m in r["by_language"].items():
        print(f"  {lang:<10} Recall@5={m['recall_at_5']}  MRR@10={m['mrr_at_10']}  n={m['n']}")
    print(f"Cross-language success: {r['cross_language_success_rate']}")
    print(f"No-result accuracy:     {r['no_result_accuracy']}")
    if args.sweep_thresholds:
        print("\nThreshold sweep (pick the value that keeps recall high AND no-result accuracy high):")
        for s in report["threshold_sweep"]:
            print(f"  t={s['threshold']:.2f}  Recall@5={s['overall']['recall_at_5']}  MRR={s['overall']['mrr_at_10']}  "
                  f"cross={s['cross_language_success_rate']}  no-result={s['no_result_accuracy']}")
    print(f"\nSaved: {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
