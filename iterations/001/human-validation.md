# Human validation report · iteration 001

| Iteration | Reviewer(s) | Review date | Human decision |
| --- | --- | --- | --- |
| 001 | pending | pending | pending |

Use `revise` to request a new iteration or `succeeded` to approve this frozen pair for final use. [Scopus](scopus.txt) · [arXiv](arxiv.txt) · [Iteration record](record.md) · [Coverage worksheet](coverage.csv)

**Reviewer comments and evidence** — pending.

**Requested changes or reason for approval** — pending. For a revision, identify the query clause, the affected source or paper ID, the evidence and the proposed change.

## Search attempts

Enter a row for each actual attempt, including tests and retries. Give paths relative to the project or this iteration and identify the attempt to use for coverage.

| Source / attempt | Operator and date with UTC offset | Interface, view or format, pagination, page size, sort and cap | Reported / fetched | Complete, capped or partial and stop reason | Raw export, manifest and SHA-256 or hash file |
| --- | --- | --- | --- | --- | --- |
| Scopus / pending | pending | Scopus Search API, JSON. Actual settings pending. | pending / pending | pending | pending |
| arXiv / pending | pending | arXiv API, Atom XML. Actual settings pending. | pending / pending | pending | pending |

**Coverage evidence.** In the worksheet, enter each matched source identifier and any evidence for a missing work. For an apparent miss in a complete harvest, record whether the source indexes a version and how you checked. Flag incomplete retrieval and unresolved matches. [Coverage worksheet](coverage.csv)

## Papers selected and validated

| Sampling detail | Human entry |
| --- | --- |
| Source, attempt, sampling frame and total distinct works | pending |
| Selection method, sample size or rounding, and random seed if used | pending |
| Screening stage for the totals | pending |

The plan proposes 95% coverage of the 20 known works in the deduplicated union (at least 19/20) and a random 5% relevance sample. Record the team's decision on each proposal and the sample denominator. The plan specifies no minimum included / screened proportion. [Study plan](../../plan.md)

| Checkpoint | Team decision and rationale |
| --- | --- |
| 19/20 known works in the union | pending |
| Random 5% relevance sample of the deduplicated union | pending |

| Selected | Screened | Included | Excluded | Unclear | Included / screened |
| --- | --- | --- | --- | --- | --- |
| pending | pending | pending | pending | pending | pending |

List every selected paper below or link the completed screening sheet here. Record `include`, `exclude` or `unclear` at the stated stage. Included, excluded and unclear sum to screened. Review titles and abstracts first and use full text for unclear cases.

| Paper ID and short title | Why selected | Title/abstract or full text | Reviewer | Decision | Reason code and short rationale |
| --- | --- | --- | --- | --- | --- |
| pending | pending | pending | pending | pending | pending |

## Inclusion or exclusion criteria to inspect or add

For each proposal use `proposed`, `accepted`, `deferred` or `rejected`. Add supporting paper IDs and any new eligibility proposal arising from screening. The first three rows capture boundaries identified in the generation prompt.

| Inclusion or exclusion | Inspect or add | Criterion wording and supporting paper ID | Team decision |
| --- | --- | --- | --- |
| Inclusion | Inspect | Quantum-only work that makes an execution-level workload or resource decision. Supporting ID pending. | proposed |
| Inclusion / exclusion | Inspect | Circuits competing for QPU time, including mixed compiler/scheduler work. Distinguish gate-only and mapping-only studies. Supporting ID pending. | proposed |
| Inclusion / exclusion | Inspect | Full research papers proposing a concrete mechanism. Assess available technical detail alongside the protocol's exclusion of proposals. Supporting ID pending. | proposed |
