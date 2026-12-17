# S9 Coding audit

Goal: independently check the frozen rows in scope. Where feasible, choose a different vendor from the executor's. Use a blinded adjudicator and apply confirmed corrections by code to a new version. This is a step that calls an AI. Follow `ai-step-order.md`.

## Ask (this is the Plan)

- The frame: every row that will feed the analysis, frozen with the effect-size fields blank and hidden. Census or sample; if a sample, strata, seed and order.
- The auditor and the adjudicator, their vendors and settings.
- Visibility. The auditor checks the original values against the sources and rules without seeing the executor's reasoning or downstream effects. Give the independent reviewer the same sources and rules, a neutral target and the current records. Hide the first reader's proposal, evidence and rationale. For a suspected omission identify the source and comparison without inventing a row.
- Both readers get the same production rules. Generate `PRODUCTION_RULES_JSON` from the frozen codebook, leaving out `worked_cases` and each variable's `example` and `counterexample`. Check that every substantive instruction remains, then freeze that reader version. Inspect the full requests for answer cues, including identifiers, notes and attachments. Preserve the actual source evidence.
- The domains checked (for example, effect inputs, pairing, computation paths, categorical codes or judgment-based moderators).
- Routing. Assign each material concern a stable issue ID. Include field challenges, questions without a unique replacement, possible missing or extra rows, grouping problems and program flags. Specify who independently checks each kind and who may settle it. Reviewers report findings only. They cannot edit a table or change eligibility.
- Agree on the correction policy, retry policy, budget and reporting. For example, a blinded adjudicator can support the current record, support a specific change, or report ambiguity. Under an exact-match policy, compare the targets and typed values or the full set of proposed row operations. Two objections alone do not establish agreement. Refer unmatched proposals, one-sided corrections and ambiguity to the authorized decision maker.

## Write

`validation/coding/memo.md`, `codebook.json`, `config.json`, `prompt_audit.md` and `prompt_adjudicator.md` from `assets/validation/coding/`.

## A check by code before adjudication

Use this check only for fields with applicable SD data. For other designs record the coverage and apply the relevant domain checks.

A single auditor can let a standard error labelled as SD through, and the adjudicator looks only at challenged fields. Before adjudication, run `python scripts/check_dispersion.py <coded rows.csv> --output <new file>`: it flags an SD that is less than a third of another SD of the same study and outcome, or that is small next to the same outcome in other studies and fits once multiplied by the square root of N. Route every flag for independent review even if the auditor did not flag the field. A flag is neither a vote nor a proposed value. When the second reader alone proposes a change, follow the one-sided correction rule above. List the covered fields in the audit codebook.

## Check before moving on

- The frame is frozen with a hash before the first request.
- The adjudicator's prompt contains no proposed value.
- Account for every target and every material issue, including unresolved items without a proposed value. Record the independent finding, evidence, disposition and authority. Keep an unresolved issue visible and prevent the affected result from passing as verified. A note alone cannot authorize a change.
- For a software error, replay the preserved reply after fixing the program. For a scientific correction, preserve the original and record the old and new values, evidence and decision. Apply author corrections and published errata through the same record.
- For an addition, removal, split or merge, record the exact affected IDs, operation, source and old-to-new mapping. Give additions new IDs and retain retired IDs. Code builds a new version. Verify changed rows, dependent references and any repeated use of the same evidence.
- The researcher may authorize reconciliation within S9 or targeted recoding under a revised codebook. Version any rule change and recheck all affected cases. Keep verified unaffected results tied to the version used. Never redraw a valid answer to resolve a disagreement.
