#!/usr/bin/env python3
"""Write normalized candidate records as a deterministic UTF-8 BibTeX file."""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any, Iterable

from candidate_identity import normalize_arxiv_id, normalize_doi, normalize_scopus_id


ENTRY_TYPE_BY_DOCUMENT = {
    "article": "article",
    "book": "book",
    "book chapter": "incollection",
    "conference paper": "inproceedings",
    "conference review": "proceedings",
    "review": "article",
}


def escape(value: Any) -> str:
    """Escape characters that have structural meaning in BibTeX values."""
    text = re.sub(r"\s+", " ", str(value)).strip()
    replacements = {
        "\\": r"\textbackslash{}",
        "{": r"\{",
        "}": r"\}",
        "&": r"\&",
        "%": r"\%",
        "$": r"\$",
        "#": r"\#",
        "_": r"\_",
        "~": r"\textasciitilde{}",
        "^": r"\textasciicircum{}",
    }
    return "".join(replacements.get(character, character) for character in text)


def citation_key(record: dict[str, Any], used: set[str]) -> str:
    """Build a stable, unique key from the record's strongest identifier."""
    arxiv_id = record.get("arxiv_id")
    scopus_id = record.get("scopus_id") or record.get("scopus_eid")
    doi = record.get("doi")
    record_id = record.get("record_id")

    if doi:
        base = "doi" + str(normalize_doi(doi))
    elif arxiv_id:
        base = "arxiv" + str(normalize_arxiv_id(arxiv_id))
    elif scopus_id:
        base = "scopus" + str(normalize_scopus_id(scopus_id))
    else:
        base = str(record_id or record.get("title") or "record")

    base = re.sub(r"[^A-Za-z0-9]+", "", base) or "record"
    key = base
    suffix = 2
    while key.casefold() in used:
        key = f"{base}{suffix}"
        suffix += 1
    used.add(key.casefold())
    return key


def entry_type(record: dict[str, Any]) -> str:
    document_type = str(record.get("document_type") or "").strip().lower()
    if document_type in ENTRY_TYPE_BY_DOCUMENT:
        return ENTRY_TYPE_BY_DOCUMENT[document_type]
    if record.get("arxiv_id") or record.get("venue_type") == "preprint":
        venue = str(record.get("venue") or "").strip().lower()
        return "article" if record.get("doi") or (venue and venue != "arxiv") else "misc"
    return "misc"


def fields(record: dict[str, Any], kind: str) -> list[tuple[str, Any]]:
    result: list[tuple[str, Any]] = []

    def add(name: str, value: Any) -> None:
        if value is not None and value != "" and value != []:
            result.append((name, value))

    add("title", record.get("title"))
    authors = record.get("authors") or []
    add("author", " and ".join(str(author) for author in authors))
    add("year", record.get("year"))

    venue = record.get("venue")
    if venue and venue != "arXiv":
        add("booktitle" if kind in {"incollection", "inproceedings", "proceedings"} else "journal", venue)

    add("doi", record.get("doi"))
    if record.get("arxiv_id"):
        arxiv_id = str(record["arxiv_id"])
        add("eprint", arxiv_id)
        add("archivePrefix", "arXiv")
        add("primaryClass", record.get("primary_category"))
    doi = normalize_doi(record.get("doi"))
    if doi:
        add("url", f"https://doi.org/{doi}")
    elif record.get("arxiv_id"):
        add("url", f"https://arxiv.org/abs/{record['arxiv_id']}")

    return result


def write_bibtex(records: Iterable[dict[str, Any]], path: Path) -> None:
    """Write one BibTeX entry per normalized record."""
    entries = []
    used: set[str] = set()
    for record in records:
        kind = entry_type(record)
        key = citation_key(record, used)
        values = fields(record, kind)
        lines = [f"@{kind}{{{key},"]
        for index, (name, value) in enumerate(values):
            comma = "," if index < len(values) - 1 else ""
            lines.append(f"  {name} = {{{escape(value)}}}{comma}")
        lines.append("}")
        entries.append("\n".join(lines))

    path.parent.mkdir(parents=True, exist_ok=True)
    content = "\n\n".join(entries)
    path.write_text(content + ("\n" if content else ""), encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True, type=Path)
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()

    with args.input.open(encoding="utf-8") as handle:
        records = [json.loads(line) for line in handle if line.strip()]
    write_bibtex(records, args.out)


if __name__ == "__main__":
    main()
