#!/usr/bin/env python3
"""Harvest arXiv API Atom XML pages for a frozen SMS query."""

from __future__ import annotations

import argparse

from harvest_state import tracked_run, finish, progress, harvest_summary
import json
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path


ATOM_NS = "http://www.w3.org/2005/Atom"
OPENSEARCH_NS = "http://a9.com/-/spec/opensearch/1.1/"
NS = {"atom": ATOM_NS, "opensearch": OPENSEARCH_NS}
API_ENDPOINT = "https://export.arxiv.org/api/query"
# The API rejects request lines above 4094 bytes. Leave room for the method and
# HTTP version rather than relying on the exact upstream-server calculation.
MAX_GET_URL_LENGTH = 3900


def compact_query(path: Path) -> str:
    lines = []
    for line in path.read_text(encoding="utf-8").splitlines():
        stripped = line.strip()
        if stripped and not stripped.startswith("#"):
            lines.append(stripped)
    return " ".join(lines)


def build_request(params: dict[str, object], user_agent: str) -> urllib.request.Request:
    """Use POST when encoded query parameters would exceed the API GET limit."""
    encoded_params = urllib.parse.urlencode(params)
    url = API_ENDPOINT + "?" + encoded_params
    headers = {"User-Agent": user_agent}
    if len(url.encode("ascii")) <= MAX_GET_URL_LENGTH:
        return urllib.request.Request(url, headers=headers)
    headers["Content-Type"] = "application/x-www-form-urlencoded"
    return urllib.request.Request(
        API_ENDPOINT,
        data=encoded_params.encode("ascii"),
        headers=headers,
        method="POST",
    )


def fetch(request: urllib.request.Request) -> bytes:
    try:
        with urllib.request.urlopen(request, timeout=120) as response:
            return response.read()
    except urllib.error.HTTPError as error:
        details = error.read().decode("utf-8", errors="replace").strip()
        message = (
            f"arXiv API request failed: {request.get_method()} "
            f"{request.full_url} returned HTTP {error.code} {error.reason}"
        )
        if details:
            message += f"\n{details}"
        raise SystemExit(message) from error


def int_from_feed(root: ET.Element, name: str) -> int | None:
    element = root.find(f"opensearch:{name}", NS)
    if element is None or element.text is None:
        return None
    try:
        return int(element.text.strip())
    except ValueError:
        return None


def entry_count(root: ET.Element) -> int:
    entries = root.findall("atom:entry", NS)
    if len(entries) == 1:
        title = entries[0].findtext("atom:title", default="", namespaces=NS).strip()
        if title.lower() == "error":
            return 0
    return len(entries)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--query-file", required=True, type=Path)
    parser.add_argument("--out-dir", required=True, type=Path)
    parser.add_argument("--start", type=int, default=0)
    parser.add_argument("--max-results", type=int, default=1000,
                        help="Maximum retrieved records; 0 retrieves all available pages.")
    parser.add_argument("--page-size", type=int, default=100)
    parser.add_argument("--sort-by", default="submittedDate")
    parser.add_argument("--sort-order", default="ascending")
    parser.add_argument(
        "--user-agent",
        default="qc_scheduling_SMS/0.1 (systematic-mapping-study)",
        help="Set a project-specific user agent; include contact info if appropriate.",
    )
    parser.add_argument("--delay-seconds", type=float, default=3.0)
    args = parser.parse_args()

    if not 1 <= args.page_size <= 2000:
        raise SystemExit("arXiv API slices should be at most 2000 records.")

    if args.start < 0 or args.max_results < 0 or args.delay_seconds < 0:
        raise SystemExit("Start, maximum results and delay must be nonnegative.")
    query = compact_query(args.query_file)
    if not query:
        raise SystemExit("Query must not be empty.")

    manifest = {
        "collector_file": __file__,
        "query_file": str(args.query_file),
        "query": query,
        "endpoint": API_ENDPOINT,
        "started_at": datetime.now(timezone.utc).isoformat(),
        "start": args.start,
        "max_results_requested": args.max_results,
        "page_size": args.page_size,
        "sort_by": args.sort_by,
        "sort_order": args.sort_order,
        "pages": [],
    }

    with tracked_run(args.out_dir, manifest) as save:
        progress(f"arXiv: starting harvest; page size {args.page_size}; "
                 f"limit {args.max_results or 'all'}; saving raw pages to {args.out_dir}")
        current_start = args.start
        fetched = 0
        seen = set()
        total_results = None

        while args.max_results == 0 or fetched < args.max_results:
            max_results = args.page_size if args.max_results == 0 else min(args.page_size, args.max_results - fetched)
            params = {
                "search_query": query,
                "start": current_start,
                "max_results": max_results,
                "sortBy": args.sort_by,
                "sortOrder": args.sort_order,
            }
            request = build_request(params, args.user_agent)
            page_number = len(manifest["pages"]) + 1
            progress(f"arXiv: requesting page {page_number}, offset {current_start}, "
                     f"count {max_results}, method {request.get_method()}; "
                     "waiting for API response (socket timeout 120s)")
            request_started = time.monotonic()
            data = fetch(request)
            root = ET.fromstring(data)

            errors = root.findall("atom:entry", NS)
            if any(e.findtext("atom:title", default="", namespaces=NS).strip().lower() == "error" for e in errors):
                (args.out_dir / "api-error.xml").write_bytes(data)
                raise RuntimeError("arXiv returned an Atom error feed.")
            page_total = int_from_feed(root, "totalResults")
            if page_total is None:
                raise RuntimeError("arXiv response lacks a valid totalResults.")
            if total_results is not None and page_total != total_results:
                manifest["totals_changed"] = True
            if total_results is None:
                total_results = int_from_feed(root, "totalResults")
                manifest["total_results_reported"] = total_results

            page_entries = entry_count(root)
            page_name = f"arxiv_{current_start:06d}_{max_results:06d}.xml"
            page_path = args.out_dir / page_name
            page_path.write_bytes(data)
            manifest["pages"].append(
                {
                    "file": str(page_path),
                    "method": request.get_method(),
                    "url": request.full_url,
                    "start": current_start,
                    "max_results": max_results,
                    "entries": page_entries,
                }
            )

            ids = [entry.findtext("atom:id", default="", namespaces=NS) for entry in errors]
            if any(not value for value in ids):
                raise RuntimeError("arXiv entry lacks an identifier.")
            seen.update(ids)
            manifest.update(records_fetched=fetched + page_entries, unique_records=len(seen))
            save()
            progress(f"arXiv: saved page {page_number} ({page_entries} records, "
                     f"{time.monotonic() - request_started:.1f}s); {harvest_summary(manifest)}")
            if page_entries == 0:
                break

            fetched += page_entries
            current_start += max_results

            if total_results is not None and current_start >= total_results:
                break
            if args.max_results == 0 or fetched < args.max_results:
                progress(f"arXiv: waiting {args.delay_seconds:g}s before the next request")
                time.sleep(args.delay_seconds)

        finish(manifest, seen, fetched, args.start)
        progress(f"arXiv: {manifest['status']}; {harvest_summary(manifest)}. "
                 f"Manifest: {args.out_dir.parent / 'manifest.json'}")


if __name__ == "__main__":
    main()
