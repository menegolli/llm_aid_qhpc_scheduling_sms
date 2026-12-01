#!/usr/bin/env python3
"""Normalize Scopus Search API/export JSON into JSONL candidate records."""

from __future__ import annotations

import argparse
import csv
import json
import re
from pathlib import Path
from typing import Any, Iterable

from bibtex_export import write_bibtex
from candidate_identity import canonical_record_id, normalize_doi


CSV_FIELDS = (
    "record_id",
    "title",
    "authors",
    "year",
    "doi",
    "scopus_eid",
    "scopus_id",
    "cover_date",
    "venue",
    "venue_type",
    "document_type",
    "abstract",
    "keywords",
    "cited_by_count",
    "source_raw_files",
)


def clean(value: Any) -> str | None:
    if value is None:
        return None
    return re.sub(r"\s+", " ", str(value)).strip()


def year_from_date(value: Any) -> int | None:
    text = clean(value)
    if not text or len(text) < 4:
        return None
    try:
        return int(text[:4])
    except ValueError:
        return None


def iter_entries(payload: Any) -> Iterable[dict]:
    if isinstance(payload, list):
        for item in payload:
            if isinstance(item, dict):
                yield item
        return

    if not isinstance(payload, dict):
        return

    if isinstance(payload.get("search-results"), dict):
        entries = payload["search-results"].get("entry", [])
        if isinstance(entries, list):
            for entry in entries:
                if isinstance(entry, dict):
                    yield entry
        return

    entries = payload.get("entries") or payload.get("entry") or payload.get("results")
    if isinstance(entries, list):
        for entry in entries:
            if isinstance(entry, dict):
                yield entry


def author_names(entry: dict) -> list[str]:
    authors = entry.get("author")
    if isinstance(authors, list):
        names = [clean(author.get("authname")) for author in authors if isinstance(author, dict)]
        return [name for name in names if name]
    creator = clean(entry.get("dc:creator"))
    return [creator] if creator else []


def scopus_id(entry: dict) -> str | None:
    identifier = clean(entry.get("dc:identifier"))
    if identifier and identifier.upper().startswith("SCOPUS_ID:"):
        return identifier.split(":", 1)[1]
    return identifier


def normalize_entry(entry: dict, raw_file: Path) -> dict:
    eid = clean(entry.get("eid"))
    doi = normalize_doi(entry.get("prism:doi"))
    sid = scopus_id(entry)
    record = {
        "record_id": None,
        "title": clean(entry.get("dc:title")),
        "authors": author_names(entry),
        "year": year_from_date(entry.get("prism:coverDate")),
        "doi": doi,
        "arxiv_id": None,
        "scopus_eid": eid,
        "scopus_id": sid,
        "cover_date": clean(entry.get("prism:coverDate")),
        "venue": clean(entry.get("prism:publicationName")),
        "venue_type": clean(entry.get("prism:aggregationType")),
        "document_type": clean(entry.get("subtypeDescription") or entry.get("subtype")),
        "abstract": clean(entry.get("dc:description")),
        "keywords": clean(entry.get("authkeywords")),
        "cited_by_count": clean(entry.get("citedby-count")),
        "sources": ["scopus"],
        "source_records": [{"source": "scopus", "raw_file": str(raw_file)}],
    }
    record["record_id"] = canonical_record_id(record)
    return record


def write_csv(records: list[dict], path: Path) -> None:
    """Write screening-friendly CSV while keeping JSONL as the source of truth."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=CSV_FIELDS)
        writer.writeheader()
        for record in records:
            row = {field: record.get(field) for field in CSV_FIELDS}
            row["authors"] = "; ".join(record.get("authors") or [])
            row["source_raw_files"] = "; ".join(
                item.get("raw_file", "")
                for item in record.get("source_records") or []
                if isinstance(item, dict)
            )
            writer.writerow(row)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--raw-dir", required=True, type=Path)
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument(
        "--csv-out",
        type=Path,
        help="Optional normalized CSV output for Excel or screening tools.",
    )
    parser.add_argument(
        "--bib-out",
        type=Path,
        help="Optional UTF-8 BibTeX output containing one entry per candidate.",
    )
    args = parser.parse_args()

    records = []
    seen = set()
    for raw_file in sorted(args.raw_dir.glob("*.json")):
        payload = json.loads(raw_file.read_text(encoding="utf-8"))
        for entry in iter_entries(payload):
            record = normalize_entry(entry, raw_file)
            key = record["record_id"]
            if key in seen:
                continue
            seen.add(key)
            records.append(record)

    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open("w", encoding="utf-8") as handle:
        for record in records:
            handle.write(json.dumps(record, sort_keys=True) + "\n")

    if args.csv_out:
        write_csv(records, args.csv_out)
    if args.bib_out:
        write_bibtex(records, args.bib_out)


if __name__ == "__main__":
    main()
