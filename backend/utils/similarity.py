"""Vector validation and cosine similarity (NumPy only — no model calls here)."""
from __future__ import annotations

from collections.abc import Sequence

import numpy as np


class VectorError(ValueError):
    """Raised when a vector is empty, non-numeric, non-finite, zero, or has the wrong dimensions."""


def validate_vector(vec: Sequence[float], expected_dim: int | None = None) -> np.ndarray:
    try:
        arr = np.asarray(vec, dtype=np.float32)
    except (TypeError, ValueError) as exc:
        raise VectorError(f"Vector is not numeric: {exc}") from exc
    if arr.ndim != 1 or arr.size == 0:
        raise VectorError(f"Vector must be a non-empty 1-D list, got shape {arr.shape}.")
    if expected_dim is not None and arr.size != expected_dim:
        raise VectorError(f"Vector has {arr.size} dimensions, expected {expected_dim}.")
    if not np.all(np.isfinite(arr)):
        raise VectorError("Vector contains NaN or infinite values.")
    if float(np.linalg.norm(arr)) == 0.0:
        raise VectorError("Vector is all zeros; cosine similarity is undefined.")
    return arr


def l2_normalize(matrix: np.ndarray) -> np.ndarray:
    """Row-wise L2 normalisation. Zero rows stay zero (they then score 0 against everything)."""
    matrix = np.asarray(matrix, dtype=np.float32)
    if matrix.ndim == 1:
        matrix = matrix[None, :]
    norms = np.linalg.norm(matrix, axis=1, keepdims=True)
    norms[norms == 0] = 1.0
    return matrix / norms


def cosine_similarity(a: Sequence[float], b: Sequence[float]) -> float:
    va, vb = validate_vector(a), validate_vector(b)
    if va.size != vb.size:
        raise VectorError(f"Dimension mismatch: {va.size} vs {vb.size}.")
    return float(np.dot(va, vb) / (np.linalg.norm(va) * np.linalg.norm(vb)))


def cosine_scores(query: np.ndarray, normalized_matrix: np.ndarray) -> np.ndarray:
    """Cosine similarity of one query against a matrix whose rows are already L2-normalised."""
    q = validate_vector(query, expected_dim=normalized_matrix.shape[1] if normalized_matrix.size else None)
    q = q / np.linalg.norm(q)
    if normalized_matrix.size == 0:
        return np.zeros(0, dtype=np.float32)
    return np.clip(normalized_matrix @ q, -1.0, 1.0)
