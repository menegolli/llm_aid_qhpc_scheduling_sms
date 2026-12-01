# Quantum scheduling search project

Open this folder as its own workspace in a fresh session. To start the first run, give the model this instruction.

> Start iteration 001. Follow ITERATIONS.md and use sms_query_generation_prompt_v0.1.md to prepare the two queries. Save the frozen pair, rationale and agent record in the iteration folder. Hand the query files to our team for execution and mark the iteration `awaiting team results`.

The team fills in one short report after each review. To resume in another session, ask the model to process the saved report for that iteration using `ITERATIONS.md`. The ledger links each decision to the queries and people or models involved. [Human report template](templates/iteration/human-validation.md) · [Iteration rules and ledger](ITERATIONS.md)

## Materials

| When to use them | Files in this project |
| --- | --- |
| Initial query design | [Generation prompt](sms_query_generation_prompt_v0.1.md), [four design papers](initial_corpus/query-design-v0.1.csv), [seven research questions](study/research-questions.tex), [codebook vocabulary](study/codebook-v1-reference.xlsx), [eligibility protocol](study/protocol.md), [study plan](plan.md) and [methodology paper](sota/1-s2.0-S0950584924002167-main.pdf). Use the RQ field names, types and options from the codebook. |
| Human validation, after freezing the queries | [20-paper reference set](initial_corpus/final_20_papers_adjudicated.csv), [adjudication workbook](initial_corpus/final_20_papers_adjudicated.xlsx), [full texts](initial_corpus/20_papers/papers/) and [coverage worksheet](review/coverage-template.csv). Each worksheet row identifies a paper, its design or validation group and its PDF path relative to this project. |
| Implementation and provenance | [Original authoring brief](prompt_minus_1.md), [source repository’s interface notes](study/02-search-results/README.md), [local search and processing scripts](scripts/) and [SHA-256 manifest of copied files](INPUTS.sha256). |

All 14 local files named by the generation prompt are included. One methodology paper was supplied. The additional-methodology folder in the prompt is optional. The previous iteration record, search exports and human validation report are produced during the study. A live Scopus search requires the team's own API access.

## Team instructions for running the searches

A member of the human study team executes the frozen queries and returns the raw exports and execution details. To use the bundled harvesters, run the following commands from the project root. The example targets the first attempt in iteration 001. For another attempt, choose a fresh results directory. Set the Scopus view and harvest caps for the run. Both harvesters default to 1,000 records and accept `--max-results 0` to request all available pages. The Scopus harvester reads `SCOPUS_API_KEY` from the environment.

```sh
sms_run=iterations/001
sms_results="$sms_run/results/attempt-01"

python3 scripts/harvest_scopus.py --query-file "$sms_run/scopus.txt" --out-dir "$sms_results/scopus/raw"
python3 scripts/harvest_arxiv.py --query-file "$sms_run/arxiv.txt" --out-dir "$sms_results/arxiv/raw"
```

## Local processing of the team's exports

Once the team supplies the results, the model can normalize, deduplicate and hash the files locally. Use the attempt the team identified.

```sh
sms_run=iterations/001
sms_results="$sms_run/results/attempt-01"

python3 scripts/normalize_scopus.py --raw-dir "$sms_results/scopus/raw" --out "$sms_results/scopus/records.jsonl"
python3 scripts/normalize_arxiv.py --raw-dir "$sms_results/arxiv/raw" --out "$sms_results/arxiv/records.jsonl"
python3 scripts/merge_candidates.py --input "$sms_results/scopus/records.jsonl" --input "$sms_results/arxiv/records.jsonl" \
  --out "$sms_results/union/records.jsonl" --bib-out "$sms_results/union/records.bib" \
  --review-out "$sms_results/union/deduplication-review.jsonl" --manual-review
python3 scripts/hash_exports.py --root "$sms_results" --out "$sms_run/attempt-01-hashes.json"
```

The harvesters write source manifests alongside the raw directories. Record the actual totals, caps and completion status. If reviewers resolve uncertain duplicate pairs, update the decisions file beside the union, rerun the merge and refresh its hashes before using that union for coverage or sampling.
