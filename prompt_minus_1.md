# Prepare the query-generation prompt

We are conducting a systematic mapping study (SMS) on quantum–classical scheduling, using AI agents and multiple models to help develop and refine our literature searches.

Write `sms_query_generation_prompt_v0.1.md`, a reusable prompt that our team can review, version, and later run to generate search queries for Scopus and arXiv. The deliverable for this step is the populated prompt itself.

## 1. Embed the study context

Read the relevant repository materials and write the study description, objective, scope, research questions, and documented inclusion and exclusion criteria directly into the prompt. Preserve the wording and identifiers of the team’s research questions.

Include a short list of source files so that each element can be traced back to the repository. Flag ambiguities that would materially change which studies are retrieved. Label any additional criteria you suggest as proposals for human review.

Use the supporting materials as follows.

- **Codebook.** Summarise what we intend to extract for each research question and give the exact repository path of the codebook to attach. Use it to identify relevant terminology. Reserve codebook items that require reading a paper’s full text for human assessment.
- **Pilot set.** Describe the pilot and identify the file and subset to supply for initial query design. The model may use the papers’ titles, abstracts, and available bibliographic metadata. If the file also contains reviewers’ full-text coding, identify the bibliographic-only extract to attach. Reserve the full pilot set for validation and record which papers informed the initial design.
- **SMS methodology papers.** We will provide a folder of papers on conducting systematic mapping studies. Read these for methodological guidance and incorporate relevant recommendations into the prompt, with brief references to their sources. These papers may be read in full. For the quantum–classical scheduling papers under study, human reviewers will consult the full texts during validation.
- **Scopus and arXiv examples.** Use the repository examples to understand the search interface, query structure, and bibliographic data each source can return. Treat their terms, parameter values, filters, dates, and subject categories as illustrative. Derive the actual search choices from our study objective and scope.

The resulting prompt should be usable in a fresh model session with the named attachments. Use a labelled placeholder for any file or folder the team still needs to supply.

## 2. Specify the outputs

Ask the model to express the search as concept blocks with candidate terms, synonyms, and Boolean relationships. Then ask it to translate those blocks into one Scopus query and one arXiv query, using the syntax of the interfaces identified in the repository.

For each source, specify which fields the query searches and which metadata the returned records provide. Explain any differences between the queries that could materially affect coverage.

Require a brief justification for each mandatory concept block or restrictive filter. A concept may be important to a research question yet rarely appear in titles or abstracts. The prompt should account for this before making that concept a condition of retrieval.

## 3. Support human validation and iterative revision

The prompt should support an initial run and subsequent revisions using two forms of feedback.

- **Pilot coverage.** Record how many papers from the full pilot each query retrieves and how many the two sources retrieve together after deduplication. Identify missed papers and, where verified, distinguish gaps in source coverage from misses caused by the query. Report coverage separately for papers used during query design and the remaining pilot papers.
- **Human assessment of relevance.** Record how reviewers selected the sample, the number screened, and the proportion meeting the eligibility criteria. Allow reviewers to supply reasons and examples to guide the next revision.

End the prompt with a compact iteration record containing the following information.

- Prompt version.
- Exact Scopus and arXiv query versions and strings.
- Human editor or model used.
- Search date.
- Validation results.
- Proposed changes, their rationale, and the reviewer findings that motivated them.

The record should accommodate direct human edits and model-generated revisions.
