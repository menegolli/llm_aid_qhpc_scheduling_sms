#!/usr/bin/env python3
"""Normalize raw arXiv Atom XML pages into JSONL candidate records."""

from __future__ import annotations

import argparse
import json
import re
import xml.etree.ElementTree as ET
from pathlib import Path

from bibtex_export import write_bibtex
from candidate_identity import canonical_record_id, normalize_doi


ATOM_NS = "http://www.w3.org/2005/Atom"
ARXIV_NS = "http://arxiv.org/schemas/atom"
NS = {"atom": ATOM_NS, "arxiv": ARXIV_NS}


def clean(value: str | None) -> str | None:
    if value is None:
        return None
    return re.sub(r"\s+", " ", value).strip()


def arxiv_id(abs_url: str | None) -> str | None:
    if not abs_url:
        return None
    identifier = abs_url.strip().rstrip("/")
    for marker in ("/abs/", "/pdf/"):
        if marker in identifier:
            identifier = identifier.split(marker, 1)[1]
            break
    return re.sub(r"\.pdf$", "", identifier, flags=re.IGNORECASE) or None


def year_from_date(value: str | None) -> int | None:
    if not value or len(value) < 4:
        return None
    try:
        return int(value[:4])
    except ValueError:
        return None


def normalize_entry(entry: ET.Element, raw_file: Path) -> dict | None:
    title = clean(entry.findtext("atom:title", namespaces=NS))
    if title and title.lower() == "error":
        return None

    entry_id = clean(entry.findtext("atom:id", namespaces=NS))
    aid = arxiv_id(entry_id)
    if aid is None:
        return None

    authors = [
        clean(author.findtext("atom:name", namespaces=NS))
        for author in entry.findall("atom:author", NS)
    ]
    authors = [author for author in authors if author]

    links = []
    for link in entry.findall("atom:link", NS):
        links.append(
            {
                "href": link.attrib.get("href"),
                "rel": link.attrib.get("rel"),
                "type": link.attrib.get("type"),
                "title": link.attrib.get("title"),
            }
        )

    categories = [
        category.attrib["term"]
        for category in entry.findall("atom:category", NS)
        if "term" in category.attrib
    ]
    primary = entry.find("arxiv:primary_category", NS)
    primary_category = primary.attrib.get("term") if primary is not None else None

    published = clean(entry.findtext("atom:published", namespaces=NS))
    updated = clean(entry.findtext("atom:updated", namespaces=NS))

    record = {
        "record_id": None,
        "title": title,
        "authors": authors,
        "year": year_from_date(published),
        "doi": normalize_doi(entry.findtext("arxiv:doi", namespaces=NS)),
        "arxiv_id": aid,
        "scopus_eid": None,
        "published": published,
        "updated": updated,
        "venue": clean(entry.findtext("arxiv:journal_ref", namespaces=NS)) or "arXiv",
        "venue_type": "preprint",
        "abstract": clean(entry.findtext("atom:summary", namespaces=NS)),
        "categories": categories,
        "primary_category": primary_category,
        "links": links,
        "sources": ["arxiv"],
        "source_records": [{"source": "arxiv", "raw_file": str(raw_file)}],
    }
    record["record_id"] = canonical_record_id(record)
    return record


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--raw-dir", required=True, type=Path)
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument(
        "--bib-out",
        type=Path,
        help="Optional UTF-8 BibTeX output containing one entry per candidate.",
    )
    args = parser.parse_args()

    records = []
    seen = set()
    for raw_file in sorted(args.raw_dir.glob("*.xml")):
        root = ET.parse(raw_file).getroot()
        for entry in root.findall("atom:entry", NS):
            record = normalize_entry(entry, raw_file)
            if record is None:
                continue
            key = record["record_id"]
            if key in seen:
                continue
            seen.add(key)
            records.append(record)

    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open("w", encoding="utf-8") as handle:
        for record in records:
            handle.write(json.dumps(record, sort_keys=True) + "\n")

    if args.bib_out:
        write_bibtex(records, args.bib_out)


if __name__ == "__main__":
    main()
