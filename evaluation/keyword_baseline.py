"""Keyword-search baseline (BM25) on the same labelled queries, for comparison with Param 2.

No AI model is used here: this is classic word-overlap ranking (Okapi BM25) over exactly the same
scheme passages that Param 2 searches. It answers the question "what does semantic search add?".

    python -m evaluation.keyword_baseline        → evaluation/results_keyword_bm25.json

A scheme's score is its best passage score. Off-topic queries count as "no result" only when no
passage shares a word with the query (keyword search has no meaningful similarity cut-off).
"""
from __future__ import annotations

import json
import math
import re
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

from backend.database import SessionLocal, init_db
from backend.models import ScholarshipChunk
from evaluation.run_evaluation import load_queries, score

HERE = Path(__file__).resolve().parent
OUT = HERE / "results_keyword_bm25.json"
TOKEN = re.compile(r"\w+", re.UNICODE)
K1, B = 1.5, 0.75


def tokens(text: str) -> list[str]:
    return [t for t in TOKEN.findall(text.lower()) if len(t) > 1]


def build_index(chunks: list[tuple[str, str]]):
    docs = [(sid, Counter(tokens(text))) for sid, text in chunks]
    df = Counter()
    for _, tf in docs:
        df.update(tf.keys())
    n = len(docs)
    avgdl = sum(sum(tf.values()) for _, tf in docs) / max(n, 1)
    idf = {w: math.log(1 + (n - c + 0.5) / (c + 0.5)) for w, c in df.items()}
    return docs, idf, avgdl


def bm25_rank(query: str, docs, idf, avgdl, top_k: int = 10) -> list[tuple[str, float]]:
    q = tokens(query)
    best: dict[str, float] = defaultdict(float)
    for sid, tf in docs:
        dl = sum(tf.values())
        s = 0.0
        for w in q:
            f = tf.get(w)
            if f:
                s += idf[w] * f * (K1 + 1) / (f + K1 * (1 - B + B * dl / avgdl))
        if s > best[sid]:
            best[sid] = s
    ranked = sorted(((sid, s) for sid, s in best.items() if s > 0), key=lambda x: -x[1])
    return ranked[:top_k]


def main() -> int:
    init_db()
    with SessionLocal() as db:
        chunks = [(c.scholarship_id, c.text) for c in db.query(ScholarshipChunk).all()]
    docs, idf, avgdl = build_index(chunks)
    rows = [{**q, "ranked": bm25_rank(q["query"], docs, idf, avgdl)} for q in load_queries()]
    result = score(rows, threshold=1e-9)
    OUT.write_text(json.dumps({
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "method": "BM25 keyword search over the same scheme passages (no AI model)",
        "passages": len(chunks),
        "result": result,
    }, ensure_ascii=False, indent=2), encoding="utf-8")
    o = result["overall"]
    print(f"Keyword BM25  Recall@5: {o['recall_at_5']}   MRR@10: {o['mrr_at_10']}   (n={o['queries_scored']})")
    for lang, v in result["by_language"].items():
        print(f"  {lang:10s} Recall@5={v['recall_at_5']}  MRR@10={v['mrr_at_10']}  n={v['n']}")
    print(f"Cross-language success: {result['cross_language_success_rate']}")
    print(f"No-result accuracy:     {result['no_result_accuracy']}")
    print(f"Saved: {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
