"""Durable, non-secret harvest metadata shared by the API collectors."""

import hashlib
import json
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from zoneinfo import ZoneInfo


def progress(message):
    """Flush operational progress immediately, including when stdout is redirected."""
    stamp = datetime.now(ZoneInfo("Europe/Vienna")).isoformat(timespec="seconds")
    print(f"[{stamp}] {message}", flush=True)


def harvest_summary(manifest):
    total = manifest.get("total_results_reported", "unknown")
    fetched = manifest.get("records_fetched", 0)
    unique = manifest.get("unique_records", 0)
    summary = f"{fetched} records fetched; {unique} unique; reported total {total}"
    if fetched > unique:
        summary += f"; {fetched - unique} repeated identifiers"
    if manifest.get("totals_changed"):
        summary += "; reported total changed during retrieval"
    if manifest.get("stop_reason"):
        summary += f"; stopped: {manifest['stop_reason']}"
    return summary


def timestamps():
    now = datetime.now(timezone.utc)
    return now.isoformat(), now.astimezone(ZoneInfo("Europe/Vienna")).isoformat()


def checksum(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def checkpoint(path, manifest):
    temp = path.with_suffix(".tmp")
    temp.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    temp.replace(path)


@contextmanager
def tracked_run(out_dir, manifest):
    path = out_dir.parent / "manifest.json"
    if path.exists() or (out_dir.exists() and any(out_dir.iterdir())):
        raise SystemExit("Refusing to overwrite an existing harvest; choose a new output directory.")
    out_dir.mkdir(parents=True, exist_ok=True)
    manifest["query_sha256"] = checksum(manifest["query_file"])
    manifest["collector_sha256"] = checksum(manifest.pop("collector_file"))
    manifest["started_at"], manifest["started_at_vienna"] = timestamps()
    manifest.update(status="running", complete=False, records_fetched=0)
    checkpoint(path, manifest)
    try:
        yield lambda: checkpoint(path, manifest)
    except BaseException as exc:
        # API exceptions may contain response bodies; keep only the exception
        # class here so credentials cannot enter persistent metadata.
        manifest.update(status="failed", complete=False, error_type=type(exc).__name__)
        progress(f"Harvest failed ({type(exc).__name__}); {harvest_summary(manifest)}. Manifest: {path}")
        raise
    finally:
        manifest["finished_at"], manifest["finished_at_vienna"] = timestamps()
        checkpoint(path, manifest)


def finish(manifest, seen, fetched, start):
    total = manifest.get("total_results_reported")
    complete = (start == 0 and total is not None and len(seen) == total
                and fetched == total and not manifest.get("totals_changed", False)
                and not manifest.get("stop_reason"))
    manifest.update(records_fetched=fetched, unique_records=len(seen),
                    complete=complete, status="complete" if complete else "incomplete")
