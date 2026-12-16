"""Import (or update) scholarship records into SQLite and build their search passages.

Usage:
    python -m scripts.import_scholarships                       # data/scholarships_official.json
    python -m scripts.import_scholarships --file other.json
    python -m scripts.import_scholarships --file data/scholarships_mock.json --mock   # dev-only records

Records are validated first; any validation error aborts the import.
Embeddings are NOT created here — run `python -m scripts.generate_embeddings` once Param 2 is configured.
Re-running is safe: unchanged records are skipped, changed text marks old embeddings as stale.
"""
from __future__ import annotations

import argparse
import sys

from sqlalchemy.orm import Session

from backend.database import SessionLocal, init_db
from backend.services.scholarship_service import upsert_scholarship
from backend.services.search_service import clear_index_cache
from scripts.validate_dataset import DEFAULT_PATH, load_dataset, validate_records


def import_records(db: Session, records: list[dict], is_mock: bool = False) -> dict:
    errors = [i for i in validate_records(records) if i.severity == "error"]
    if errors:
        details = "; ".join(f"{e.record_id}: {e.message}" for e in errors[:10])
        raise ValueError(f"Dataset has {len(errors)} validation error(s): {details}")
    counts = {"created": 0, "updated": 0, "unchanged": 0}
    for rec in records:
        _, action = upsert_scholarship(db, rec, is_mock=is_mock)
        counts[action] += 1
    clear_index_cache()
    return counts


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--file", default=str(DEFAULT_PATH))
    ap.add_argument("--mock", action="store_true", help="Mark records as development mock data.")
    args = ap.parse_args()

    init_db()
    records = load_dataset(args.file)
    with SessionLocal() as db:
        try:
            counts = import_records(db, records, is_mock=args.mock)
        except ValueError as exc:
            print(f"Import aborted: {exc}\nRun: python -m scripts.validate_dataset {args.file}")
            return 1
    print(f"Imported {len(records)} records from {args.file}: {counts}")
    print("Embeddings pending. Once Param 2 is configured run: python -m scripts.generate_embeddings")
    return 0


if __name__ == "__main__":
    sys.exit(main())
