# Iteration 001 · Quantum workload scheduling

**Status — awaiting team results.** Both query files are frozen for the first human-run search. [Scopus query](scopus.txt) · [arXiv query](arxiv.txt) · [Human validation report](human-validation.md)

| Run details | Entry |
| --- | --- |
| Iteration, parent, editor and freeze time | 001, parent N/A (initial design), Codex lead, 2026-11-25 14:55:04 +01:00 (Europe/Vienna) |
| Prompt and query versions | Generation prompt v0.1. Scopus 001 and arXiv 001. |
| Parent report and findings | N/A for initial design. |
| Next action | The study team runs both files and returns execution details, raw exports and its review of this pair. [Execution instructions](../../README.md#team-instructions-for-running-the-searches) |

## Participants

**Subagents used** — none (0).

| Stage | Actor / parent / run ID | Role and assigned task | Model/version and interface | Settings and tools | Contribution or saved output |
| --- | --- | --- | --- | --- | --- |
| Design, translation, local checks and handoff | Lead / parent N/A / run ID unavailable. Codex thread `01a212f7-6d9c-7c60-a247-1af5470156a4` | Extract design vocabulary, construct the pair and verify the files | GPT-6 family, exact active identifier unavailable. Codex workspace session. | Reasoning effort, temperature, top-p and seed unavailable. Local shell, Python standard library, pdftotext, file editing and official web documentation. | Both frozen strings, term provenance, offline checks and reviewer forms |
| Handoff verification, 2026-11-26 | Lead / parent N/A / same Codex thread / run ID unavailable | Resume the interrupted handoff and check the saved iteration | GPT-6 family, exact active identifier unavailable. Codex workspace session. | Reasoning effort, temperature, top-p and seed unavailable. Local shell and Python standard library. | Rechecked both hashes, the verbatim copies below, Boolean grouping, query-file readers, arXiv request construction and the reviewer worksheet. |

## Inputs used

The hashes identify the bytes used for this draft. Six of the seven match the packaged manifest. The saved pilot CSV contains the four DOIs specified in the prompt. Its checksum differs from the manifest entry `3a60098d2b170308cb521b704fc942ba8f03848f395e74b89d1812c4655d545e`. The iteration contains an exact copy of the supplied bytes. [Packaged manifest](../../INPUTS.sha256) · [Supplied pilot CSV](../../initial_corpus/query-design-v0.1.csv)

| Material and use | SHA-256 |
| --- | --- |
| Generation brief and search interfaces. [Prompt v0.1](../../sms_query_generation_prompt_v0.1.md) | `9138e0929371db3fafb3ef6b05f450c2ccd5477a2a8b91018db76035815406d3` |
| Scope and eligibility. [Protocol](../../study/protocol.md) | `7abb6aed494e0d8398bac2d636e02cc3ecc3578566fc31518f6fac9eb94f62bd` |
| Questions RQ1–RQ7. [RQ table](../../study/research-questions.tex) | `496ebe9b974e397c5921aafe8b816bebd2c37f3177c1169b2a929b70301adeda` |
| Field names, types and options in the seven RQ sheets, columns A–C. [Pre-query codebook v1](../../study/codebook-v1-reference.xlsx) | `6492eb875ecb6b9a15e51f22859cabd15ed1b7262cd9e3ac2685ef5bf9aa5c33` |
| Bibliographic metadata for the four design papers. [Iteration copy](inputs/query-design-v0.1.csv) | `9dfc4c2d21b74918f9f681a65cc6b807d61c88af225cc8aa599908818fc1f552` |
| Proposed coverage and sampling checkpoints. [Study plan](../../plan.md) | `00223446499ef2357323cc28d8954f40c0ac1ed34de07fea452dfbe110f6a79b` |
| Petersen and Gerken, §§2.2.1–2.2.2, on term expansion, Boolean construction and inclusion/exclusion feedback. [Methods paper](../../sota/1-s2.0-S0950584924002167-main.pdf) | `56e76dea51630f553ee7737b5ab48af3d6990340689c53f8839d17c6881e8f34` |

## Generation and revisions

The lead expanded the protocol and codebook vocabulary by reading the four pilot titles, abstracts and author keywords, then translated the result into two Boolean strings. Expansion used those supplied records, without semantic retrieval. External documentation informed the syntax only. The codebook itself draws on pilot work, so the additional 16 papers were withheld from direct term selection but may share vocabulary through the codebook. [Methodology, §2.2.1](https://doi.org/10.1016/j.infsof.2024.107611)

### Pilot contributions

| Pilot paper and DOI | Metadata that informed the search |
| --- | --- |
| *Bridging paradigms* · `10.1016/j.future.2025.107980` | The abstract names resource management, job scheduling and HPC. These supplied an explicit decision phrase and examples of a control action and an execution setting. |
| *Pilot-Quantum* · `10.1109/ccgrid64434.2025.00070` | The title names tasks, workloads and management. The abstract uses both “quantum processing units” and “QPUs”. These support the management phrases and the long and abbreviated hardware names. |
| *CONQURE* · `10.1109/qce65121.2025.10290` | The title uses co-execution. The abstract describes a cloud queue, job submission, workload management and kernel offload. Its keywords include job management. These offer several ways to describe control of a shared device. |
| *Orchestrating Quantum-HPC Workflows with Distributed Quantum Circuit Cutting* · `10.1145/3731599.3767547` | The title supplies the verb “orchestrating” and pairs it with workflows. Circuits and QPUs also appear in the metadata. This supports action-plus-object matching while keeping circuit cutting available for RQ7 extraction. |

### Concepts and Boolean expression

`[quantum context] AND ([decision phrase] OR ([control action] AND [execution object or setting]) OR ([decision verb] AND [resource target]))`

Each bracket contains alternatives joined by OR. Different concepts may occur in different searched fields of the same record. The model-suggested extensions below are candidates for reviewer verification.

| Concept | Candidate terms and provenance | Role and retrieval trade-off |
| --- | --- | --- |
| Quantum context | `quantum` from the brief and pilots, `QPU` and `QPUs` from pilot metadata, `NISQ` from the protocol. | Required on every path. Allows hybrid and quantum-only systems. A record using only a platform name or the ambiguous acronym QC can be missed. |
| Decision phrase | Resource allocation and execution planning from the protocol. Task, workload, job and resource management and job submission from the pilots. Placement and admission from RQ2. Model extensions include resource provisioning or reservation, workflow management, execution plan, load balancing, admission control and object-specific placement and device/processor selection phrases. | A phrase can supply the decision in a short title without a separate workload term. Quantum-network resource allocation and circuit placement can also match and require screening. An intervening modifier can break a phrase. |
| Control action | Scheduling, orchestration, queueing, co-execution and offload from the pilots and brief. RQ2 includes batching and co-scheduling. Model extensions include dispatch, multiprogramming and time sharing, including historical spellings. | Paired with an execution cue to catch descriptions such as a cloud queue or an orchestrated workflow. A paper describing scheduling only as an unspecified service can miss this path. |
| Execution object or setting | RQ2 `schedulable_object` (single-select) includes jobs, tasks, circuits, workflows and QPU time slots. The pilots supply workload, processor, cloud and HPC terminology. The RQ table and protocol supply runtime and backend terminology. | Required only for the control-action path. Circuits preserve cases that share a processor and can also retrieve gate scheduling. A sparse record with an unfamiliar object name may miss this path. |
| Decision verb and resource target | Backend/provider selection and resource allocation from the protocol, QPU from the pilots. Model expansions include choose, choice and assign, with inflections and back-end spellings. | Both a verb and a target must occur on this path. It accepts wording such as “assign circuits to QPUs.” A different resource name or a choice described only in the full text can escape it. Two terms referring to different decisions in the same abstract can also match. |

RQ1's computing settings can appear anywhere in the map. RQ2's multi-select `decision_type` and RQ3's queue-wait and backend-compatibility options provided search vocabulary. RQ4 method and integration classes, RQ5 evaluation and baseline fields, RQ6 free-text limitations, and RQ7 algorithm, topology and benefit fields guide extraction. Requiring a particular method, measured benefit or baseline in metadata would omit otherwise eligible systems whose evidence appears in the full text.

### Scope for reviewer assessment

| Criterion or boundary | Disposition in this pair | Reviewer assessment |
| --- | --- | --- |
| RQ1 names quantum workloads and the protocol emphasizes hybrid execution | Hybrid terminology is optional. | Retain quantum-only candidates when a system makes a workload or resource decision. Flag borderline cases. |
| RQ2 includes circuits | Circuit is an execution object. Compiler, pulse, mapping and calibration words can coexist with a match. | Distinguish circuits competing for QPU time from work confined to gates, pulses, qubit mapping or calibration. |
| The protocol excludes proposals and RQ5 covers conceptual work | A venue, implementation, experiment or baseline is optional in the query. | Inspect full research papers that propose a concrete mechanism for extractable technical detail. Record the disposition of ambiguous proposals. |
| Quantum methods can solve a classical scheduling problem | Both strings use positive clauses. Terms such as job scheduling can still match this literature. | Identify what actually executes. Exclude purely classical work and quantum solutions to classical schedules unless they also schedule quantum–classical workloads. |

The search spans all dates, subjects, categories, publication types and citation counts. At screening, apply the English-language, full-paper, relevant primary-contribution and technical-detail rules, including the protocol's exclusions for short formats, tutorials, demos and unavailable full texts. Additional eligibility rules proposed in this iteration — none.

### Frozen Scopus query · 001

Supply the unencoded file as `query` to the Scopus Search API at `https://api.elsevier.com/content/search/scopus`. Each `TITLE-ABS-KEY` block searches title, abstract and keywords, including author and indexed terms. An indexed term can therefore supply a concept absent from the authors’ title and abstract. Straight double quotes group loose phrases, right truncation covers families such as `orchestrat*`, and ordinary nouns use Scopus plural handling. [Scopus Search API](https://dev.elsevier.com/documentation/ScopusSearchAPI.wadl) · [Field and phrase rules](https://www.elsevier.support/scopus/answer/how-can-i-best-use-the-advanced-search)

The file's SHA-256, including its final line feed, is `5546bcbed2af71d18fbc18ad71f102d1dcb311b5c4097a9cba7203d4c6900b11`. [Scopus query file](scopus.txt)

```text
TITLE-ABS-KEY(quantum OR QPU OR QPUs OR NISQ) AND (TITLE-ABS-KEY("quantum scheduling" OR "resource scheduling" OR "resource allocation" OR "resource management" OR "resource reservation" OR "resource provisioning" OR "workload management" OR "workflow management" OR "task management" OR "job management" OR "job submission" OR "execution planning" OR "execution plan" OR "admission control" OR "load balancing" OR "job placement" OR "task placement" OR "workload placement" OR "circuit placement" OR "device selection" OR "processor selection") OR (TITLE-ABS-KEY(schedul* OR coschedul* OR orchestrat* OR queu* OR dispatch* OR offload* OR batching OR multiprogramming OR "multi programming" OR timesharing OR "time sharing" OR coexecution OR "co execution") AND TITLE-ABS-KEY(job OR task OR workload OR workflow OR circuit OR backend OR "back end" OR QPU OR QPUs OR "quantum processor" OR "quantum processing unit" OR "quantum computer" OR runtime OR HPC OR cloud)) OR (TITLE-ABS-KEY(select OR selects OR selecting OR selected OR selection OR choose OR chooses OR choosing OR chosen OR choice OR assign* OR allocat*) AND TITLE-ABS-KEY(backend OR "back end" OR provider OR QPU OR QPUs)))
```

### Frozen arXiv query · 001

Supply the unencoded file as `search_query` to `https://export.arxiv.org/api/query`. Each word or quoted phrase is separately prefixed for title (`ti:`) and abstract (`abs:`). Parentheses preserve matches that span those fields. The query spells out inflections, including `orchestrating`, both `queueing` and `queuing`, and hyphenated and joined forms such as `co-scheduling` and `coscheduling`. Rare forms covered by a Scopus stem can still be missed here. All arXiv categories are eligible. A work needs an arXiv submission with matching title or abstract wording to enter from this source. [arXiv API manual, §§3.3 and 5.1](https://info.arxiv.org/help/api/user-manual.html#51-details-of-query-construction)

The file's SHA-256, including its final line feed, is `ceab74057b35ef01abbff5a7cb5dda4bc0087f08a3c0fd9c2daaa757084dc3aa`. [arXiv query file](arxiv.txt)

```text
(ti:quantum OR abs:quantum OR ti:QPU OR abs:QPU OR ti:QPUs OR abs:QPUs OR ti:NISQ OR abs:NISQ) AND ((ti:"quantum scheduling" OR abs:"quantum scheduling" OR ti:"resource scheduling" OR abs:"resource scheduling" OR ti:"resource allocation" OR abs:"resource allocation" OR ti:"resource management" OR abs:"resource management" OR ti:"resource reservation" OR abs:"resource reservation" OR ti:"resource provisioning" OR abs:"resource provisioning" OR ti:"workload management" OR abs:"workload management" OR ti:"workflow management" OR abs:"workflow management" OR ti:"task management" OR abs:"task management" OR ti:"job management" OR abs:"job management" OR ti:"job submission" OR abs:"job submission" OR ti:"execution planning" OR abs:"execution planning" OR ti:"execution plan" OR abs:"execution plan" OR ti:"execution plans" OR abs:"execution plans" OR ti:"admission control" OR abs:"admission control" OR ti:"load balancing" OR abs:"load balancing" OR ti:"job placement" OR abs:"job placement" OR ti:"task placement" OR abs:"task placement" OR ti:"workload placement" OR abs:"workload placement" OR ti:"circuit placement" OR abs:"circuit placement" OR ti:"device selection" OR abs:"device selection" OR ti:"processor selection" OR abs:"processor selection") OR ((ti:schedule OR abs:schedule OR ti:schedules OR abs:schedules OR ti:scheduled OR abs:scheduled OR ti:scheduling OR abs:scheduling OR ti:scheduler OR abs:scheduler OR ti:schedulers OR abs:schedulers OR ti:"co-scheduling" OR abs:"co-scheduling" OR ti:coscheduling OR abs:coscheduling OR ti:orchestrate OR abs:orchestrate OR ti:orchestrates OR abs:orchestrates OR ti:orchestrated OR abs:orchestrated OR ti:orchestrating OR abs:orchestrating OR ti:orchestration OR abs:orchestration OR ti:orchestrator OR abs:orchestrator OR ti:orchestrators OR abs:orchestrators OR ti:queue OR abs:queue OR ti:queues OR abs:queues OR ti:queued OR abs:queued OR ti:queuing OR abs:queuing OR ti:queueing OR abs:queueing OR ti:dispatch OR abs:dispatch OR ti:dispatching OR abs:dispatching OR ti:dispatches OR abs:dispatches OR ti:dispatcher OR abs:dispatcher OR ti:dispatchers OR abs:dispatchers OR ti:dispatched OR abs:dispatched OR ti:offload OR abs:offload OR ti:offloading OR abs:offloading OR ti:offloaded OR abs:offloaded OR ti:offloads OR abs:offloads OR ti:batching OR abs:batching OR ti:multiprogramming OR abs:multiprogramming OR ti:"multi-programming" OR abs:"multi-programming" OR ti:timesharing OR abs:timesharing OR ti:"time sharing" OR abs:"time sharing" OR ti:"time-sharing" OR abs:"time-sharing" OR ti:coexecution OR abs:coexecution OR ti:"co-execution" OR abs:"co-execution" OR ti:"co execution" OR abs:"co execution") AND (ti:job OR abs:job OR ti:jobs OR abs:jobs OR ti:task OR abs:task OR ti:tasks OR abs:tasks OR ti:workload OR abs:workload OR ti:workloads OR abs:workloads OR ti:workflow OR abs:workflow OR ti:workflows OR abs:workflows OR ti:circuit OR abs:circuit OR ti:circuits OR abs:circuits OR ti:backend OR abs:backend OR ti:backends OR abs:backends OR ti:"back-end" OR abs:"back-end" OR ti:"back-ends" OR abs:"back-ends" OR ti:"back end" OR abs:"back end" OR ti:"back ends" OR abs:"back ends" OR ti:QPU OR abs:QPU OR ti:QPUs OR abs:QPUs OR ti:"quantum processor" OR abs:"quantum processor" OR ti:"quantum processors" OR abs:"quantum processors" OR ti:"quantum processing unit" OR abs:"quantum processing unit" OR ti:"quantum processing units" OR abs:"quantum processing units" OR ti:"quantum computer" OR abs:"quantum computer" OR ti:"quantum computers" OR abs:"quantum computers" OR ti:runtime OR abs:runtime OR ti:HPC OR abs:HPC OR ti:cloud OR abs:cloud)) OR ((ti:select OR abs:select OR ti:selects OR abs:selects OR ti:selecting OR abs:selecting OR ti:selected OR abs:selected OR ti:selection OR abs:selection OR ti:choose OR abs:choose OR ti:chooses OR abs:chooses OR ti:choosing OR abs:choosing OR ti:chosen OR abs:chosen OR ti:choice OR abs:choice OR ti:assign OR abs:assign OR ti:assigns OR abs:assigns OR ti:assigning OR abs:assigning OR ti:assigned OR abs:assigned OR ti:assignment OR abs:assignment OR ti:assignments OR abs:assignments OR ti:allocate OR abs:allocate OR ti:allocates OR abs:allocates OR ti:allocating OR abs:allocating OR ti:allocated OR abs:allocated OR ti:allocation OR abs:allocation OR ti:allocations OR abs:allocations) AND (ti:backend OR abs:backend OR ti:backends OR abs:backends OR ti:"back-end" OR abs:"back-end" OR ti:"back-ends" OR abs:"back-ends" OR ti:"back end" OR abs:"back end" OR ti:"back ends" OR abs:"back ends" OR ti:provider OR abs:provider OR ti:providers OR abs:providers OR ti:QPU OR abs:QPU OR ti:QPUs OR abs:QPUs)))
```

### Local checks and limits of verification

Both bundled query-file readers preserved the strings. A local check recovered the same Boolean grouping from each file, verified title/abstract pairing for every arXiv term and exercised seven synthetic text cases per source. These checks included a cross-field match and a classical scheduling application expected to reach screening. With default arXiv paging parameters, the bundled request builder preserved the whole string in a 5,585-byte form-encoded POST body. Server acceptance of the full expressions, phrase and punctuation matching, Scopus stem expansion and all retrieval measurements await the team's runs. [Scopus harvester](../../scripts/harvest_scopus.py) · [arXiv harvester](../../scripts/harvest_arxiv.py) · [arXiv API transport](https://info.arxiv.org/help/api/user-manual.html#31-calling-the-api)

## Team execution and validation

Use a separate directory per attempt, starting with `results/attempt-01/` under this iteration. Return the raw JSON or Atom pages and source manifests. Record the actual response view, page size, pagination or sort, cap, stop reason, totals, export paths and hashes for each attempt. Both harvesters default to 1,000 records. For a full retrieval, `--max-results 0` requests all available pages. [Execution and local processing instructions](../../README.md#team-instructions-for-running-the-searches)

| Source / attempt | Operator, date, interface and settings | Reported / fetched | Complete, capped or partial | Manifest, export format and hash file |
| --- | --- | --- | --- | --- |
| Scopus / pending | Operator and date pending. Scopus Search API. Actual view, page size, pagination, sort and cap pending. | pending / pending | pending | JSON expected. Manifest, raw files and hashes pending. |
| arXiv / pending | Operator and date pending. arXiv API. Actual paging, sort and cap pending. | pending / pending | pending | Atom XML expected. Manifest, raw files and hashes pending. |

Scopus returns publication metadata and identifiers, including DOI and EID where available. The response view and access determine the abstract, keywords and other fields a reviewer receives. arXiv returns a preprint ID, title, summary, authors, submission and update dates, categories and links, with DOI or journal reference when supplied. Keep arXiv submission and publication dates distinct when matching versions. [Scopus response views](https://dev.elsevier.com/documentation/ScopusSearchAPI.wadl) · [arXiv Atom fields](https://info.arxiv.org/help/api/user-manual.html#52-details-of-atom-results-returned)

### Coverage of known works

| Validation group | Scopus | arXiv | Deduplicated union |
| --- | --- | --- | --- |
| Four records in the design CSV | pending / 4 | pending / 4 | pending / 4 |
| Additional records reserved for validation | pending / 16 | pending / 16 | pending / 16 |
| All known works | pending / 20 | pending / 20 | pending / 20 |

The reviewer worksheet was copied after the freeze. Assign groups by membership in the four-paper design CSV. On receipt of exports, match DOI, arXiv ID and Scopus EID, then use title, authors and year to resolve uncertain matches. Link preprints and publications, prefer the published record, and count each work once per source and once in the union. Union, deduplication decisions and attempt hashes are pending. [Coverage worksheet](coverage.csv)

For each missing work, record its ID, source and evidence. An early cap or other partial retrieval receives the label `incomplete harvest` for an absent work. For a completed harvest, reviewers check indexing by ID or title and classify the absence as a verified indexing gap, an indexed work missed by the query or an unresolved case. Record the first iteration that uses a disclosed validation paper for tuning. Misses, causes and first use are pending.

### Relevance and decision

The proposed checkpoint is at least 19/20 known works in the union (95%) and a random 5% relevance sample from the deduplicated union. Adoption is pending. The plan gives no minimum inclusion proportion. Record the sampling frame and size, selection method, random seed if used, sample size and screening stage. Report included / screened alongside excluded and unclear counts. Screen title and abstract first, then consult full text for unclear cases. Record the paper ID, reviewer, reason code and evidence for each disposition. [Human validation report](human-validation.md) · [Methodology, §2.2.2](https://doi.org/10.1016/j.infsof.2024.107611)

**Human outcome — pending.** The report will identify the reviewer, accepted criteria, included / screened and the decision to revise or approve this pair. A query edit begins a new iteration linked to the finding that motivated it. [Iteration ledger](../../ITERATIONS.md#iteration-summary)
