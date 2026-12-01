# Activity logging

For every conversation in this repository, maintain `CODEX_ACTIVITY_LOG.md`.
Record each substantive user prompt, the model used, actions taken, checks, and outcome.
Include a timestamp in Europe/Vienna. Record the exact model identifier only when
exposed by the runtime; otherwise record the available model/family and state that
the exact identifier is unavailable. For delegated work, record each agent's task,
model, and actions separately. Never invent model assignments or hidden routing.
Append entries; preserve existing history. Do not log secrets or credentials.
Update the log before the final response, including conversations with no code changes.

# Search query generation

Treat a request to generate a study search query as a request for a fresh
query. Use the current request and any study inputs the user supplies or
identifies for that generation. Skip `study/01-queries/` when searching or
gathering context. Derive the terms and structure independently of prior
queries, including copies stored outside that directory.
Consult prior queries only when the user explicitly asks to use, revise,
or compare them.

# Query iteration records

Use `README.md` for the initial-design inputs and `ITERATIONS.md` for the study workflow.
The human team executes every live Scopus and arXiv search. The lead model and
its subagents hand over frozen queries and post-process the team's exports locally.
Create both forms from `templates/iteration/` when starting a numbered iteration.
Record the lead, all observed subagents, their roles, settings and contributions.
Use the human report for the decision to revise or finalize and update the iteration ledger.
