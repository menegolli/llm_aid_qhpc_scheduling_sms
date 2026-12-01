#!/usr/bin/env python3
"""Harvest Scopus Search API JSON pages for a frozen SMS query."""

from __future__ import annotations

import argparse

from harvest_state import tracked_run, finish, progress, harvest_summary
import json
import os
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


ENDPOINT = "https://api.elsevier.com/content/search/scopus"
VIEW_LIMITS = {"STANDARD": 200, "COMPLETE": 25}
DEFAULT_COUNTS = {"STANDARD": 200, "COMPLETE": 25}


def resolve_page_size(view, count=None):
    count = DEFAULT_COUNTS[view] if count is None else count
    if not 1 <= count <= VIEW_LIMITS[view]:
        raise ValueError(f"{view} supports 1-{VIEW_LIMITS[view]} records per request; received {count}.")
    return count


def load_env_file(path: Path) -> dict[str, str]:
    values = {}
    if not path.exists():
        return values

    for line in path.read_text(encoding="utf-8").splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#") or "=" not in stripped:
            continue
        key, value = stripped.split("=", 1)
        key = key.strip()
        value = value.strip().strip("'\"")
        if key:
            values[key] = value
    return values


def compact_query(path: Path) -> str:
    lines = []
    for line in path.read_text(encoding="utf-8").splitlines():
        stripped = line.strip()
        if stripped and not stripped.startswith("#"):
            lines.append(stripped)
    return " ".join(lines)


def get_total_results(payload: dict[str, Any]) -> int | None:
    search_results = payload.get("search-results")
    if not isinstance(search_results, dict):
        return None

    value = search_results.get("opensearch:totalResults")
    if value is None:
        return None
    try:
        return int(str(value))
    except ValueError:
        return None


def get_entries(payload: dict[str, Any]) -> list[dict[str, Any]]:
    search_results = payload.get("search-results")
    if not isinstance(search_results, dict):
        return []

    entries = search_results.get("entry", [])
    if isinstance(entries, list):
        return [entry for entry in entries if isinstance(entry, dict)]
    return []


