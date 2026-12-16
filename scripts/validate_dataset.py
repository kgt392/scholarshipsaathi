"""Validate a scholarship dataset file before import.

Usage:  python -m scripts.validate_dataset [path]   (default: data/scholarships_official.json)
Exit code 1 if any error is found.
"""
from __future__ import annotations

import json
import sys
from dataclasses import dataclass
from datetime import date
from pathlib import Path
from urllib.parse import urlparse

from backend.config import PROJECT_ROOT
from backend.schemas import EDUCATION_LEVELS

DEFAULT_PATH = PROJECT_ROOT / "data" / "scholarships_official.json"

REQUIRED_KEYS = ("id", "name", "source_url", "verification_status", "application_status")
IMPORTANT_KEYS = ("sponsoring_authority", "description", "eligibility", "benefits", "education_levels", "states")
VERIFICATION_VALUES = {"verified", "partially_verified", "unverified"}
STATUS_VALUES = {"open", "closed", "unknown"}
OFFICIAL_SUFFIXES = (".gov.in", ".nic.in", ".ac.in", ".edu.in", ".res.in", ".gov", ".org.in", ".aicte-india.org")
OFFICIAL_HOSTS = {"www.aicte-india.org", "aicte-india.org", "www.ugc.gov.in", "pmrf.in", "www.pmrf.in",
                  "www.pmvidyalaxmi.co.in", "pmvidyalaxmi.co.in", "prematric.mahait.org"}


@dataclass(frozen=True)
class Issue:
    record_id: str | None
    severity: str  # "error" | "warning"
    message: str


def load_dataset(path: str | Path = DEFAULT_PATH) -> list[dict]:
    with open(path, encoding="utf-8") as fh:
        data = json.load(fh)
    records = data["records"] if isinstance(data, dict) else data
    if not isinstance(records, list):
        raise ValueError("Dataset must be a list or an object with a 'records' list.")
    return records


def _valid_url(url) -> bool:
    if not isinstance(url, str):
        return False
    p = urlparse(url.strip())
    return p.scheme in ("http", "https") and bool(p.netloc) and " " not in url.strip()


def _is_official(url: str) -> bool:
    host = (urlparse(url).hostname or "").lower()
    return host in OFFICIAL_HOSTS or any(host.endswith(sfx) for sfx in OFFICIAL_SUFFIXES)


def _check_date(rid, rec, key, issues):
    val = rec.get(key)
    if val in (None, ""):
        return
    try:
        date.fromisoformat(str(val))
    except ValueError:
        issues.append(Issue(rid, "error", f"'{key}' is not an ISO date (YYYY-MM-DD): {val!r}"))


def validate_records(records: list[dict]) -> list[Issue]:
    issues: list[Issue] = []
    seen_ids: set[str] = set()
    seen_names: set[str] = set()

    for pos, rec in enumerate(records):
        if not isinstance(rec, dict):
            issues.append(Issue(None, "error", f"Record #{pos} is not an object."))
            continue
        rid = rec.get("id")

        for key in REQUIRED_KEYS:
            if rec.get(key) in (None, "", []):
                issues.append(Issue(rid, "error", f"Missing required field '{key}'."))
        for key in IMPORTANT_KEYS:
            if rec.get(key) in (None, "", []):
                issues.append(Issue(rid, "warning", f"Important field '{key}' is empty."))

        if rid:
            if not isinstance(rid, str) or not rid.replace("-", "").replace("_", "").isalnum() or len(rid) > 80:
                issues.append(Issue(rid, "error", "id must be a slug of letters, digits, '-' or '_' (max 80 chars)."))
            if rid in seen_ids:
                issues.append(Issue(rid, "error", "Duplicate id."))
            seen_ids.add(rid)
        name = (rec.get("name") or "").strip().lower()
        if name:
            if name in seen_names:
                issues.append(Issue(rid, "error", f"Duplicate scheme name: {rec.get('name')!r}"))
            seen_names.add(name)

        for key in ("source_url", "application_url"):
            url = rec.get(key)
            if url in (None, ""):
                continue
            if not _valid_url(url):
                issues.append(Issue(rid, "error", f"'{key}' is not a valid http(s) URL: {url!r}"))
            elif not _is_official(url):
                issues.append(Issue(rid, "warning", f"'{key}' is not on a recognised official domain: {url}"))

        if rec.get("verification_status") and rec["verification_status"] not in VERIFICATION_VALUES:
            issues.append(Issue(rid, "error", f"verification_status must be one of {sorted(VERIFICATION_VALUES)}."))
        if rec.get("application_status") and rec["application_status"] not in STATUS_VALUES:
            issues.append(Issue(rid, "error", f"application_status must be one of {sorted(STATUS_VALUES)}."))
        if rec.get("verification_status") in ("verified", "partially_verified") and not rec.get("verified_on"):
            issues.append(Issue(rid, "error", "Verified records must have a 'verified_on' date."))
        if rec.get("application_status") == "open" and rec.get("verification_status") == "unverified":
            issues.append(Issue(rid, "warning", "Status 'open' on an unverified record — confirm on the official site."))

        levels = rec.get("education_levels") or []
        if not isinstance(levels, list):
            issues.append(Issue(rid, "error", "education_levels must be a list."))
        else:
            bad = [lv for lv in levels if lv not in EDUCATION_LEVELS]
            if bad:
                issues.append(Issue(rid, "error", f"Unknown education levels {bad}; allowed: {list(EDUCATION_LEVELS)}"))
        if not isinstance(rec.get("states", []), list):
            issues.append(Issue(rid, "error", "states must be a list."))

        lim = rec.get("income_limit_inr")
        if lim is not None and (not isinstance(lim, int) or isinstance(lim, bool) or lim <= 0):
            issues.append(Issue(rid, "error", "income_limit_inr must be a positive integer or null."))

        for key in ("application_deadline", "verified_on"):
            _check_date(rid, rec, key, issues)

    return issues


def main(argv: list[str]) -> int:
    path = Path(argv[1]) if len(argv) > 1 else DEFAULT_PATH
    records = load_dataset(path)
    issues = validate_records(records)
    errors = [i for i in issues if i.severity == "error"]
    warnings = [i for i in issues if i.severity == "warning"]
    for i in issues:
        print(f"[{i.severity.upper():7}] {i.record_id or '-':40} {i.message}")
    by_status: dict[str, int] = {}
    for r in records:
        by_status[r.get("verification_status", "?")] = by_status.get(r.get("verification_status", "?"), 0) + 1
    print(f"\n{len(records)} records | {len(errors)} errors | {len(warnings)} warnings | by verification: {by_status}")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
