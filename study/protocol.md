# Systematic Mapping Study Protocol

## Scope

This study maps research on scheduling, orchestration, resource allocation, and
execution planning for quantum-classical workloads.

The focus is on software and systems mechanisms that decide when, where, or how
hybrid quantum-classical work is executed. This includes cloud backend
selection, provider selection, queue-aware execution, workflow orchestration,
resource allocation, and scheduling of hybrid quantum-classical tasks.

## Research Questions

| ID | Research question |
| --- | --- |
| RQ1 | How has research on scheduling quantum and quantum–classical workloads developed? |
| RQ2 | At which system levels are scheduling decisions made, and which objects and decisions are scheduled? |
| RQ3 | Which workload, resource, and system-state abstractions, limitations, constraints, and objectives characterize quantum scheduling? |
| RQ4 | Which scheduling algorithms, policies, and integration mechanisms have been proposed? |
| RQ5 | How are quantum scheduling approaches evaluated, and how mature is the available evidence? |
| RQ6 | Which limitations, evidence gaps, and research opportunities remain? |
| RQ7 | How do the structures of quantum and quantum-classical algorithms determine their scheduling requirements and the benefits achievable through scheduling? |

The research-question table also describes what reviewers should extract for each question. [Research-question table](research-questions.tex)

## Database Search

Primary databases:

- Scopus
- arXiv

Optional follow-up databases, depending on available access:

- ACM Digital Library
- IEEE Xplore
- ScienceDirect
- SpringerLink

The pilot Scopus and arXiv queries are stored in `01-queries/`. The model
prepares each query pair. Only the human study team executes searches in
Scopus and arXiv, including the final frozen pair. For each search the team
provides the execution date, database, interface or API endpoint, exact query
string, result count and export. Record the export format and file hashes
during local post-processing.

## Screening

Screening is performed in two passes:

1. Title and abstract screening.
2. Full-text screening with adaptive reading depth for unclear cases.

Each decision must include:

- publication identifier
- reviewer
- decision: `include`, `exclude`, or `unclear`
- stage: `title_abstract` or `full_text`
- reason code
- short rationale

## Inclusion Criteria

- Written in English.
- Available as a full research paper.
- Discusses scheduling, orchestration, resource allocation, backend/provider
  selection, queue-aware execution, or workload management.
- Concerns quantum, quantum-classical, hybrid quantum, quantum cloud, or NISQ
  execution contexts.
- Provides enough technical detail for property extraction.

## Exclusion Criteria

- Purely classical scheduling papers with no quantum execution context.
- Papers using quantum algorithms to solve classical scheduling problems, unless
  they also schedule quantum-classical workloads.
- Gate-level compiler scheduling, pulse scheduling, qubit mapping, or hardware
  calibration papers without workload/resource scheduling.
- Secondary or tertiary studies with no primary contribution relevant to the
  research questions.
- Abstracts, tutorials, posters, talks, proposals, demos, and unavailable full
  texts.

## Deduplication

Deduplicate by DOI, arXiv ID, Scopus EID, title, authors, and year. Prefer
formally published versions over preprints when both describe the same work, but
keep links between related records.

## Snowballing

Use the selected database-search publications as the seed set.

- Backward snowballing: inspect references.
- Forward snowballing: inspect citing papers using a documented citation source.

Process snowballing candidates through the same screening and selection
criteria.

## Data Extraction

Extraction is recorded per publication and, where needed, per scheduling
approach. If one paper proposes multiple distinct scheduling approaches, create
multiple extraction records linked to the same publication.

The extraction schema is `06-extraction/extraction-schema.json`.

## Analysis Outputs

Generated artifacts should be placed under `07-analysis/`:

- `derived-datasets/*.json` for plotting and analysis inputs.
- `tables/*.tex` for paper-ready LaTeX tables.
- `figures/*` for generated plots.

The JSON/JSONL inputs remain the source of truth.
