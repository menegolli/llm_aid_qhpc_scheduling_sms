#!/usr/bin/env python3
"""Merge and deduplicate normalized candidate JSONL datasets."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import unicodedata
from collections import Counter
from difflib import SequenceMatcher
from pathlib import Path
from typing import Any, Iterable

from bibtex_export import write_bibtex
from candidate_identity import (
    canonical_record_id,
    identity_tokens,
    normalize_arxiv_id,
    normalize_doi,
    normalize_scopus_id,
    normalize_title,
)


CANONICAL_FIELDS = (
    "record_id",
    "primary_source",
    "primary_source_record_id",
    "title",
    "authors",
    "year",
    "doi",
    "arxiv_id",
    "scopus_eid",
    "scopus_id",
    "cover_date",
    "published",
    "updated",
    "venue",
    "venue_type",
    "document_type",
    "abstract",
    "keywords",
    "cited_by_count",
    "categories",
    "primary_category",
    "links",
    "sources",
    "source_records",
)

LIST_FIELDS = {"authors", "categories", "links", "sources", "source_records"}
LONG_TEXT_FIELDS = {"abstract", "keywords"}
DECISIONS = {"merge", "separate"}
TITLE_STOPWORDS = {
    "a",
    "an",
    "and",
    "based",
    "classical",
    "computing",
    "for",
    "hybrid",
    "in",
    "of",
    "on",
    "quantum",
    "the",
    "to",
    "using",
    "with",
}


def read_jsonl(paths: Iterable[Path]) -> list[dict[str, Any]]:
    records = []
    for path in paths:
        with path.open(encoding="utf-8") as handle:
            for line_number, line in enumerate(handle, 1):
                if not line.strip():
                    continue
                value = json.loads(line)
                if not isinstance(value, dict):
                    raise ValueError(f"{path}:{line_number}: expected a JSON object")
                records.append(value)
    return records


def unique_items(values: Iterable[Any]) -> list[Any]:
    result = []
    seen = set()
    for value in values:
        marker = json.dumps(value, sort_keys=True, ensure_ascii=False)
        if marker not in seen:
            seen.add(marker)
            result.append(value)
    return result


def source_reference(record: dict[str, Any]) -> str:
    """Return a stable source-native reference for review decisions."""
    sources = set(record.get("sources") or [])
    if "arxiv" in sources:
        arxiv_id = normalize_arxiv_id(record.get("arxiv_id"))
        if arxiv_id:
            return f"arxiv:{arxiv_id}"
    if "scopus" in sources:
        scopus_id = normalize_scopus_id(
            record.get("scopus_id") or record.get("scopus_eid")
        )
        if scopus_id:
            return f"scopus:{scopus_id}"
    return canonical_record_id(record)


def review_pair_id(left: dict[str, Any], right: dict[str, Any]) -> str:
    references = sorted((source_reference(left), source_reference(right)))
    digest = hashlib.sha256("\0".join(references).encode("utf-8")).hexdigest()
    return f"pair:{digest[:20]}"


def cross_source_pairs(records: list[dict[str, Any]]):
    source_cache = [frozenset(record.get("sources") or []) for record in records]
    for left_index, left in enumerate(records):
        left_sources = source_cache[left_index]
        if not left_sources:
            continue
        for right_index in range(left_index + 1, len(records)):
            right_sources = source_cache[right_index]
            if right_sources and not left_sources & right_sources:
                yield left_index, right_index


def find_groups(
    records: list[dict[str, Any]],
    merge_pair_ids: set[str] | None = None,
) -> list[list[dict[str, Any]]]:
    """Group records by strong identifiers and explicit reviewer decisions."""
    parents = list(range(len(records)))

    def find(index: int) -> int:
        while parents[index] != index:
            parents[index] = parents[parents[index]]
            index = parents[index]
        return index

    def union(left: int, right: int) -> None:
        left_root = find(left)
        right_root = find(right)
        if left_root != right_root:
            parents[right_root] = left_root

    token_owner: dict[str, int] = {}
    for index, record in enumerate(records):
        for token in identity_tokens(record):
            if token in token_owner:
                union(index, token_owner[token])
            else:
                token_owner[token] = index

    requested_merges = merge_pair_ids or set()
    matched_merges = set()
    if requested_merges:
        for left, right in cross_source_pairs(records):
            pair_id = review_pair_id(records[left], records[right])
            if pair_id in requested_merges:
                union(left, right)
                matched_merges.add(pair_id)
    unknown_merges = requested_merges - matched_merges
    if unknown_merges:
        raise ValueError(
            "Merge decisions do not match current cross-source records: "
            + ", ".join(sorted(unknown_merges))
        )

    grouped: dict[int, list[dict[str, Any]]] = {}
    for index, record in enumerate(records):
        grouped.setdefault(find(index), []).append(record)
    return list(grouped.values())


def preferred_scalar(field: str, records: list[dict[str, Any]]) -> Any:
    values = [record.get(field) for record in records if record.get(field) not in (None, "", [])]
    if not values:
        return None
    if field in LONG_TEXT_FIELDS:
        publication_values = [
            record[field] for record in records
            if is_publication(record) and record.get(field) not in (None, "", [])
        ]
        if publication_values:
            return publication_values[0]
        return max(values, key=lambda value: len(str(value)))
    if field == "venue":
        non_arxiv = [value for value in values if str(value).casefold() != "arxiv"]
        if non_arxiv:
            return non_arxiv[0]
    return values[0]


def is_publication(record: dict[str, Any]) -> bool:
    """Identify a Scopus publication rather than an indexed preprint."""
    return (
        "scopus" in (record.get("sources") or [])
        and str(record.get("venue_type") or "").casefold() != "preprint"
        and str(record.get("venue") or "").casefold() != "arxiv"
    )


def merge_group(records: list[dict[str, Any]]) -> dict[str, Any]:
    records = sorted(records, key=lambda record: (not is_publication(record), source_reference(record)))
    primary = records[0]
    dois = {
        normalize_doi(record.get("doi"))
        for record in records
        if normalize_doi(record.get("doi"))
    }
    if len(dois) > 1:
        raise ValueError(f"Conflicting DOIs in one identity group: {sorted(dois)}")

    merged: dict[str, Any] = {}
    for field in CANONICAL_FIELDS:
        if field in LIST_FIELDS:
            values = [item for record in records for item in (record.get(field) or [])]
            merged[field] = unique_items(values)
        else:
            merged[field] = preferred_scalar(field, records)

    merged["authors"] = next((record["authors"] for record in records if record.get("authors")), [])
    merged["primary_source"] = (
        "scopus" if is_publication(primary) else next(iter(primary.get("sources") or []), None)
    )
    merged["primary_source_record_id"] = canonical_record_id(primary)
    merged["doi"] = normalize_doi(merged.get("doi"))
    merged["record_id"] = canonical_record_id(merged)
    return merged


def merge_candidates(
    records: list[dict[str, Any]],
    merge_pair_ids: set[str] | None = None,
) -> list[dict[str, Any]]:
    merged = [
        merge_group(group)
        for group in find_groups(records, merge_pair_ids=merge_pair_ids)
    ]
    return sorted(merged, key=lambda record: record["record_id"])


def token_similarity(left: str, right: str) -> float:
    left_tokens = set(left.split())
    right_tokens = set(right.split())
    if not left_tokens or not right_tokens:
        return 0.0
    return len(left_tokens & right_tokens) / len(left_tokens | right_tokens)


def title_affinity(left: dict[str, Any], right: dict[str, Any]) -> float:
    left_title = normalize_title(left.get("title"))
    right_title = normalize_title(right.get("title"))
    if not left_title or not right_title:
        return 0.0
    sequence = SequenceMatcher(None, left_title, right_title, autojunk=False).ratio()
    tokens = token_similarity(left_title, right_title)
    return 0.65 * sequence + 0.35 * tokens


def author_name_tokens(record: dict[str, Any]) -> list[set[str]]:
    names = []
    for author in record.get("authors") or []:
        tokens = {
            token
            for token in re.findall(r"[^\W\d_]+", str(author).casefold())
            if len(token) > 1
        }
        if tokens:
            names.append(tokens)
    return names


def author_tokens(record: dict[str, Any]) -> set[str]:
    return set().union(*author_name_tokens(record)) if record.get("authors") else set()


def author_affinity(left: dict[str, Any], right: dict[str, Any]) -> float:
    left_names = author_name_tokens(left)
    right_names = author_name_tokens(right)
    if not left_names or not right_names:
        return 0.0

    def directional_score(source: list[set[str]], target: list[set[str]]) -> float:
        scores = []
        for source_name in source:
            scores.append(
                max(
                    (
                        len(source_name & target_name)
                        / min(len(source_name), len(target_name))
                        for target_name in target
                    ),
                    default=0.0,
                )
            )
        return sum(scores) / len(scores)

    name_score = (
        directional_score(left_names, right_names)
        + directional_score(right_names, left_names)
    ) / 2
    left_count = len(left_names)
    right_count = len(right_names)
    count_score = min(left_count, right_count) / max(left_count, right_count)
    return 0.80 * name_score + 0.20 * count_score


def year_affinity(left: dict[str, Any], right: dict[str, Any]) -> float:
    try:
        difference = abs(int(left.get("year")) - int(right.get("year")))
    except (TypeError, ValueError):
        return 0.0
    return {0: 1.0, 1: 0.8, 2: 0.5}.get(difference, 0.0)


def affinity(left: dict[str, Any], right: dict[str, Any]) -> dict[str, float]:
    title_score = title_affinity(left, right)
    author_score = author_affinity(left, right)
    year_score = year_affinity(left, right)
    overall = 0.70 * title_score + 0.25 * author_score + 0.05 * year_score
    return {
        "overall": round(overall, 4),
        "title": round(title_score, 4),
        "authors": round(author_score, 4),
        "year": round(year_score, 4),
    }


def meaningful_title_tokens(record: dict[str, Any]) -> set[str]:
    title = normalize_title(record.get("title")) or ""
    return {token for token in title.split() if token not in TITLE_STOPWORDS}


def plausible_affinity_pair(
    left_title_tokens: set[str],
    right_title_tokens: set[str],
    left_author_tokens: set[str],
    right_author_tokens: set[str],
    left_year: Any,
    right_year: Any,
) -> bool:
    if not left_title_tokens or not right_title_tokens:
        return False
    intersection = left_title_tokens & right_title_tokens
    minimum_size = min(len(left_title_tokens), len(right_title_tokens))
    required = 1 if minimum_size <= 2 else 2
    coverage = len(intersection) / minimum_size
    if len(intersection) >= required and coverage >= 0.40:
        return True

    author_overlap = left_author_tokens & right_author_tokens
    try:
        close_year = abs(int(left_year) - int(right_year)) <= 2
    except (TypeError, ValueError):
        close_year = False
    return close_year and len(author_overlap) >= 2 and len(intersection) >= 1


def review_record(record: dict[str, Any]) -> dict[str, Any]:
    return {
        "record_id": record.get("record_id"),
        "databases": record.get("sources") or [],
        "title": record.get("title"),
        "authors": record.get("authors") or [],
        "year": record.get("year"),
        "doi": normalize_doi(record.get("doi")),
        "arxiv_id": record.get("arxiv_id"),
        "scopus_eid": record.get("scopus_eid"),
        "scopus_id": record.get("scopus_id"),
        "source_records": record.get("source_records") or [],
    }


def load_decision_records(path: Path | None) -> dict[str, dict[str, Any]]:
    """Load decided and pending records from the editable decision queue."""
    if path is None or not path.exists():
        return {}
    records = {}
    with path.open(encoding="utf-8") as handle:
        for line_number, line in enumerate(handle, 1):
            if not line.strip():
                continue
            record = json.loads(line)
            if not isinstance(record, dict):
                raise ValueError(f"{path}:{line_number}: expected a JSON object")
            pair_id = record.get("pair_id")
            decision = record.get("decision")
            if not pair_id:
                raise ValueError(
                    f"{path}:{line_number}: pair_id is required"
                )
            if decision is not None and decision not in DECISIONS:
                raise ValueError(
                    f"{path}:{line_number}: decision must be null, "
                    f"{', '.join(sorted(DECISIONS))}"
                )
            if pair_id in records:
                raise ValueError(f"{path}:{line_number}: duplicate decision for {pair_id}")
            records[pair_id] = record
    return records


def load_decisions(path: Path | None) -> dict[str, dict[str, Any]]:
    """Return only actionable merge/separate records from the decision queue."""
    return {
        pair_id: record
        for pair_id, record in load_decision_records(path).items()
        if record.get("decision") in DECISIONS
    }


def decision_queue_record(candidate: dict[str, Any]) -> dict[str, Any]:
    """Build a compact, editable decision record with enough review context."""

    def summary(record: dict[str, Any]) -> dict[str, Any]:
        return {
            "record_id": record.get("record_id"),
            "title": record.get("title"),
            "authors": record.get("authors") or [],
            "year": record.get("year"),
            "doi": record.get("doi"),
            "arxiv_id": record.get("arxiv_id"),
            "scopus_id": record.get("scopus_id"),
        }

    return {
        "pair_id": candidate["pair_id"],
        "decision": None,
        "reviewer": None,
        "decided_at": None,
        "notes": "",
        "affinity": candidate["affinity"]["overall"],
        "left": summary(candidate["left"]),
        "right": summary(candidate["right"]),
    }


def write_decision_queue(
    candidates: list[dict[str, Any]],
    path: Path,
    existing_records: dict[str, dict[str, Any]],
) -> None:
    """Create or refresh the editable queue while preserving reviewer input."""
    queue = []
    for candidate in candidates:
        record = decision_queue_record(candidate)
        record.update(existing_records.get(candidate["pair_id"], {}))
        queue.append(record)
    write_jsonl(queue, path)


def automatic_title(value: Any) -> str:
    """Preserve Unicode letters and numbers when comparing titles."""
    text = unicodedata.normalize("NFKC", str(value or "")).casefold()
    return " ".join("".join(
        char if char.isalnum() or unicodedata.category(char).startswith("S") else " "
        for char in text
    ).split())


def compatible_authors(left: dict[str, Any], right: dict[str, Any]) -> bool:
    """Require a one-to-one author match, allowing initials and name order."""
    def tokens(name: str) -> list[str]:
        text = unicodedata.normalize("NFKD", name.casefold())
        text = "".join(char for char in text if not unicodedata.combining(char))
        return re.findall(r"[^\W\d_]+", text)

    def matches(a: list[str], b: list[str]) -> bool:
        common = Counter(a) & Counter(b)
        if not any(len(token) > 1 for token in common):
            return False
        a_rest = list((Counter(a) - common).elements())
        b_rest = list((Counter(b) - common).elements())

        def compatible_token(x: str, y: str) -> bool:
            return x == y or (min(len(x), len(y)) == 1 and x[0] == y[0])

        def covered(source: list[str], target: list[str]) -> bool:
            return all(any(compatible_token(x, y) for y in target) for x in source)

        # A surname alone is insufficient; require given-name evidence too.
        return bool(a_rest and b_rest and covered(a_rest, b_rest) and covered(b_rest, a_rest)) or (
            not a_rest and not b_rest and sum(common.values()) >= 2
        )

    left_names = [tokens(str(name)) for name in left.get("authors") or []]
    right_names = [tokens(str(name)) for name in right.get("authors") or []]
    if not left_names or len(left_names) != len(right_names):
        return False
    owners: dict[int, int] = {}

    def assign(index: int, visited: set[int]) -> bool:
        for other, name in enumerate(right_names):
            if other in visited or not matches(left_names[index], name):
                continue
            visited.add(other)
            if other not in owners or assign(owners[other], visited):
                owners[other] = index
                return True
        return False

    return all(assign(index, set()) for index in range(len(left_names)))


def automatic_decisions(
    records: list[dict[str, Any]],
    candidates: list[dict[str, Any]],
    decisions: dict[str, dict[str, Any]],
) -> dict[str, dict[str, Any]]:
    """Resolve metadata matches conservatively, without a human review queue."""
    # Include existing manual merges before checking ambiguity and conflicts.
    manual_merges = {
        pair_id for pair_id, decision in decisions.items()
        if decision["decision"] == "merge"
    }
    groups = find_groups(records, manual_merges)
    group_by_reference = {
        source_reference(record): index
        for index, group in enumerate(groups) for record in group
    }
    group_dois = [
        {normalize_doi(record.get("doi")) for record in group} - {None}
        for group in groups
    ]
    group_identifiers = [
        {token for record in group for token in identity_tokens(record)}
        for group in groups
    ]
    forbidden = set()
    for candidate in candidates:
        decision = decisions.get(candidate["pair_id"])
        if decision and decision["decision"] == "separate":
            references = [
                source_reference(dict(candidate[side], sources=candidate[side]["databases"]))
                for side in ("left", "right")
            ]
            forbidden.add(frozenset(group_by_reference[ref] for ref in references))
    eligible: dict[str, tuple[int, int]] = {}
    neighbors: dict[int, set[int]] = {}
    reasons = {}
    for candidate in candidates:
        pair_id = candidate["pair_id"]
        if pair_id in decisions:
            continue
        left, right = candidate["left"], candidate["right"]
        # Audit summaries call this field 'databases'.
        a = group_by_reference[source_reference(dict(left, sources=left["databases"]))]
        b = group_by_reference[source_reference(dict(right, sources=right["databases"]))]
        left_title, right_title = automatic_title(left["title"]), automatic_title(right["title"])
        same_title = bool(left_title) and left_title == right_title
        reason = "insufficient_metadata_evidence"
        if a == b:
            reason = "already_in_same_identity_group"
        elif frozenset((a, b)) in forbidden:
            reason = "existing_separate_decision"
        elif len(group_dois[a] | group_dois[b]) > 1:
            reason = "conflicting_group_dois"
        elif any(
            any(token.startswith(prefix) for token in group_identifiers[a])
            and any(token.startswith(prefix) for token in group_identifiers[b])
            for prefix in ("arxiv:", "scopus:")
        ):
            reason = "conflicting_group_source_identifiers"
        elif same_title:
            if candidate["affinity"]["year"] >= 0.8 and compatible_authors(left, right):
                reason = "matching_title_authors_and_year"
                eligible[pair_id] = (a, b)
                neighbors.setdefault(a, set()).add(b)
                neighbors.setdefault(b, set()).add(a)
        reasons[pair_id] = reason

    resolved = dict(decisions)
    for candidate in candidates:
        pair_id = candidate["pair_id"]
        if pair_id in resolved:
            continue
        reason = reasons[pair_id]
        merge = reason == "already_in_same_identity_group"
        if pair_id in eligible:
            a, b = eligible[pair_id]
            merge = len(neighbors[a]) == len(neighbors[b]) == 1
            if not merge:
                reason = "ambiguous_multiple_matches"
        resolved[pair_id] = {
            "pair_id": pair_id,
            "decision": "merge" if merge else "separate",
            "decision_source": "automatic",
            "policy_version": 1,
            "reason": reason,
        }
    return resolved


def build_review_candidates(
    records: list[dict[str, Any]],
    threshold: float,
    decisions: dict[str, dict[str, Any]],
) -> list[dict[str, Any]]:
    candidates = []
    seen_decisions = set()
    title_token_cache = [meaningful_title_tokens(record) for record in records]
    author_token_cache = [author_tokens(record) for record in records]
    identity_token_cache = [identity_tokens(record) for record in records]
    doi_cache = [normalize_doi(record.get("doi")) for record in records]
    for left_index, right_index in cross_source_pairs(records):
        left = records[left_index]
        right = records[right_index]
        pair_id = review_pair_id(left, right) if decisions else None
        decision_record = decisions.get(pair_id) if pair_id else None
        if decision_record:
            seen_decisions.add(pair_id)

        # Strong identifier matches are automatic and do not need review.
        if identity_token_cache[left_index] & identity_token_cache[right_index]:
            if decision_record and decision_record["decision"] == "separate":
                raise ValueError(
                    f"{pair_id} cannot be kept separate because a strong identifier matches"
                )
            continue

        left_doi = doi_cache[left_index]
        right_doi = doi_cache[right_index]
        if left_doi and right_doi and left_doi != right_doi:
            if decision_record and decision_record["decision"] == "merge":
                raise ValueError(f"{pair_id} cannot merge conflicting DOIs")
            continue

        if not decision_record and not plausible_affinity_pair(
            title_token_cache[left_index],
            title_token_cache[right_index],
            author_token_cache[left_index],
            author_token_cache[right_index],
            left.get("year"),
            right.get("year"),
        ):
            continue

        if pair_id is None:
            pair_id = review_pair_id(left, right)
        scores = affinity(left, right)
        if scores["overall"] < threshold and not decision_record:
            continue

        ordered = sorted((left, right), key=source_reference)
        candidates.append(
            {
                "pair_id": pair_id,
                "status": decision_record["decision"] if decision_record else "pending",
                "affinity_model": {
                    "version": 1,
                    "weights": {"title": 0.70, "authors": 0.25, "year": 0.05},
                    "review_threshold": threshold,
                },
                "affinity": scores,
                "left": review_record(ordered[0]),
                "right": review_record(ordered[1]),
                "decision_metadata": decision_record,
            }
        )

    unknown_decisions = set(decisions) - seen_decisions
    if unknown_decisions:
        raise ValueError(
            "Decisions do not match current cross-source records: "
            + ", ".join(sorted(unknown_decisions))
        )
    return sorted(
        candidates,
        key=lambda candidate: (-candidate["affinity"]["overall"], candidate["pair_id"]),
    )


def write_jsonl(records: Iterable[dict[str, Any]], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as handle:
        for record in records:
            handle.write(json.dumps(record, sort_keys=True, ensure_ascii=False) + "\n")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", action="append", required=True, type=Path)
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--bib-out", required=True, type=Path)
    parser.add_argument("--review-out", required=True, type=Path)
    parser.add_argument("--decisions", type=Path)
    parser.add_argument(
        "--manual-review", action="store_true",
        help="Leave metadata-only matches pending for manual review instead of resolving automatically.",
    )
    parser.add_argument(
        "--affinity-threshold",
        type=float,
        default=0.60,
        help="Minimum affinity included in the decision audit (default: 0.60).",
    )
    args = parser.parse_args()
    if not 0.0 <= args.affinity_threshold <= 1.0:
        raise SystemExit("--affinity-threshold must be between 0 and 1")

    source_records = read_jsonl(args.input)
    decisions_path = args.decisions or args.review_out.with_name(
        "deduplication-decisions.jsonl"
    )
    decision_records = load_decision_records(decisions_path)
    # Recompute machine decisions from current metadata on every run.
    decision_records = {
        pair_id: record for pair_id, record in decision_records.items()
        if record.get("decision_source") != "automatic"
    }
    decisions = {
        pair_id: record
        for pair_id, record in decision_records.items()
        if record.get("decision") in DECISIONS
    }
    review_candidates = build_review_candidates(
        source_records,
        threshold=args.affinity_threshold,
        decisions=decisions,
    )
    if not args.manual_review:
        decisions = automatic_decisions(source_records, review_candidates, decisions)
        for candidate in review_candidates:
            decision = decisions[candidate["pair_id"]]
            candidate["status"] = decision["decision"]
            candidate["decision_metadata"] = decision
    merge_pair_ids = {
        pair_id
        for pair_id, decision in decisions.items()
        if decision["decision"] == "merge"
    }
    automatic_records = merge_candidates(source_records)
    records = (
        merge_candidates(source_records, merge_pair_ids=merge_pair_ids)
        if merge_pair_ids
        else automatic_records
    )
    write_jsonl(records, args.out)
    write_bibtex(records, args.bib_out)
    write_jsonl(review_candidates, args.review_out)
    write_decision_queue(review_candidates, decisions_path, {**decision_records, **decisions})
    print(
        json.dumps(
            {
                "inputs": [str(path) for path in args.input],
                "records_read": len(source_records),
                "records_written": len(records),
                "automatic_duplicates_merged": len(source_records)
                - len(automatic_records),
                "metadata_merges_applied": sum(
                    decision["decision"] == "merge" and decision.get("decision_source") == "automatic"
                    for decision in decisions.values()
                ),
                "reviewer_merges_applied": sum(
                    decision["decision"] == "merge" and decision.get("decision_source") != "automatic"
                    for decision in decisions.values()
                ),
                "mode": "manual-review" if args.manual_review else "automatic",
                "review_candidates": len(review_candidates),
                "pending_review": sum(
                    candidate["status"] == "pending"
                    for candidate in review_candidates
                ),
                "affinity_threshold": args.affinity_threshold,
                "output": str(args.out),
                "bib_output": str(args.bib_out),
                "review_output": str(args.review_out),
                "decisions_output": str(decisions_path),
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
