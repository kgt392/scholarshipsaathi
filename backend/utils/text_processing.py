"""Text normalisation and chunking.

Normalisation only tidies whitespace and Unicode form (NFC) — it never changes wording,
so the official meaning of the source text is preserved.
"""
from __future__ import annotations

import hashlib
import re
import unicodedata
from dataclasses import dataclass

from backend.utils.language import split_description, split_name

_WS = re.compile(r"[ \t ]+")
_MULTI_NL = re.compile(r"\n{3,}")
# Sentence ends for English and Indic scripts (Devanagari danda "।" and double danda "॥").
_SENTENCE_SPLIT = re.compile(r"(?<=[.!?।॥])\s+")


def normalize_text(text: str | None) -> str:
    if not text:
        return ""
    text = unicodedata.normalize("NFC", str(text))
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    lines = [_WS.sub(" ", line).strip() for line in text.split("\n")]
    text = "\n".join(lines)
    return _MULTI_NL.sub("\n\n", text).strip()


def text_hash(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


@dataclass(frozen=True)
class Chunk:
    section: str
    text: str


def split_long_text(text: str, max_chars: int, overlap_sentences: int = 1) -> list[str]:
    """Split on sentence boundaries into pieces of at most ~max_chars, overlapping by one sentence."""
    text = normalize_text(text)
    if len(text) <= max_chars:
        return [text] if text else []
    sentences = [s for s in _SENTENCE_SPLIT.split(text.replace("\n", " ")) if s.strip()]
    pieces: list[str] = []
    current: list[str] = []
    for sentence in sentences:
        # A single sentence longer than max_chars is hard-wrapped on word boundaries.
        while len(sentence) > max_chars:
            cut = sentence.rfind(" ", 0, max_chars)
            cut = cut if cut > 0 else max_chars
            if current:
                pieces.append(" ".join(current))
                current = []
            pieces.append(sentence[:cut].strip())
            sentence = sentence[cut:].strip()
        candidate = " ".join(current + [sentence])
        if current and len(candidate) > max_chars:
            pieces.append(" ".join(current))
            current = current[-overlap_sentences:] if overlap_sentences else []
        current.append(sentence)
    if current:
        pieces.append(" ".join(current))
    return [p for p in pieces if p]


def build_chunks(record: dict, max_chars: int = 900) -> list[Chunk]:
    """Build section-aware chunks. Each chunk is prefixed with the scheme name for context,
    so a passage about eligibility still "knows" which scholarship it belongs to."""
    name = normalize_text(record.get("name"))
    authority = normalize_text(record.get("sponsoring_authority"))
    levels = ", ".join(record.get("education_levels") or [])
    states = ", ".join(record.get("states") or [])
    header = name
    if authority:
        header += f" ({authority})"

    # Official English text and any official Hindi / Marathi summary become separate passages,
    # so a match can point to the passage written in the user's own language.
    desc_parts = split_description(normalize_text(record.get("description")))
    english_desc = desc_parts.pop("english", "")
    _en_name, local_name = split_name(name)

    sections: list[tuple[str, str]] = []
    overview_parts = [english_desc]
    meta = []
    if levels:
        meta.append(f"Education level: {levels}.")
    if states:
        meta.append(f"Applicable in: {states}.")
    if record.get("category"):
        meta.append(f"Category: {record['category']}.")
    overview_parts.append(" ".join(meta))
    sections.append(("overview", " ".join(p for p in overview_parts if p)))
    sections.append(("eligibility", " ".join(
        p for p in (normalize_text(record.get("eligibility")), normalize_text(record.get("income_criteria"))) if p
    )))
    sections.append(("benefits", normalize_text(record.get("benefits"))))
    sections.append(("process", " ".join(
        p for p in (normalize_text(record.get("application_process")), normalize_text(record.get("required_documents"))) if p
    )))

    chunks: list[Chunk] = []
    budget = max(200, max_chars - len(header) - 4)
    for section, body in sections:
        if not body or body.lower() in {"not stated", "n/a"}:
            continue
        for piece in split_long_text(body, budget):
            chunks.append(Chunk(section=section, text=f"{header}. {piece}"))
    for lang, body in desc_parts.items():  # e.g. summary_hindi, summary_marathi
        local_header = local_name or header
        for piece in split_long_text(body, max(200, max_chars - len(local_header) - 4)):
            chunks.append(Chunk(section=f"summary_{lang}", text=f"{local_header}. {piece}"))
    return chunks
