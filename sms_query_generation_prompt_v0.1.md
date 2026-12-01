# Generate Scopus and arXiv queries for the quantum scheduling map

**Prompt v0.1 · prepared 2026-11-24 from `prompt_minus_1.md` · authoring model `gpt-6.2-astra` · reasoning effort `max`.** Record the model and effort of each subsequent run separately.

Produce one reproducible literature search (query) for Scopus and one for arXiv. For an initial run, derive the terms from the study brief and named design attachments below. Leave archived queries, earlier search results, reviewer coding and scheduling-paper PDFs out of the design session. For a revision, use the supplied previous iteration and reviewer feedback. Give the team the exact query strings, the reasons for consequential choices and an iteration record.

**Human execution.** Hand each frozen query pair to the study team and mark the iteration `awaiting team results`. Only human team members submit live searches to Scopus or arXiv, including tests, retries and the final search. Use the exports and execution details they provide for local post-processing.

## Study brief

We are conducting a systematic mapping study of scheduling, orchestration, resource allocation and execution planning for quantum and quantum–classical workloads. We want to identify primary research on software and systems that decide **when, where or how quantum work executes**. Examples include selecting a backend or provider, placing a job, managing a queue, coordinating classical and quantum resources, and orchestrating a workflow. Retrieve broadly enough to map how the field developed, what scheduling decisions systems make, how researchers evaluate them, and where evidence is missing.

Use the seven candidate questions in `study/research-questions.tex` for this draft. The seven RQ sheets in `study/codebook-v1-reference.xlsx` align with them. The seven questions are reported here:

| ID | Research question | What reviewers intend to extract |
| --- | --- | --- |
| RQ1 | How has research on scheduling quantum and quantum–classical workloads developed? | Year, venue, publication and research type, affiliation and computing setting. |
| RQ2 | At which system levels are scheduling decisions made, and which objects and decisions are scheduled? | Primary scheduling level, schedulable object and decision type. Identify who controls the decision and over what horizon where reported. |
| RQ3 | Which workload, resource, and system-state abstractions, limitations, constraints, and objectives characterize quantum scheduling? | Models of demand and dependencies, resource and queue state, constraints such as backend compatibility, and objectives such as makespan, fidelity, cost or fairness. |
| RQ4 | Which scheduling algorithms, policies, and integration mechanisms have been proposed? | Method class, policy and integration mechanism. Distinguish, for example, a placement heuristic from the middleware or scheduler plug-in that implements it. |
| RQ5 | How are quantum scheduling approaches evaluated, and how mature is the available evidence? | Evaluation type and baseline comparison, with platform, workload, scale, metrics, hardware and artifacts where reported. |
| RQ6 | Which limitations, evidence gaps, and research opportunities remain? | Author-reported limitations and reviewer-inferred gaps, with the source or map finding supporting each inference. |
| RQ7 | How do the structures of quantum and quantum-classical algorithms determine their scheduling requirements and the benefits achievable through scheduling? | Algorithm class, hybrid-loop topology and demonstrated benefit. Relate task dependencies, parallelism and resource coupling to the scheduling mechanism. Record expected and measured benefits distinctly. |

The protocol includes English-language full research papers that discuss scheduling, orchestration, resource allocation, backend/provider selection, queue-aware execution or workload management in quantum, quantum–classical, hybrid quantum, quantum cloud or NISQ execution contexts. A paper must provide enough technical detail for extraction.

Apply the protocol’s exclusions during screening:

- Purely classical scheduling with no quantum execution context.
- Quantum algorithms used to solve classical scheduling problems, unless the work also schedules quantum–classical workloads.
- Gate-level compiler scheduling, pulse scheduling, qubit mapping or hardware calibration without workload or resource scheduling.
- Secondary or tertiary studies with no relevant primary contribution.
- Abstracts, tutorials, posters, talks, proposals, demos and unavailable full texts.

