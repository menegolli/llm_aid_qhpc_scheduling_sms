# Iteration record

| Run details | Entry |
| --- | --- |
| Iteration, parent, editor and date with UTC offset | |
| Prompt version, input versions or hashes, and any additional instructions | |
| Parent report and findings used for this revision | |
| Status and next action | |

## Participants

Add one row for the lead model and one for each subagent used at any stage. Identify the agent's parent when work is delegated. Record exposed settings such as reasoning effort, temperature, top-p, seed and tools. Record the actual model/version and interface or run ID when available. Use `unavailable` for unreported information and `N/A` for model fields on a human-only step.

**Subagents used** _____ (list IDs, enter `none` for confirmed no delegation, or `unavailable` when delegation is unreported).

| Stage | Actor / parent / run ID | Role and assigned task | Model/version and interface | Settings and tools | Contribution or saved output |
| --- | --- | --- | --- | --- | --- |
| | | | | | |

## Generation and revisions

Save the exact strings as `scopus.txt` and `arxiv.txt`. Enter their versions and SHA-256 hashes. Record the conceptual expression, the fields searched, syntax choices, limits and any untested syntax.

| Concept or clause | Terms and source, including pilot DOI when applicable | Role, rationale and potential misses |
| --- | --- | --- |
| | | |

| Reviewer finding, paper or criterion | Edit or disposition | Reason and affected source or screening stage |
| --- | --- | --- |
| | | |

## Team execution and validation

Set the status to `awaiting team results` when the frozen pair is handed over. Fill the table from the human operator's execution details and supplied exports.

| Source / attempt | Operator, date, interface and settings | Reported / fetched | Complete, capped or partial | Manifest, export format and hash file |
| --- | --- | --- | --- | --- |
| Scopus | | | | |
| arXiv | | | | |

Record the deduplicated union path, deduplication decisions and `coverage.csv`. Compute the union from distinct works hit in either source. Use `pending` for unmeasured counts.

| Validation group | Scopus | arXiv | Union |
| --- | --- | --- | --- |
| Design papers | pending / 4 | pending / 4 | pending / 4 |
| Additional papers | pending / 16 | pending / 16 | pending / 16 |
| All papers | pending / 20 | pending / 20 | pending / 20 |

**Human outcome.** Link the completed `human-validation.md`. Enter the review decision, included/screened count, and next iteration or final files. Update the project ledger.
