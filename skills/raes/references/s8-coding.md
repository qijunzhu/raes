# S8 Coding

Goal: a versioned codebook, a column list and two prompts, so that a model can code one paper per request into rows with provenance, without computing anything. This is a step that calls an AI; follow `ai-step-order.md`.

## Ask, in rounds

1. What one coded row represents and which stable fields identify it. Link it to the report, study, sample and comparison as applicable. Define who can resolve an eligibility concern and what evidence is required if a report yields no rows.
2. For each variable: type; whether null is allowed; who fills it (executor or code); the rule that can be checked; the permitted evidence and its location; what to do when the value is missing; an example; a counterexample.
3. The outcome map (source measure, canonical outcome, direction, scale rule); the pairing rule; the aggregation rule; the direction rule; the source precedence; the policy for unresolved items.
4. Choose examples that illustrate a positive case, missing data and a boundary case. Keep them separate from the targets. Write every binding rule in the rule fields so that readers can apply it without seeing a worked answer.
5. If the same entity appears in many studies (a model, a drug, a school system): the cache rule that keeps its attributes identical across studies.

## Write

- `plans/S8_PLAN.md` from `assets/plan_memo.md`.
- `codebook/codebook.json` from `assets/codebook.json`. Remove example fields that do not apply and say why; do not add outcomes because the template shows them. Record the eligibility file's SHA-256 in `eligibility.sha256`.
- `codebook/columns.csv` and `codebook/executor_columns.csv` (the executor list leaves out every field owned by code).
- `prompts/coding_system.md` and `prompts/coding_paper.md` from `assets/prompts/`, with the codebook and the criteria inserted word for word. The RAES repository's `tools/render_prompt.py` does this automatically.

## What the executor returns

One JSON object per paper with the template rows, availability of effect inputs, moderator justifications, skipped conditions and their rule IDs, warnings, unresolved items and a self-check. Carry forward the report decision and check all components in scope. Keep an eligible observation even when it lacks numbers. Record missing fields as null with the reason. The executor never computes effects or changes the inclusion list.

## Check before moving on

- `python scripts/check_codebook.py codebook/codebook.json` while drafting; `--ready` only after the researcher has approved the rules and the eligibility hash is recorded.
- Let the researcher select a pilot that covers the relevant designs and evidence gaps. Review warnings, skipped conditions and unresolved items before the rows. If a rule changes, version it and record the affected work.
- Reconcile the incoming report list to the output. Empty tables and all-skipped reports require a documented disposition under the project's policy. If no comparison qualifies, identify the components examined, rule, evidence and authorized decision. Keep unresolved or incomplete work pending. Never invent a row to satisfy a count.
- The runner never overwrites output, saves every raw response and reports token usage; a cut-off table means changing how the output is delivered, never filling rows by hand.

## Watch for

- A standard error coded as a standard deviation.
- Repeated rounds treated as independent observations.
- Comparators imported from outside the written hierarchy.
- For a mismatch, compare the source and codebook with the saved response, parsed fields and table. A parser, export or validation bug calls for a software fix and offline replay of the same response. Preserve the initial failure. A substantive misreading goes to independent review. A rule gap calls for a general clarification, a new version and a check of all affected cases under the correction plan. Only technical failure permits trying the same coding request again.
