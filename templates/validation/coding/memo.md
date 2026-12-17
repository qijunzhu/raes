# Coding audit memo

Audit of the coded rows (stage S9 in the protocol).

Version: {{VERSION}} | Coding codebook version: {{CODEBOOK_VERSION}} | Eligibility file and SHA-256: {{FILE_AND_SHA256}}

Write this memo before the first request is sent. Every field below is a decision; the examples in brackets are one way to fill it, not the required one.

## 1. Target

What error the audit looks for: {{TARGET}} (for example: wrong effect-size inputs, wrong pairing with the comparison row or wrong computation path, wrong moderators). What it does not reopen: {{OUT_OF_SCOPE}} (for example: eligibility).

## 2. Frame and unit

- Frame: {{WHICH_ROWS}} (for example: every row that will feed the analysis, frozen before the audit, with the effect-size fields blank and hidden); file and hash: {{FRAME_FILE_AND_SHA256}}; size: {{N_ROWS}} rows in {{N_PAPERS}} papers.
- Unit: {{UNIT}} (for example: one paper per request; every row of the paper is checked).
- Census or sample: {{DESIGN_AND_JUSTIFICATION}}. If a sample: strata, seed and order: {{FIXED_BEFORE_REVIEW}}.

## 3. Reviewers and what each sees

- Auditor: receives {{INPUTS}} (for example: the sources, the coding codebook, this audit codebook and the coded rows of the paper); does not receive {{HIDDEN}} (for example: the executor's reasoning, earlier audit answers, sampling information, any computed effect).
- Adjudicator inputs and information withheld: {{INPUTS}}, {{HIDDEN}}. Supply the same sources, rules and original rows. Show existing values or a neutral source scope for a suspected omission. Hide the first reader's proposed changes, evidence, reasoning and confidence.

## 4. What is checked

{{DOMAINS}} (for example: 1. effect-size inputs and their source locations; 2. the pairing of each row with its comparison row and the computation path; 3. the judgment-based moderators).

## 5. Routing

{{ROUTING}}. For each material concern record its ID, target scope, rule, source and independent disposition. Include unresolved questions without a proposed value, omitted or repeated rows, grouping issues and program flags. Specify the independent check and escalation route for each. If relying on agreement, require the same targets and proposed values or the same complete operation. Record who may settle a disagreement, a one-sided proposal or an ambiguity. Keep outstanding questions visible.

{{PROHIBITED}}. Reviewers can flag structural issues but may not edit the table or decide report eligibility.

## 6. Corrections and versions

{{CORRECTION_POLICY}}. Check the raw reply against the source, rule and exported result. Replay software fixes on the original reply. For authorized corrections, retain the evidence, ruling, prior values and replacements. Record each row addition, removal, split or merge with a stable ID map. Include relevant errata and author corrections. Code builds a new version and verifies affected references. Specify when to reconcile in S9 and when to recode and reassess affected records under revised rules. Preserve the original version for verified unaffected records. Do not resample a valid answer under unchanged rules.

## 7. Technical failures and reporting

Technical failures: {{RETRY_POLICY}} (for example: refusals, malformed output, missing fields and identity mismatches are retried with the same request and never count as a pass).

Report: {{WHAT_IS_REPORTED}} (for example: rows and papers in the frame, number checked, challenges, confirmed corrections, unresolved items, human adjudications, and what the audit does not cover).
