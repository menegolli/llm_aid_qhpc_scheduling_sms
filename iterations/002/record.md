# Iteration 002 · Quantum workload scheduling

**Status — awaiting team results.** The team can run the two frozen queries and return the raw exports for this iteration. [Scopus](scopus.txt) · [arXiv](arxiv.txt) · [Run instructions](#team-execution-and-validation) · [Human report](human-validation.md)

| Run details | Entry |
| --- | --- |
| Iteration, parent, editor and freeze time | 002 · parent N/A · Codex lead · 2026-11-26T12:58:07+01:00 (Europe/Vienna) |
| Prompt and query versions | Generation prompt v0.1, Scopus 002, arXiv 002. |
| Generation request | Fresh initial design in the existing Codex conversation. The number identifies the next available folder. Parent report and reviewer findings are N/A. |
| Next decision | Human execution and validation. The team's report determines revision or approval. |

## Participants

**Subagents used** — none (0).

| Stage | Actor / parent / run ID | Role and assigned task | Model/version and interface | Settings and tools | Contribution or saved output |
| --- | --- | --- | --- | --- | --- |
| Design, translation, freeze and local verification | Lead · parent N/A · run ID unavailable · thread `01a212f7-6d9c-7c60-a247-1af5470156a4` | Derive vocabulary from the designated inputs and prepare the two searches | Codex workspace session, GPT-6 family. Exact active model identifier unavailable. | Reasoning effort, temperature, top-p and seed unavailable. Local shell, Python, pdftotext, file editing and static API documentation. | Two query files, source-to-term rationale, offline checks, validation forms and ledger entry. |

## Design inputs

| Input used | SHA-256 |
| --- | --- |
| Study brief and generation instructions. [Prompt v0.1](../../sms_query_generation_prompt_v0.1.md) | `9138e0929371db3fafb3ef6b05f450c2ccd5477a2a8b91018db76035815406d3` |
| Eligibility and screening rules. [Protocol](../../study/protocol.md) | `7abb6aed494e0d8398bac2d636e02cc3ecc3578566fc31518f6fac9eb94f62bd` |
| Seven candidate questions. [RQ table](../../study/research-questions.tex) | `496ebe9b974e397c5921aafe8b816bebd2c37f3177c1169b2a929b70301adeda` |
| Field, Type and Option on each of the seven RQ sheets. [Pre-query codebook v1](../../study/codebook-v1-reference.xlsx) | `6492eb875ecb6b9a15e51f22859cabd15ed1b7262cd9e3ac2685ef5bf9aa5c33` |
| Titles, abstracts and author keywords of the four designated pilot papers. [Snapshot used](inputs/query-design-v0.1.csv) | `9dfc4c2d21b74918f9f681a65cc6b807d61c88af225cc8aa599908818fc1f552` |
| Validation checkpoints proposed for discussion. [Study plan](../../plan.md) | `00223446499ef2357323cc28d8954f40c0ac1ed34de07fea452dfbe110f6a79b` |
| Petersen and Gerken, §§2.2.1–2.2.2. [Methodology paper](../../sota/1-s2.0-S0950584924002167-main.pdf) | `56e76dea51630f553ee7737b5ab48af3d6990340689c53f8839d17c6881e8f34` |

The manifest lists `3a60098d2b170308cb521b704fc942ba8f03848f395e74b89d1812c4655d545e` for the pilot CSV. The iteration snapshot preserves the supplied bytes, which contain the four designated DOIs. The six other design hashes match the manifest. [Supplied CSV](../../initial_corpus/query-design-v0.1.csv) · [Manifest](../../INPUTS.sha256)

## Generation and revisions

Following Petersen and Gerken §2.2.1, the lead extracted terms from the questions and protocol, expanded them against the four pilot records and organized them into Boolean alternatives. Expansion was a local reading of the supplied metadata. Static API documentation informed the translation. The codebook draws on pilot work, so even the 16 papers withheld from direct term selection can share pilot-derived vocabulary. [Methodology](https://doi.org/10.1016/j.infsof.2024.107611)

### Contributions of the four design papers

| Paper and DOI | What its searchable metadata contributed |
| --- | --- |
| *Bridging paradigms* · `10.1016/j.future.2025.107980` | Its abstract names job scheduling and resource management. Its title demonstrates the HPC-first ordering in “HPC-Quantum.” |
| *Pilot-Quantum* · `10.1109/ccgrid64434.2025.00070` | “Resource, Workload and Task Management” in the title motivates matching a management term to any of several objects. The abstract supplies middleware, quantum processing units and QPUs. |
| *CONQURE* · `10.1109/qce65121.2025.10290` | The title supplies co-execution. The abstract describes a cloud queue, job submission and offloading quantum kernels. These are routes to a candidate even when a title names only the system. |
| *Orchestrating Quantum-HPC Workflows with Distributed Quantum Circuit Cutting* · `10.1145/3731599.3767547` | The title supplies “orchestrating,” workflow and the quantum-first HPC compound. The abstract supplies distributed execution, circuits and subcircuits. |

### Concepts and Boolean expression

`([QPU/NISQ or hybrid/HPC expression] OR [quantum AND computing or work term]) AND ([named control mechanism] OR [action on work or a resource] OR [choice of execution destination])`

Alternatives within each bracket are joined by OR. The last two brackets each pair an action with its object. For example, “we allocated two QPUs” describes a resource decision without using the word “scheduling.”

| Concept | Candidate terms, provenance and proposed expansions | Role and possible loss |
| --- | --- | --- |
| Quantum execution context | QPU(s), NISQ, quantum–classical and Quantum-HPC from the protocol and pilots. Quantum can also co-occur with computing, processor, device, circuit, program, job, cloud, middleware and related terms. The model proposes service and reverse-order compounds as additional forms. | Mandatory. A title can identify a QPU while the abstract describes its scheduler. A system identified solely by a vendor name, or solely as QC, may be missed. |
| Named control mechanism | Scheduling, orchestration, queueing, co-execution and job submission from the brief and pilots. RQ2 and RQ4 supply co-scheduling and admission. The model proposes admission control, load balancing, resource brokering, time sharing and multiprogramming as additional or older terminology. | Any one can satisfy the decision requirement. The scheduling family also retrieves annealing schedules and gate schedules that reviewers may exclude. |
| Action on work or a resource | RQ2 `schedulable_object` (single-select) and `decision_type` (multi-select) supply circuits, jobs, tasks, workflows, time slots, placement and batching. The pilots add management, workloads, kernel offload and distributed execution of subcircuits. Allocation comes from the protocol. Dispatch, reservation and co-allocation are model expansions. | Pairs an object with an action. It admits “manage quantum workloads” and “allocation of QPU time.” Longer descriptions or a decision expressed only in a figure can be missed. |
| Choice of execution destination | Backend/provider selection comes from the protocol. RQ3 includes backend compatibility. The pilots supply processor/device terminology. The model adds choose, assign and rank, including verbal forms. | Pairs a choice with a backend, provider, QPU, quantum device, computer or processor. “Select a backend” can qualify. A paper that simply names the winning machine and an objective may lack an explicit choice term. |

RQ1 publication metadata and computing settings guide mapping. The query admits settings beyond cloud and HPC. RQ3 constraints and objectives, RQ4 method and integration classes, RQ5 evaluation and baseline fields, RQ6 limitations and RQ7 algorithm structure and benefit guide extraction. A baseline or latency gain may first appear in the evaluation section. Making either term mandatory would lose eligible studies.

| Criterion or proposal | Disposition for this draft | Implication for screening or review |
| --- | --- | --- |
| Quantum-only workloads and circuit-level scheduling | Retain quantum-only decisions and mixed cases, such as several circuits competing for processor time. | Identify what the system schedules. Apply the protocol's gate-, pulse-, mapping- and calibration-only exclusions when the work has no workload or resource decision. |
| Quantum algorithms applied to classical scheduling | Keep scheduling terminology searchable. | Exclude purely classical scheduling and quantum solutions to classical scheduling unless the paper also schedules quantum–classical workloads. |
| Conceptual proposals | Retrieve full research papers proposing a concrete mechanism. | Reviewers assess the overlap between the proposal exclusion and RQ5, particularly whether the paper supplies extractable technical detail. |
| Proposed search restrictions | Pair generic object and action terms within Scopus's `W/4` window or within one arXiv title or abstract. | Scopus can miss longer paraphrases. Both can miss a pair split across fields when the paper lacks another decision term. Reviewers can flag these cases. |

The searches span all years, publication types, citation counts, subjects and arXiv categories. Reviewers apply the English-language, full-paper, relevant primary-contribution and technical-detail criteria at screening, including the protocol's exclusions for secondary-only studies, short formats, tutorials, talks, proposals, demos and unavailable full texts. The proposed vocabulary and word-distance choices affect retrieval. The eligibility rules come from the study protocol.

### Scopus · query version 002

Use `query` at `https://api.elsevier.com/content/search/scopus`. Every block searches title, abstract and keywords through `TITLE-ABS-KEY`. Author and indexed keywords can contribute evidence missing from the title and abstract. Double quotes mark loose phrases, terminal asterisks expand word endings, and `W/4` pairs alternatives in either order. The query file's SHA-256 is `e72b6098c7eb7c8f9eec9bc04bd840aeb6e1dd5d767b2629ac570627b26a25a1`. [Query file](scopus.txt) · [Scopus API](https://dev.elsevier.com/documentation/ScopusSearchAPI.wadl) · [Scopus syntax](https://dev.elsevier.com/sc_search_tips.html)

```text
(TITLE-ABS-KEY(QPU OR QPUs OR NISQ OR "quantum classical" OR "classical quantum" OR "quantum HPC" OR "HPC quantum") OR (TITLE-ABS-KEY(quantum) AND TITLE-ABS-KEY(computer OR computing OR computation OR processor OR accelerator OR hardware OR device OR circuit OR program OR workload OR workflow OR job OR task OR backend OR "back end" OR provider OR middleware OR runtime OR cloud OR HPC OR service))) AND (TITLE-ABS-KEY(schedul* OR coschedul* OR orchestrat* OR queu* OR "execution plan*" OR "job submission" OR "admission control" OR "load balanc*" OR "co execution" OR coexecution OR multiprogramm* OR "multi programming" OR "time sharing" OR timesharing OR "resource broker*") OR TITLE-ABS-KEY((job OR task OR workload OR workflow OR circuit OR resource OR program OR QPU OR QPUs OR "quantum processor" OR "time slot" OR timeslot OR subcircuit OR kernel) W/4 (manag* OR allocat* OR coallocat* OR "co allocation" OR reservat* OR reserve OR reserved OR reserving OR dispatch* OR batch* OR placement OR offload* OR "distributed execution")) OR TITLE-ABS-KEY((backend OR "back end" OR provider OR QPU OR QPUs OR "quantum processor" OR "quantum processing unit" OR "quantum device" OR "quantum computer") W/4 (select OR selects OR selecting OR selected OR selection OR choos* OR choice OR chosen OR assign* OR rank*)))
```

### arXiv · query version 002

Use `search_query` at `https://export.arxiv.org/api/query`. Each word and quoted phrase has a title (`ti:`) or abstract (`abs:`) prefix. The quantum context and decision can occur in different fields. For each action–object pair the query requires both terms in the title or both in the abstract. This translation allows wider word separation than Scopus, so terms in unrelated sentences can match. The string enumerates common inflections, both `queueing` and `queuing`, and hyphenated forms. An arXiv hit requires a matching submission. The file's SHA-256 is `ecb12ebd2d9c8747a9737e8efc75728bec67d804e572d1fdc7b32737e138b016`. [Query file](arxiv.txt) · [arXiv API manual, §5.1](https://info.arxiv.org/help/api/user-manual.html#51-details-of-query-construction)

```text
((ti:QPU OR abs:QPU OR ti:QPUs OR abs:QPUs OR ti:NISQ OR abs:NISQ OR ti:"quantum classical" OR abs:"quantum classical" OR ti:"quantum-classical" OR abs:"quantum-classical" OR ti:"classical quantum" OR abs:"classical quantum" OR ti:"classical-quantum" OR abs:"classical-quantum" OR ti:"quantum HPC" OR abs:"quantum HPC" OR ti:"quantum-HPC" OR abs:"quantum-HPC" OR ti:"HPC quantum" OR abs:"HPC quantum" OR ti:"HPC-quantum" OR abs:"HPC-quantum") OR ((ti:quantum OR abs:quantum) AND (ti:computer OR abs:computer OR ti:computers OR abs:computers OR ti:computing OR abs:computing OR ti:computation OR abs:computation OR ti:processor OR abs:processor OR ti:processors OR abs:processors OR ti:accelerator OR abs:accelerator OR ti:accelerators OR abs:accelerators OR ti:hardware OR abs:hardware OR ti:device OR abs:device OR ti:devices OR abs:devices OR ti:circuit OR abs:circuit OR ti:circuits OR abs:circuits OR ti:program OR abs:program OR ti:programs OR abs:programs OR ti:workload OR abs:workload OR ti:workloads OR abs:workloads OR ti:workflow OR abs:workflow OR ti:workflows OR abs:workflows OR ti:job OR abs:job OR ti:jobs OR abs:jobs OR ti:task OR abs:task OR ti:tasks OR abs:tasks OR ti:backend OR abs:backend OR ti:backends OR abs:backends OR ti:"back end" OR abs:"back end" OR ti:"back-end" OR abs:"back-end" OR ti:provider OR abs:provider OR ti:providers OR abs:providers OR ti:middleware OR abs:middleware OR ti:runtime OR abs:runtime OR ti:cloud OR abs:cloud OR ti:HPC OR abs:HPC OR ti:service OR abs:service OR ti:services OR abs:services))) AND ((ti:schedule OR abs:schedule OR ti:schedules OR abs:schedules OR ti:scheduled OR abs:scheduled OR ti:scheduling OR abs:scheduling OR ti:scheduler OR abs:scheduler OR ti:schedulers OR abs:schedulers OR ti:"co-scheduling" OR abs:"co-scheduling" OR ti:coscheduling OR abs:coscheduling OR ti:orchestrate OR abs:orchestrate OR ti:orchestrates OR abs:orchestrates OR ti:orchestrated OR abs:orchestrated OR ti:orchestrating OR abs:orchestrating OR ti:orchestration OR abs:orchestration OR ti:orchestrator OR abs:orchestrator OR ti:orchestrators OR abs:orchestrators OR ti:queue OR abs:queue OR ti:queues OR abs:queues OR ti:queued OR abs:queued OR ti:queuing OR abs:queuing OR ti:queueing OR abs:queueing OR ti:"execution plan" OR abs:"execution plan" OR ti:"execution plans" OR abs:"execution plans" OR ti:"execution planning" OR abs:"execution planning" OR ti:"job submission" OR abs:"job submission" OR ti:"job submissions" OR abs:"job submissions" OR ti:"admission control" OR abs:"admission control" OR ti:"load balancing" OR abs:"load balancing" OR ti:"co execution" OR abs:"co execution" OR ti:"co-execution" OR abs:"co-execution" OR ti:coexecution OR abs:coexecution OR ti:multiprogramming OR abs:multiprogramming OR ti:"multi-programming" OR abs:"multi-programming" OR ti:"time sharing" OR abs:"time sharing" OR ti:"time-sharing" OR abs:"time-sharing" OR ti:timesharing OR abs:timesharing OR ti:"resource broker" OR abs:"resource broker" OR ti:"resource brokers" OR abs:"resource brokers" OR ti:"resource brokering" OR abs:"resource brokering" OR ti:"resource brokerage" OR abs:"resource brokerage") OR (((ti:job OR ti:jobs OR ti:task OR ti:tasks OR ti:workload OR ti:workloads OR ti:workflow OR ti:workflows OR ti:circuit OR ti:circuits OR ti:resource OR ti:resources OR ti:program OR ti:programs OR ti:QPU OR ti:QPUs OR ti:"quantum processor" OR ti:"quantum processors" OR ti:"time slot" OR ti:"time slots" OR ti:timeslot OR ti:timeslots OR ti:subcircuit OR ti:subcircuits OR ti:kernel OR ti:kernels) AND (ti:manage OR ti:manages OR ti:managed OR ti:managing OR ti:management OR ti:manager OR ti:allocate OR ti:allocates OR ti:allocated OR ti:allocating OR ti:allocation OR ti:allocator OR ti:coallocation OR ti:"co-allocation" OR ti:reservation OR ti:reservations OR ti:reserve OR ti:reserved OR ti:reserving OR ti:dispatch OR ti:dispatched OR ti:dispatching OR ti:dispatcher OR ti:batch OR ti:batches OR ti:batched OR ti:batching OR ti:placement OR ti:offload OR ti:offloaded OR ti:offloading OR ti:"distributed execution")) OR ((abs:job OR abs:jobs OR abs:task OR abs:tasks OR abs:workload OR abs:workloads OR abs:workflow OR abs:workflows OR abs:circuit OR abs:circuits OR abs:resource OR abs:resources OR abs:program OR abs:programs OR abs:QPU OR abs:QPUs OR abs:"quantum processor" OR abs:"quantum processors" OR abs:"time slot" OR abs:"time slots" OR abs:timeslot OR abs:timeslots OR abs:subcircuit OR abs:subcircuits OR abs:kernel OR abs:kernels) AND (abs:manage OR abs:manages OR abs:managed OR abs:managing OR abs:management OR abs:manager OR abs:allocate OR abs:allocates OR abs:allocated OR abs:allocating OR abs:allocation OR abs:allocator OR abs:coallocation OR abs:"co-allocation" OR abs:reservation OR abs:reservations OR abs:reserve OR abs:reserved OR abs:reserving OR abs:dispatch OR abs:dispatched OR abs:dispatching OR abs:dispatcher OR abs:batch OR abs:batches OR abs:batched OR abs:batching OR abs:placement OR abs:offload OR abs:offloaded OR abs:offloading OR abs:"distributed execution"))) OR (((ti:backend OR ti:backends OR ti:"back end" OR ti:"back ends" OR ti:"back-end" OR ti:"back-ends" OR ti:provider OR ti:providers OR ti:QPU OR ti:QPUs OR ti:"quantum processor" OR ti:"quantum processors" OR ti:"quantum processing unit" OR ti:"quantum processing units" OR ti:"quantum device" OR ti:"quantum devices" OR ti:"quantum computer" OR ti:"quantum computers") AND (ti:select OR ti:selects OR ti:selected OR ti:selecting OR ti:selection OR ti:choose OR ti:chooses OR ti:choosing OR ti:choice OR ti:chosen OR ti:assign OR ti:assigns OR ti:assigned OR ti:assigning OR ti:assignment OR ti:rank OR ti:ranks OR ti:ranked OR ti:ranking)) OR ((abs:backend OR abs:backends OR abs:"back end" OR abs:"back ends" OR abs:"back-end" OR abs:"back-ends" OR abs:provider OR abs:providers OR abs:QPU OR abs:QPUs OR abs:"quantum processor" OR abs:"quantum processors" OR abs:"quantum processing unit" OR abs:"quantum processing units" OR abs:"quantum device" OR abs:"quantum devices" OR abs:"quantum computer" OR abs:"quantum computers") AND (abs:select OR abs:selects OR abs:selected OR abs:selecting OR abs:selection OR abs:choose OR abs:chooses OR abs:choosing OR abs:choice OR abs:chosen OR abs:assign OR abs:assigns OR abs:assigned OR abs:assigning OR abs:assignment OR abs:rank OR abs:ranks OR abs:ranked OR abs:ranking))))
```

### Local verification

Both file hashes include the final line feed. The bundled readers recovered both strings verbatim. Local checks verified the Boolean groupings, paired title/abstract variants and eight synthetic cases per source, including a decision split across fields and a long-distance match. The arXiv harvester built a form-encoded POST locally and the decoded parameter matched the frozen query. Live parser acceptance, indexing, stemming, punctuation handling and result counts await human execution.

## Team execution and validation

From the project root, the following commands request all available pages for attempt 01. The Scopus example assumes access to the COMPLETE view. Record the view actually available, paging mode, page size, sort, cap and stop reason. Both collectors also support a capped harvest and default to 1,000 records. Give each attempt its own results directory. [Repository execution guide](../../README.md#team-instructions-for-running-the-searches)

```sh
python3 scripts/harvest_scopus.py --query-file iterations/002/scopus.txt --out-dir iterations/002/results/attempt-01/scopus/raw --view COMPLETE --count 25 --pagination cursor --max-results 0
python3 scripts/harvest_arxiv.py --query-file iterations/002/arxiv.txt --out-dir iterations/002/results/attempt-01/arxiv/raw --page-size 100 --sort-by submittedDate --sort-order ascending --max-results 0
```

| Source / attempt | Operator, date, interface and actual settings | Reported / fetched | Completion or cap | Raw export, manifest and hash file |
| --- | --- | --- | --- | --- |
| Scopus / pending | Scopus Search API. Operator, date and actual settings pending. | pending / pending | pending | JSON expected. Files and hashes pending. |
| arXiv / pending | arXiv API. Operator, date and actual settings pending. | pending / pending | pending | Atom XML expected. Files and hashes pending. |

Scopus provides published-record identifiers, venue, document type and citation data. Access and response view affect the returned abstract and author keywords. arXiv supplies its submission ID, title, abstract, authors, categories and submission/update dates, with DOI or journal reference where available. Publication and first submission years can differ for the same work. [Scopus API](https://dev.elsevier.com/documentation/ScopusSearchAPI.wadl) · [arXiv Atom metadata](https://info.arxiv.org/help/api/user-manual.html#52-details-of-atom-results-returned)

### Known-paper coverage

| Validation group | Scopus | arXiv | Deduplicated union |
| --- | --- | --- | --- |
| Design papers in the four-paper CSV | pending / 4 | pending / 4 | pending / 4 |
| Additional papers reserved for validation | pending / 16 | pending / 16 | pending / 16 |
| All known works | pending / 20 | pending / 20 | pending / 20 |

The worksheet was copied after the freeze. Assign groups by membership in the design CSV. Match by DOI, arXiv ID or Scopus EID and resolve uncertain matches by title, authors and year. Link preprint and publication versions, prefer the published record, and count one work once per source and once in the union. Raw export hashes, normalized records, the deduplication decisions and the union are pending. [Coverage worksheet](coverage.csv) · [Local processing instructions](../../README.md#local-processing-of-the-teams-exports)

For each absent work, record the affected source, identifier and evidence. Incomplete retrieval receives `incomplete harvest`. Following a complete harvest, reviewers check the source by identifier or title to distinguish verified indexing gaps, indexed papers missed by the query and unresolved matches. Record the first iteration that uses a disclosed paper for tuning. Misses and their causes are pending.

**Human outcome — pending.** The proposed checkpoint is at least 19/20 known works (95%) in the deduplicated union and a random 5% relevance sample from that union. The team decides whether to adopt each proposal. Enter the sampling frame, its size, selection method, random seed if used and sample size. Screen title and abstract first and use full text for unclear cases. Record included / screened, excluded and unclear at the stated stage, with reviewer, paper ID, reason code and rationale. The plan specifies no minimum inclusion proportion. A human decision to revise or approve will be recorded in the ledger. [Human report](human-validation.md) · [Methodology, §2.2.2](https://doi.org/10.1016/j.infsof.2024.107611) · [Iteration ledger](../../ITERATIONS.md#iteration-summary)
