"""Unit tests for evaluation metric maths (no model involved)."""
import json

import pytest

from evaluation.run_evaluation import QUERIES_PATH, recall_at_k, reciprocal_rank, score


def test_recall_and_rr():
    assert recall_at_k(["a", "b", "c"], ["b", "z"], k=5) == 0.5
    assert recall_at_k(["a"], [], k=5) == 0.0
    assert reciprocal_rank(["a", "b", "c"], ["c"]) == pytest.approx(1 / 3)
    assert reciprocal_rank(["a"], ["z"]) == 0.0


def test_score_applies_threshold_and_types():
    rows = [
        {"id": "q1", "query": "x", "language": "english", "type": "monolingual", "expected_ids": ["a"],
         "ranked": [("a", 0.8), ("b", 0.5)]},
        {"id": "q2", "query": "y", "language": "hindi", "type": "cross_language", "expected_ids": ["b"],
         "ranked": [("a", 0.6), ("b", 0.2)]},
        {"id": "q3", "query": "z", "language": "english", "type": "no_result", "expected_ids": [],
         "ranked": [("a", 0.25)]},
    ]
    low = score(rows, 0.1)
    assert low["overall"]["recall_at_5"] == 1.0
    assert low["cross_language_success_rate"] == 1.0
    assert low["no_result_accuracy"] == 0.0
    high = score(rows, 0.3)
    assert high["by_type"]["cross_language"]["recall_at_5"] == 0.0
    assert high["no_result_accuracy"] == 1.0


def test_eval_queries_file_well_formed():
    data = json.loads(QUERIES_PATH.read_text(encoding="utf-8"))
    qs = data["queries"]
    assert len({q["id"] for q in qs}) == len(qs)
    for q in qs:
        assert q["type"] in {"monolingual", "cross_language", "no_result"}
        assert q["language"] in {"english", "hindi", "marathi"}
        if q["type"] == "no_result":
            assert q["expected_ids"] == []
