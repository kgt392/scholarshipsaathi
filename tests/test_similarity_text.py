"""Cosine similarity, vector validation and text processing."""
import math

import numpy as np
import pytest

from backend.utils.similarity import VectorError, cosine_scores, cosine_similarity, l2_normalize, validate_vector
from backend.utils.text_processing import build_chunks, normalize_text, split_long_text, text_hash


def test_cosine_basic():
    assert cosine_similarity([1, 0], [1, 0]) == pytest.approx(1.0)
    assert cosine_similarity([1, 0], [0, 1]) == pytest.approx(0.0)
    assert cosine_similarity([1, 0], [-1, 0]) == pytest.approx(-1.0)
    assert cosine_similarity([1, 1], [1, 0]) == pytest.approx(1 / math.sqrt(2))
    assert cosine_similarity([3, 4], [6, 8]) == pytest.approx(1.0)  # scale invariant


@pytest.mark.parametrize("bad", [[0, 0, 0], [], [float("nan"), 1], [float("inf"), 1], ["a", "b"], [[1, 2], [3, 4]]])
def test_invalid_vectors(bad):
    with pytest.raises(VectorError):
        validate_vector(bad)


def test_dimension_mismatch():
    with pytest.raises(VectorError):
        cosine_similarity([1, 2, 3], [1, 2])
    with pytest.raises(VectorError):
        validate_vector([1, 2, 3], expected_dim=4)


def test_cosine_scores_matrix():
    m = l2_normalize(np.array([[1, 0], [0, 2], [1, 1]], dtype=np.float32))
    s = cosine_scores(np.array([2, 0]), m)
    assert s.tolist() == pytest.approx([1.0, 0.0, 1 / math.sqrt(2)], rel=1e-5)
    with pytest.raises(VectorError):
        cosine_scores(np.array([1, 0, 0]), m)


def test_l2_normalize_keeps_zero_rows():
    m = l2_normalize(np.array([[0, 0], [3, 4]]))
    assert m[0].tolist() == [0, 0]
    assert np.linalg.norm(m[1]) == pytest.approx(1.0)


def test_normalize_keeps_indic_text():
    hi = "  मुझे   उच्च शिक्षा के लिए आर्थिक सहायता चाहिए।  "
    out = normalize_text(hi)
    assert out == "मुझे उच्च शिक्षा के लिए आर्थिक सहायता चाहिए।"
    mr = "उच्च शिक्षणासाठी\r\n\r\n\r\n\r\nशिष्यवृत्ती"
    assert normalize_text(mr) == "उच्च शिक्षणासाठी\n\nशिष्यवृत्ती"
    assert normalize_text(None) == ""


def test_text_hash_stable():
    assert text_hash("abc") == text_hash("abc") != text_hash("abd")


def test_split_long_text_respects_limit():
    text = " ".join(f"Sentence number {i} about scholarships for students." for i in range(60))
    pieces = split_long_text(text, 200)
    assert len(pieces) > 1
    assert all(len(p) <= 200 for p in pieces)
    hindi = " ".join(["यह छात्रवृत्ति योजना है।"] * 50)
    assert all(len(p) <= 120 for p in split_long_text(hindi, 120))
    long_word_run = "x" * 1000
    assert all(len(p) <= 300 for p in split_long_text(long_word_run, 300))


def test_build_chunks_sections_and_prefix(sample_records):
    chunks = build_chunks(sample_records[0], max_chars=900)
    sections = [c.section for c in chunks]
    assert sections[0] == "overview"
    assert "eligibility" in sections and "benefits" in sections
    for c in chunks:
        assert c.text.startswith("Test Postgraduate Merit Scholarship (Test Department of Higher Education). ")
    overview = chunks[0].text
    assert "Education level: Postgraduate" in overview and "All India" in overview


def test_build_chunks_long_record_limits():
    rec = {"name": "N", "description": " ".join(["Long description sentence here."] * 200)}
    chunks = build_chunks(rec, max_chars=400)
    assert len(chunks) > 3
    assert all(len(c.text) <= 400 + 10 for c in chunks)