**Scope decisions for human review.** The protocol emphasises hybrid execution, while RQ1 also names quantum workloads. For the initial draft, allow quantum-only execution where a system makes a workload or resource scheduling decision. Requiring the word *hybrid* would lose some of those papers. RQ2 includes the circuit level, so retain mixed cases where circuits compete for QPU time, even if compilation also features. The exclusion of “proposals” overlaps with RQ5’s interest in conceptual work. Flag full research papers proposing a concrete mechanism for reviewer assessment of technical detail. Mark any additional eligibility rule or search limit as a proposal and explain which studies it could remove.

## Materials for a fresh session

| Material | What to supply and how to use it |
| --- | --- |
| Pre-query codebook | Attach `study/codebook-v1-reference.xlsx`. Use the RQ sheets’ field names, types and options as vocabulary. Reserve grounding examples, per-paper judgements, algorithm details, evidence maturity and claims of benefit for human assessment. The codebook draws on pilot work, so document that connection when interpreting coverage. |
| Pilot papers for query design | Attach `initial_corpus/query-design-v0.1.csv`. Use the bibliographic metadata for *Bridging paradigms* (`10.1016/j.future.2025.107980`), *Pilot-Quantum* (`10.1109/ccgrid64434.2025.00070`), *CONQURE* (`10.1109/qce65121.2025.10290`) and *Orchestrating Quantum-HPC Workflows with Distributed Quantum Circuit Cutting* (`10.1145/3731599.3767547`). Record which terms, if any, each paper contributed to the draft. |
| Methodology | The supplied paper is Petersen and Gerken, *On the road to interactive LLM-based systematic mapping studies*, in `sota/1-s2.0-S0950584924002167-main.pdf`. It may be read in full. If the team supplies further methods papers, use `[ADDITIONAL_SMS_METHODOLOGY_FOLDER]` and cite the specific guidance used. |
| Revision inputs | For later iterations, supply `[PREVIOUS_ITERATION_RECORD]` and `[HUMAN_VALIDATION_RESULTS]`. Use reviewer findings and bibliographic evidence to revise the queries. Human reviewers consult scheduling-paper full texts. |

**Validation corpus.** Reserve `initial_corpus/final_20_papers_adjudicated.csv` for reviewers until the initial queries are frozen. It contains the four pilot papers plus 16 additional papers, all drawn from the `Classified Papers` sheet of `initial_corpus/final_20_papers_adjudicated.xlsx`. Reviewers use the `doi` and `title` fields to match search results to these 20 papers.

The study brief and eligibility rules come from `study/protocol.md`, the RQ table and the codebook. The proposed validation targets below come from `plan.md`. Repository interface examples are in `scripts/harvest_scopus.py`, `scripts/harvest_arxiv.py` and `study/02-search-results/README.md`. The fields retained by the repository are implemented in `scripts/normalize_scopus.py` and `scripts/normalize_arxiv.py`. This prompt contains the interface details needed for a fresh session.

## Construct the search

