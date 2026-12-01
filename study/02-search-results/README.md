# Search Results

Store raw database exports and normalized candidate records here.

Expected generated files:

- `arxiv/runs/<timestamp>/raw/*.xml`: raw Atom XML pages from one arXiv query run.
- `arxiv/runs/<timestamp>/manifest.json`: arXiv harvest metadata for that run.
- `arxiv/runs/<timestamp>/candidates.jsonl`: normalized arXiv records for that run.
- `arxiv/runs/<timestamp>/candidates.bib`: BibTeX citations for that run.
- `scopus/runs/<timestamp>/raw/scopus.json`: all raw Scopus entries from one
  query run in one file.
- `scopus/runs/<timestamp>/manifest.json`: Scopus harvest metadata for that run.
- `scopus/runs/<timestamp>/candidates.jsonl`: normalized Scopus records for that run.
- `scopus/runs/<timestamp>/candidates.bib`: BibTeX citations for that run.
- `combined/runs/scopus-<scopus-run-id>__arxiv-<arxiv-run-id>/candidates.jsonl`:
  canonical, deduplicated records from the selected Scopus and arXiv campaigns.
- `combined/runs/scopus-<scopus-run-id>__arxiv-<arxiv-run-id>/candidates.bib`:
  consolidated BibTeX generated from the deduplicated records.
- `combined/runs/scopus-<scopus-run-id>__arxiv-<arxiv-run-id>/deduplication-review.jsonl`:
  generated cross-database possible matches, component affinity scores, source
  metadata, and review status.
- `combined/runs/scopus-<scopus-run-id>__arxiv-<arxiv-run-id>/deduplication-decisions.jsonl`:
  an automatically generated, reviewer-editable queue containing the possible
  matches and their `merge` or `separate` decisions.

The pipeline wrappers create UTC timestamped run directories automatically,
for example `scopus/runs/20260720T143012Z/`. Set `HARVEST_RUN_ID` to choose a
shared run name, or `SCOPUS_RUN_DIR` / `ARXIV_RUN_DIR` to choose a complete
source-specific path. Existing directories are never reused by a harvester.
`python3 qc.py pipeline all` finishes by merging the two source datasets with the
shared run ID. To merge the newest completed run from each source, run:

```sh
python3 qc.py merge
```

The merged JSONL uses a fixed schema and selects its canonical `record_id` in
this order: normalized DOI, unversioned arXiv ID, then Scopus ID. Source IDs,
the source list, and raw-file provenance are retained on merged records.
DOI, arXiv, and Scopus identifier matches are merged automatically. Other
cross-database pairs receive an affinity score composed of title similarity
(70%), author similarity (25%), and publication-year proximity (5%). Pairs at
or above the default `0.60` threshold remain separate and are written for human
review.

Do not edit `deduplication-review.jsonl`: it is generated audit output. The
merge automatically creates `deduplication-decisions.jsonl` beside it with one
line per possible match. Each line includes the pair ID, affinity, and a compact
summary of both records. To act on a pair, change only its `decision` from
`null` to `"merge"`:

```json
{"pair_id":"pair:...","decision":"merge","reviewer":"AB","decided_at":"2026-08-19","notes":"Same work","affinity":0.93,"left":{"title":"First title"},"right":{"title":"Second title"}}
```

Or, when the records represent different works:

```json
{"pair_id":"pair:...","decision":"separate","reviewer":"AB","decided_at":"2026-08-19","notes":"Different works","affinity":0.93,"left":{"title":"First title"},"right":{"title":"Second title"}}
```

Leave undecided entries as `"decision":null`. The `reviewer`, `decided_at`, and
`notes` fields are optional but useful for the audit trail. Rerun the merge
after saving the file. Decided entries are preserved, merge decisions are
applied, and the generated review file shows `"status":"merge"` or
`"status":"separate"`. Set `DEDUPLICATION_DECISIONS` to put the editable queue
elsewhere.

The Scopus harvester builds the combined file from the exact page list recorded
in the campaign manifest, validates it, and then removes the individual API
page files. Page request metadata remains in the manifest for provenance.

To combine an existing campaign again:

```sh
SCOPUS_RUN_DIR=study/02-search-results/scopus/runs/<timestamp> \
  python3 qc.py combine-scopus
```

Scopus API harvest:

```sh
cp .env.example .env
$EDITOR .env

python3 scripts/harvest_scopus.py \
  --query-file study/01-queries/scopus-query.txt \
  --out-dir study/02-search-results/scopus/raw \
  --view COMPLETE \
  --count 25 \
  --max-results 1000
```

If Scopus returns `AUTHORIZATION_ERROR` for `COMPLETE`, rerun with
`--view STANDARD`. This usually means the API key works, but the richer Scopus
view is not enabled for the key, institution, IP address, or token.

If Scopus returns `INVALID_INPUT` with `Exceeds the maximum number allowed for
the service level`, keep `--count 25` or reduce it further. Some service levels
reject larger request pages.

If a database license does not allow public redistribution of raw exports, keep
only derived metadata that can be shared, plus query logs, counts, identifiers,
and file hashes in the private working copy.
