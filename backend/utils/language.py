"""Rule-based language helpers. NO AI model is used here.

* ``detect_language`` looks at which Unicode script the characters belong to (Devanagari,
  Tamil, Bengali, ...). For Devanagari it tells Hindi from Marathi with a short list of
  common function words. It is a best-effort guess; the user can always pick the language.
* ``split_name`` / ``split_description`` separate the English text and the official
  Hindi / Marathi summaries that are already stored in the dataset. Nothing is translated:
  if a summary in a language does not exist, the app says so and shows English.
"""
from __future__ import annotations

import re

# (language, list of (start, end) code-point ranges)
_SCRIPTS: list[tuple[str, list[tuple[int, int]]]] = [
    ("devanagari", [(0x0900, 0x097F), (0xA8E0, 0xA8FF)]),
    ("bengali_script", [(0x0980, 0x09FF)]),
    ("punjabi", [(0x0A00, 0x0A7F)]),
    ("gujarati", [(0x0A80, 0x0AFF)]),
    ("odia", [(0x0B00, 0x0B7F)]),
    ("tamil", [(0x0B80, 0x0BFF)]),
    ("telugu", [(0x0C00, 0x0C7F)]),
    ("kannada", [(0x0C80, 0x0CFF)]),
    ("malayalam", [(0x0D00, 0x0D7F)]),
    ("arabic_script", [(0x0600, 0x06FF), (0x0750, 0x077F), (0xFB50, 0xFDFF), (0xFE70, 0xFEFF)]),
    ("santali", [(0x1C50, 0x1C7F)]),
    ("manipuri", [(0xABC0, 0xABFF), (0xAAE0, 0xAAFF)]),
    ("latin", [(0x0041, 0x005A), (0x0061, 0x007A)]),
]

_MARATHI_WORDS = {
    "आहे", "आहेत", "मला", "मी", "माझ्या", "माझा", "माझी", "आणि", "नाही", "मध्ये", "पाहिजे", "हवी", "हवे", "हवा",
    "कसे", "कशी", "करा", "साठी", "शिष्यवृत्ती", "विद्यार्थ्यांसाठी", "शिक्षणासाठी", "कोणती", "काय", "आम्ही", "तुम्ही",
    "इयत्ता", "मुलींसाठी", "योजना", "व", "शासन",
}
_HINDI_WORDS = {
    "है", "हैं", "के", "की", "का", "लिए", "मुझे", "चाहिए", "और", "नहीं", "में", "कैसे", "मेरे", "मेरी", "मैं",
    "करें", "छात्रवृत्ति", "शिष्यवृत्ति", "कौन", "क्या", "हम", "आप", "कक्षा", "से", "को", "पर", "वाले", "रुपये",
}
_MARATHI_SUFFIXES = ("साठी", "च्या", "च्या", "मधील", "ांना", "ाची", "ाचे", "ाचा")

_WORD = re.compile(r"[ऀ-ॿ]+")


def _script_counts(text: str) -> dict[str, int]:
    counts: dict[str, int] = {}
    for ch in text:
        cp = ord(ch)
        for name, ranges in _SCRIPTS:
            if any(a <= cp <= b for a, b in ranges):
                counts[name] = counts.get(name, 0) + 1
                break
    return counts


def _hindi_or_marathi(text: str) -> str:
    words = _WORD.findall(text)
    mr = sum(1 for w in words if w in _MARATHI_WORDS or w.endswith(_MARATHI_SUFFIXES)) + text.count("ळ")
    hi = sum(1 for w in words if w in _HINDI_WORDS)
    return "marathi" if mr > hi else "hindi"


def detect_language(text: str | None) -> str:
    """Best-effort, rule-based guess of the language of ``text``. Returns a value of
    ``backend.schemas.LANGUAGES`` (never "auto"). Defaults to "english"."""
    if not text:
        return "english"
    counts = _script_counts(text)
    if not counts:
        return "english"
    script = max(counts, key=counts.get)
    if script == "latin":
        return "english"
    if script == "devanagari":
        return _hindi_or_marathi(text)
    if script == "bengali_script":
        return "assamese" if ("ৰ" in text or "ৱ" in text) else "bengali"
    if script == "arabic_script":
        if any(c in text for c in "ڄٻڀڃڇڙڪڳڱ"):
            return "sindhi"
        if any(c in text for c in "ٲٳۄێ"):
            return "kashmiri"
        return "urdu"
    return script


def has_indic(text: str | None) -> bool:
    return bool(text) and any(name not in ("latin",) for name in _script_counts(text))


# ------------------------------------------------------------------ dataset text splitting
_NAME_SEP = " — "
_MARKERS = re.compile(r"(हिंदी|हिन्दी|मराठी)\s*:\s*")
_MARKER_LANG = {"हिंदी": "hindi", "हिन्दी": "hindi", "मराठी": "marathi"}


def split_name(name: str | None) -> tuple[str, str | None]:
    """"English name — स्थानिक नाव" -> ("English name", "स्थानिक नाव")."""
    name = (name or "").strip()
    if _NAME_SEP in name:
        left, right = name.rsplit(_NAME_SEP, 1)
        if has_indic(right) and not has_indic(left):
            return left.strip(), right.strip()
    return name, None


def split_description(description: str | None) -> dict[str, str]:
    """Split a description into {"english": ..., "hindi": ..., "marathi": ...} using the
    explicit "हिंदी:" / "मराठी:" markers stored in the dataset. Only text that exists is returned."""
    text = " ".join((description or "").split())
    if not text:
        return {}
    out: dict[str, str] = {}
    parts = _MARKERS.split(text)
    head = parts[0].strip()
    if head:
        lang = "english" if not has_indic(head) else detect_language(head)
        out[lang] = head
    for i in range(1, len(parts) - 1, 2):
        body = parts[i + 1].strip()
        if body:
            out[_MARKER_LANG[parts[i]]] = body
    return out