def fetch_json(
    url: str,
    api_key: str,
    inst_token: str | None,
    user_agent: str,
) -> dict[str, Any]:
    headers = {
        "Accept": "application/json",
        "User-Agent": user_agent,
        "X-ELS-APIKey": api_key,
    }
    if inst_token:
        headers["X-ELS-Insttoken"] = inst_token

    request = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(request, timeout=120) as response:
            data = response.read()
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")
        if exc.code == 401 and "AUTHORIZATION_ERROR" in detail:
            detail += (
                "\n\nHint: your API key was accepted, but this key or network "
                "is not entitled to the requested Scopus API view. Try "
                "`--view STANDARD`; if you need `COMPLETE`, connect through "
                "your institution/VPN, set SCOPUS_INST_TOKEN if Elsevier gave "
                "you one, or ask Elsevier to enable the required access."
            )
        if exc.code == 400 and "Exceeds the maximum number allowed" in detail:
            detail += (
                "\n\nHint: reduce the request page size with `--count 25`. "
                "Some Scopus service levels reject larger `count` values even "
                "when the API documentation lists a higher maximum for the view."
            )
        raise SystemExit(f"Scopus API returned HTTP {exc.code}: {detail}") from exc

    return json.loads(data.decode("utf-8"))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--query-file", required=True, type=Path)
    parser.add_argument("--out-dir", required=True, type=Path)
    parser.add_argument("--api-key", default=None)
    parser.add_argument("--inst-token", default=None)
    parser.add_argument("--env-file", type=Path, default=Path(".env"))
    parser.add_argument("--start", type=int, default=0)
    parser.add_argument("--pagination", choices=["offset", "cursor"], default="offset",
                        help="Use cursor for sequential retrieval; offset retains legacy --start support.")
    parser.add_argument("--max-results", type=int, default=1000,
                        help="Maximum retrieved records; 0 retrieves all available pages.")
    parser.add_argument(
        "--count",
        type=int,
        default=None,
        help="Records per page: default STANDARD=200 (max 200), COMPLETE=25 (max 25).",
    )
    parser.add_argument(
        "--view",
        type=str.upper,
        choices=sorted(VIEW_LIMITS),
        default="COMPLETE",
        help="Scopus response view (case-insensitive).",
    )
    parser.add_argument("--sort", default=None, help="Optional Scopus sort parameter.")
    parser.add_argument("--delay-seconds", type=float, default=1.0)
    parser.add_argument(
        "--user-agent",
        default="qc_scheduling_SMS/0.1 (systematic-mapping-study)",
        help="Set a project-specific user agent; include contact info if appropriate.",
    )
    args = parser.parse_args()
    try:
        count = resolve_page_size(args.view, args.count)
    except ValueError as exc:
        parser.error(str(exc))

    env_file_values = load_env_file(args.env_file)
    api_key = args.api_key or os.environ.get("SCOPUS_API_KEY") or env_file_values.get("SCOPUS_API_KEY")
    inst_token = (
        args.inst_token
        or os.environ.get("SCOPUS_INST_TOKEN")
        or env_file_values.get("SCOPUS_INST_TOKEN")
    )

    if not api_key:
        raise SystemExit("Set SCOPUS_API_KEY in the environment, add it to .env, or pass --api-key.")

    if args.start < 0 or args.max_results < 0 or args.delay_seconds < 0:
        raise SystemExit("Start, maximum results and delay must be nonnegative.")
    if args.pagination == "cursor" and args.start != 0:
        parser.error("Cursor pagination requires --start 0")
    query = compact_query(args.query_file)
    if not query:
        raise SystemExit("Query must not be empty.")

    manifest = {
        "collector_file": __file__,
        "query_file": str(args.query_file),
        "query": query,
        "endpoint": ENDPOINT,
        "started_at": datetime.now(timezone.utc).isoformat(),
        "start": args.start,
        "pagination": args.pagination,
        "max_results_requested": args.max_results,
        "count": count,
        "view": args.view,
        "sort": args.sort,
        "pages": [],
    }

    with tracked_run(args.out_dir, manifest) as save:
        progress(f"Scopus: starting {args.view} harvest; {args.pagination} pagination; page size {count}; "
                 f"limit {args.max_results or 'all'}; saving raw pages to {args.out_dir}")
        current_start = args.start
        fetched = 0
        seen = set()
        total_results = None
        cursor = "*"
        used_cursors = set()

        while args.max_results == 0 or fetched < args.max_results:
            page_count = count if args.max_results == 0 else min(count, args.max_results - fetched)
            params = {
                "query": query,
                "count": page_count,
                "view": args.view,
                "httpAccept": "application/json",
            }
            if args.pagination == "cursor":
                params["cursor"] = cursor
                used_cursors.add(cursor)
            else:
                params["start"] = current_start
            if args.sort:
                params["sort"] = args.sort

            url = ENDPOINT + "?" + urllib.parse.urlencode(params)
            page_number = len(manifest["pages"]) + 1
            position = f"cursor pagination, {fetched} records fetched" if args.pagination == "cursor" else f"offset {current_start}"
            progress(f"Scopus: requesting page {page_number}, {position}, "
                     f"count {page_count}; waiting for API response (socket timeout 120s)")
            request_started = time.monotonic()
            payload = fetch_json(url, api_key, inst_token, args.user_agent)

            page_total = get_total_results(payload)
            if page_total is None:
                (args.out_dir / "api-error.json").write_text(json.dumps(payload), encoding="utf-8")
                raise RuntimeError("Scopus response lacks a valid totalResults.")
            if total_results is not None and page_total != total_results:
                manifest["totals_changed"] = True
            if total_results is None:
                total_results = get_total_results(payload)
                manifest["total_results_reported"] = total_results

            entries = get_entries(payload)
            file_name = f"scopus_{current_start:06d}_{page_count:03d}_{args.view.lower()}.json"
            page_path = args.out_dir / file_name
            page_path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")

            manifest["pages"].append(
                {
                    "file": str(page_path),
                    "url_without_key": url,
                    "start": current_start,
                    "count": page_count,
                    "entries": len(entries),
                    **({"cursor": cursor} if args.pagination == "cursor" else {}),
                }
            )

            if any("error" in entry for entry in entries):
                if total_results != 0:
                    raise RuntimeError("Scopus returned an error entry.")
                entries = []
                manifest["pages"][-1]["entries"] = 0
            ids = [entry.get("eid") or entry.get("dc:identifier") for entry in entries]
            if any(not value for value in ids):
                raise RuntimeError("Scopus entry lacks an identifier.")
            repeated = len(ids) - len(set(ids) - seen)
            seen.update(ids)
            manifest.update(records_fetched=fetched + len(entries), unique_records=len(seen))
            save()
            progress(f"Scopus: saved page {page_number} ({len(entries)} records, "
                     f"{time.monotonic() - request_started:.1f}s); {harvest_summary(manifest)}")
            if not entries:
                if fetched < total_results:
                    manifest["stop_reason"] = "empty_page_before_total"
                break

            fetched += len(entries)
            current_start += len(entries) if args.pagination == "cursor" else page_count

            if args.pagination == "cursor" and repeated:
                manifest["stop_reason"] = "repeated_identifiers"
                progress("Scopus: stopping because cursor pages repeated identifiers; retrieval is incomplete")
                break
            if total_results is not None and current_start >= total_results:
                break
            if args.max_results and fetched >= args.max_results:
                break
            if args.pagination == "cursor":
                continuation = payload["search-results"].get("cursor", {})
                next_cursor = continuation.get("@next") if isinstance(continuation, dict) else None
                if not isinstance(next_cursor, str) or not next_cursor.strip():
                    manifest["stop_reason"] = "missing_next_cursor"
                    progress("Scopus: stopping because the API omitted the next cursor before the reported total")
                    break
                if next_cursor in used_cursors:
                    manifest["stop_reason"] = "repeated_cursor"
                    progress("Scopus: stopping because the API cursor did not advance")
                    break
                cursor = next_cursor
            if args.max_results == 0 or fetched < args.max_results:
                progress(f"Scopus: waiting {args.delay_seconds:g}s before the next request")
                time.sleep(args.delay_seconds)

        finish(manifest, seen, fetched, args.start)
        progress(f"Scopus: {manifest['status']}; {harvest_summary(manifest)}. "
                 f"Manifest: {args.out_dir.parent / 'manifest.json'}")


if __name__ == "__main__":
    main()
