#!/usr/bin/env python3
"""Canonical identifiers shared by candidate normalizers and deduplication."""

from __future__ import annotations

import re
from typing import Any


DOI_PREFIX = re.compile(r"^(?:https?://(?:dx\.)?doi\.org/|doi:\s*)", re.IGNORECASE)
ARXIV_VERSION = re.compile(r"v\d+$", re.IGNORECASE)


def normalize_doi(value: Any) -> str | None:
    if value is None:
        return None
    doi = re.sub(r"\s+", "", str(value)).strip()
    doi = DOI_PREFIX.sub("", doi).lower()
    return doi or None


def normalize_arxiv_id(value: Any) -> str | None:
    """Return an arXiv identifier without URL prefix or version suffix."""
    if value is None:
        return None
    identifier = str(value).strip().rstrip("/")
    identifier = re.sub(
        r"^https?://(?:export\.)?arxiv\.org/(?:abs|pdf)/",
        "",
        identifier,
        flags=re.IGNORECASE,
    )
    identifier = re.sub(r"\.pdf$", "", identifier, flags=re.IGNORECASE)
    identifier = ARXIV_VERSION.sub("", identifier)
    return identifier or None


def normalize_title(value: Any) -> str | None:
    if value is None:
        return None
    title = re.sub(r"[^a-z0-9]+", " ", str(value).casefold()).strip()
    return title or None


def normalize_scopus_id(value: Any) -> str | None:
    if value is None:
        return None
    identifier = str(value).strip()
    identifier = re.sub(r"^SCOPUS_ID:", "", identifier, flags=re.IGNORECASE)
    identifier = re.sub(r"^2-s2\.0-", "", identifier, flags=re.IGNORECASE)
    return identifier or None


def canonical_record_id(record: dict[str, Any]) -> str:
    """Choose the strongest stable identifier for a normalized record."""
    doi = normalize_doi(record.get("doi"))
    if doi:
        return f"doi:{doi}"

    arxiv_id = normalize_arxiv_id(record.get("arxiv_id"))
    if arxiv_id:
        return f"arxiv:{arxiv_id}"

    scopus_identifier = normalize_scopus_id(
        record.get("scopus_id") or record.get("scopus_eid")
    )
    if scopus_identifier:
        return f"scopus:{scopus_identifier}"

    title = normalize_title(record.get("title"))
    if title:
        return f"title:{title}"
    raise ValueError("Candidate record has no DOI, arXiv ID, Scopus ID, or title")


def identity_tokens(record: dict[str, Any]) -> set[str]:
    """Return strong identifiers suitable for exact deduplication."""
    tokens = set()
    doi = normalize_doi(record.get("doi"))
    arxiv_id = normalize_arxiv_id(record.get("arxiv_id"))
    if doi:
        tokens.add(f"doi:{doi}")
    if arxiv_id:
        tokens.add(f"arxiv:{arxiv_id}")
    for field in ("scopus_eid", "scopus_id"):
        value = normalize_scopus_id(record.get(field))
        if value:
            tokens.add(f"scopus:{value}")
    return tokens