1. **Identify the concepts.** Build a short table of concept, candidate terms and synonyms, provenance, and intended role in the Boolean expression. Consider older terminology, abbreviations, spelling variants and whether authors describe the actual decision without calling it scheduling. Mark model-suggested terms for reviewer verification. Petersen and Gerken (§2.2.1) propose reviewing keywords, expanding them with related documents, then constructing a Boolean strategy. For this run, ground expansion in the supplied design metadata. If semantic retrieval is available and authorised, record the corpus and verified records used. Otherwise describe the expansion actually performed. [Methodology paper](https://doi.org/10.1016/j.infsof.2024.107611)
2. **Write the conceptual expression.** Show which synonyms are alternatives and which blocks must co-occur. For each mandatory block or restrictive filter, explain what it retrieves, what relevant work it might lose, and whether its terms would appear in searchable metadata. For example, a paper may describe queueing in its abstract and report a baseline or a latency benefit only in the evaluation section. Leave full-text judgements for screening and extraction. Derive any limits on dates, categories, publication types or citations from the study brief or an explicit team decision.
3. **Translate it twice.** Return one complete, unencoded string for each interface in its own code block, with its query version and a list of searched fields. State phrase, grouping and variant choices. Explain material coverage differences such as indexed keywords in Scopus, arXiv category or preprint coverage, and publication versus submission dates if date limits are used. Identify any untested syntax. Keep pagination, response settings and harvest caps in the execution notes.

| Interface | Search and returned metadata |
| --- | --- |
| Scopus Search API | Use the `query` parameter at `https://api.elsevier.com/content/search/scopus`. For example, `TITLE-ABS-KEY(...)` searches titles, abstracts and keywords. State the fields chosen in the actual query. The repository normalises JSON to title, authors, date/year, venue, venue and document types, DOI, Scopus ID/EID, abstract, author keywords and cited-by count where supplied. Record the response view because field availability depends on view and access. [Scopus Search API](https://dev.elsevier.com/documentation/ScopusSearchAPI.wadl) |
| arXiv API | Use the `search_query` parameter at `https://export.arxiv.org/api/query`. Apply field prefixes to terms or quoted phrases, e.g. `ti:` for title and `abs:` for abstract. Group alternatives with parentheses. State any use of `cat:` or the broader `all:`. The repository reads Atom entries for title, summary, authors, arXiv ID, submission/update dates, primary and other categories, links, and DOI or journal reference where supplied. [arXiv API manual, §§3.3 and 5.1](https://info.arxiv.org/help/api/user-manual.html) |

## Validate and revise

Freeze the draft strings before checking retrieval against the full 20-paper corpus. Use observed results when available and mark pending measurements explicitly. For each actual search record the interface, execution date, total reported and fetched, completion or cap, export format, and file hash. Resolve uncertain matches by title, authors and year after checking DOI, arXiv ID and Scopus EID. Retain links between preprint and published versions and count the same work once in the union.

| Validation group | Scopus hits / group size | arXiv hits / group size | Deduplicated union / group size |
| --- | --- | --- | --- |
| Pilot papers supplied for query design | pending / 4 | pending / 4 | pending / 4 |
| Additional papers reserved for validation | pending / 16 | pending / 16 | pending / 16 |
| Full validation set | pending / 20 | pending / 20 | pending / 20 |

Use membership in the initial design CSV to assign papers to the first two groups, even when a pilot paper contributed no search term. For each miss, give the identifier, affected source and evidence. Reviewers check by identifier or title whether that source indexes a version of the work and supply their findings. Distinguish a verified indexing gap, an indexed paper missed by the query, an incomplete harvest and unresolved cases. If reviewers disclose a missed paper for later tuning, record the first iteration that used it. Coverage measures retrieval of these 20 known papers.

For human relevance assessment, record the sampling frame, selection method, random seed if used, sample size, number screened, and counts included, excluded and unclear. Report the proportion meeting eligibility as included / screened at the stated screening stage. Record reviewer, record ID, reason code and a short rationale for examples that inform revision. Reviewers screen titles and abstracts first and resolve unclear cases by full text. Petersen and Gerken (§2.2.2) motivate recording the evidence behind inclusion and exclusion feedback.

**Proposed checkpoint from `plan.md`.** Discuss a 95% coverage target for the full validation set and a random 5% relevance sample with the team. If the team adopts the coverage target, the deduplicated union must contain at least 19 of the 20 validation papers. Report actual counts and the sample denominator. The plan sets no minimum acceptable relevance proportion. Use the agreed criteria and the reviewers’ findings to record a decision to revise or freeze.

## Iteration record

Complete one record for the initial draft and append one for each human edit or model revision. Enter `pending` for future work, `unavailable` for unexposed settings and `N/A` for model fields on a human-only edit.

| Field | Entry |
| --- | --- |
| Prompt / iteration / parent version | v0.1 / … / … |
| Editor and provenance | Human editor or exact model ID, recorded reasoning-effort setting, interface, date and run ID if available |
| Inputs used | Codebook version, design-paper IDs, attachment versions, reviewer feedback IDs |
| Scopus | Query version and exact string verbatim |
| arXiv | Query version and exact string verbatim |
| Execution | Human operator, search date per source, settings, result totals, fetched counts, supplied export and hash |
| Validation coverage | Scopus, arXiv and union counts for each group in the validation table, missed IDs and verified causes |
| Human validation | Reviewer, sampling method, screened count, included / screened, unclear cases and reason codes |
| Change and decision | Reviewer finding → proposed or applied edit → rationale. Record the editor, affected query version and decision to revise or freeze. |
