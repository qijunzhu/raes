# RAES Protocol

Protocol 0.4, updated 2026-12-27 for RAES 0.6.1. I track protocol and software versions separately.

[English](PROTOCOL.md) | [简体中文](PROTOCOL.zh-CN.md)

This document describes how I run an AI-assisted evidence synthesis so that another researcher can check every step. The [README](README.md) gives the short version. This is the working manual. It is written from one completed project, a social-science meta-analysis, and I note where a choice was specific to that project.

It is organized the way I would explain the workflow in person. Section 1 shows the whole pipeline in one figure. Sections 2 to 4 say who does what, what the workflow builds on, and which principles hold throughout. Section 5 gives the order I follow whenever a step calls an AI. Section 6 then expands every stage of the figure in the same format.

## 1. The pipeline at a glance

```mermaid
flowchart TD
    S0["S0 Goal, eligibility rules<br/>question, scope, criteria"]
    S1["S1 Search<br/>fixed terms, dated snapshot"]
    S2["S2 Remove duplicates<br/>optional rule pre-filter"]
    S3["S3 Title-abstract screen<br/>rule-based algorithm,<br/>written as code"]
    S4["S4 Full-text screen<br/>rule-based algorithm,<br/>written as code"]
    S5["S5 AI cross-validation<br/>independent blinded<br/>AI auditors"]
    S6["S6 Same-study check<br/>group records into studies"]
    S7["S7 Data preparation<br/>optional, done by code"]
    S8["S8 AI coding<br/>one paper per request"]
    S9["S9 AI cross-validation<br/>independent blinded<br/>AI auditors"]
    S10["S10 Table and effect sizes<br/>deterministic code"]
    S11["S11 Analysis and checks<br/>deterministic code"]
    S12["S12 Release, reproduction<br/>frozen, hashed, offline"]

    S0 --> S1 --> S2 --> S3 --> S4 --> S5 --> S6 --> S7 --> S8 --> S9 --> S10 --> S11 --> S12

    classDef code fill:#F1EFE8,stroke:#5F5E5A,color:#2C2C2A
    classDef exec fill:#EEEDFE,stroke:#534AB7,color:#26215C
    classDef audit fill:#E1F5EE,stroke:#0F6E56,color:#04342C
    class S0,S1,S2,S3,S4,S6,S7,S10,S11,S12 code
    class S8 exec
    class S5,S9 audit
```

Grey boxes are done by the researcher or by deterministic code. The purple box is executed by an AI under the codebook. Green boxes are audits by independent AIs.

The first half follows the PRISMA 2020 flow (Page et al., 2021): identification, screening, included studies. PRISMA's flow diagram ends there. The later stages apply the same discipline to coding, effect sizes, analysis and release.

| Stage | Done by | What it produces | PRISMA 2020 phase |
|---|---|---|---|
| S0 Goal and eligibility rules | Researcher | Research question, numbered eligibility criteria, outcome map | Before the search |
| S1 Search | Researcher | Fixed search terms, dated search snapshot with queries and counts | Identification |
| S2 Remove duplicates | Researcher, in a reference manager | Deduplicated library exported as a text file, counts before and after, optional rule-based pre-filter | Identification |
| S3 Title and abstract screening | Code | Decision and reason for every record | Screening |
| S4 Full-text screening | Code | Criterion-by-criterion evidence and a decision for every retrieved paper | Screening |
| S5 AI cross-validation of screening | AI auditors | Audited samples of exclusions, confirmed misses, and the rule revisions they cause | Screening |
| S6 Same-study check | Code | Links among records, reports, studies and samples, with a representative per study | Included |
| S7 Data preparation (optional) | Code, optionally with AI assistance | Per-paper data summary, matched comparison data, tracker | |
| S8 AI coding | AI executor | Per-paper coded rows in a fixed column template | |
| S9 AI cross-validation of coding | AI auditors | Audit result for every row that feeds the analysis | |
| S10 Master table and effect sizes | Code | One table with stable row identifiers and computed effects | |
| S11 Analysis and statistical validation | Code | Results, robustness checks, independent numerical checks | |
| S12 Release and reproduction | Code | Immutable releases, pointers, one-command offline rebuild | |

Two things run through the whole figure. The goal and the eligibility rules are fixed first (S0), because every later stage refers to them. And every step that calls an AI is prepared in the same order: plan, codebook, prompts, operate. Section 5 describes that order.

### Auditing an existing review

When I audit an existing review, I use three [Audit Mode](skills/raes/references/audit-mode.md) tasks alongside the steps above.

- **A1. Define the audit scope and collect relevant materials.** Choose what to check and gather the evidence needed for each check.
- **A2. Identify the review’s rules and methods.** Recover the original question, eligibility criteria, coding rules and analytical methods relevant to the audit. This covers S0 for the audit.
- **A3. Compare results and investigate discrepancies.** After repeating and verifying the selected steps, compare the findings with the original results. Trace each difference to the relevant rules and source evidence.

Use S12 to preserve the inputs and check that the audit results can be reproduced.

## 2. Scope and roles

RAES covers projects that screen a literature against written criteria and then code information from the included studies: meta-analyses, systematic reviews, and literature databases built for later analysis. It does not tell you how to design a search strategy or which statistical model to use. It tells you how to run those steps so that they can be audited and reproduced.

There are four roles.

- **The researcher** writes the rules, makes a small number of bounded adjudications, and is responsible for the result. In my project that is me, so wherever this document says "I", it is the researcher speaking.
- **The executor** is the model that applies the rules, for example when coding a paper.
- **The auditors** are independent models that check the work blind. Where possible they come from vendors other than the executor's.
- **Deterministic code** does everything that can be computed: rule-based screening where feasible, validation of model output, table assembly, effect sizes and statistics.

The rule of thumb I use: if a step can be written as code, it is code. If it needs reading comprehension, the executor does it under a written rule. If it needs a judgment that no rule covers, I stop and write the rule first.

## 3. What RAES builds on

**PRISMA 2020** (Page et al., 2021). Stages S1 to S6 follow its flow from identification to included studies, use its distinction between records, reports and studies, and produce the counts its flow diagram asks for.

**Rule-based screening** (Robleto and Shehadeh, 2025). Their protocol screens with transparent Python rules in two phases, first on titles and abstracts and then on full texts. S3 and S4 are rule-based in the same way. Their paper validates the rules by testing them on known relevant papers and by reading a random sample of excluded records, and it names a more rigorous, quantitative validation as the next step. S5 is my attempt at that step: frozen rules and sampling frame, strata that concentrate on near misses, blinded auditors from different vendors, a stopping rule written in advance, and a confirmed miss that leads to a revised rule, not to a correction by hand.

**Guidance on AI in evidence synthesis.** The RAISE recommendations (Thomas et al., 2025) and the joint position statement of Cochrane, the Campbell Collaboration, JBI and the Collaboration for Environmental Evidence (Flemyng et al., 2025) expect human oversight, transparency and validation of AI output. They state what is expected. RAES is one concrete way of doing it.

What comes after screening is my own addition and came out of my project: the same-study check, AI coding under a codebook, cross-validation of the coded rows, effect sizes computed only by code, and immutable releases that can be rebuilt offline.

## 4. Principles

I use six principles across projects. The examples in the following sections show how I applied them. Researchers can choose other procedures that meet the same requirements.

**1. Researcher Control.** The researcher defines the scope, chooses the methods, assigns decision authority and remains responsible for the results. AI can propose and apply rules. It cannot change the research question or relax a criterion on its own.

**2. Rule-Based Execution.** Write substantive rules in a versioned codebook before the formal run and generate prompts from it. Identify the unit for each judgment. A report can qualify even when only one of its comparisons does. Apply the same rules to like cases. For example, I use a versioned cache when the same entity needs the same attributes across studies. Code handles identifiers, table assembly and statistical calculations.

**3. Transparency.** Explain the choices that affect the results, including assumptions, exceptions and changes. Distinguish reported observations, derived values and gaps in the evidence. Give the scope and limits of each check. Finding no misses in an audited sample does not rule out misses elsewhere.

**4. Independent Verification.** Before review, specify the scope, sampling design, information shown to each reader, stopping rule and procedure for disagreements. Screening reviewers do not see the earlier decision. Coding reviewers see the values they check but not the executor's reasoning or computed effects. Keep proposed corrections hidden from the independent adjudicator. Count only valid independent judgments. A technical failure contributes no decision or vote. Record authorized rulings separately.

**5. Traceability.** Link each judgment to a stable ID, the source location, the applicable rules and the original response. Freeze the rules, prompts, configuration, code and inputs with their hashes. If a change could affect decisions, pause the affected work, version the change, document its scope and revalidate affected records. Retain earlier results with their original dates and versions only after verifying unchanged inputs, identities and applicable rules.

**6. Reproducibility.** Keep dated releases intact and point `CURRENT` to the active one. Preserve original inputs, replies, corrections, code and manifests. One offline command rebuilds the results without a new search or model request. Collecting new responses requires separate authorization.

## 5. The order I follow at every step that calls an AI

```mermaid
flowchart LR
    P["1 Plan<br/>stage memo"] --> C["2 Codebook<br/>rules and variables"] --> Q["3 Prompts<br/>built from the codebook"] --> O["4 Operate<br/>pilot, freeze, run"]
    classDef exec fill:#EEEDFE,stroke:#534AB7,color:#26215C
    class P,C,Q,O exec
```

In my project three stages call an AI: the cross-validation of screening (S5), the coding (S8) and the cross-validation of coding (S9). If your screening criteria cannot be written as code, S3 and S4 would call one too. Each time I prepare the step in the same order, and nothing is sent to a provider until the first three items exist in writing.

### 5.1 Plan

A short memo for the stage. It fixes the question the step answers, the unit of judgment, what the model will see and what it must not see, the output it must return, which models play which role, the frame or the sample, the rules for retries and for stopping, the expected cost, and what counts as done. For a small step this is one page. For the screening audit in my project it grew into a full pre-specified protocol.

I let a model draft the plan memo and the first codebook from my description of the project. I then read every line, because the coding, its audit and the analysis are all built on it.

### 5.2 Codebook

The codebook is a JSON file. For every variable it gives the name, a description, the allowed values, an example and notes. The notes carry most of the value:

- a core rule that can be checked;
- how to convert source-specific measures into the canonical scale;
- boundary cases and counterexamples;
- a list of things not to do;
- how to document the source of each number.

Beyond the variable table, my coding codebook contains the eligibility criteria with operational clarifications, the hierarchy for choosing comparison data, rules for aggregating across opponents or sampling settings, a statement of which fields the model fills and which fields code computes, the cache-first rule for entity attributes, and a version string. In the templates of this repository the criteria stay in one file, `codebook/eligibility.json`; the codebook records that file's SHA-256, and the prompt renderer inserts the text from the file, so that the criteria are never copied by hand.

A generic example of one entry:

```json
{
  "name": "Outcome_Metric",
  "description": "Canonical outcome label used for the effect size.",
  "allowed_values": ["rate", "share"],
  "example": "share",
  "notes": {
    "core_rule": "Use exactly one label from allowed_values. Higher values must mean more of the target construct.",
    "scale_rule": "Convert amounts to 0-1 shares with a stated denominator. If the denominator is not explicit, leave the numeric inputs null and record the raw statistic.",
    "do_not_use": ["source-specific variable names", "labels that contain 'or'"]
  }
}
```

An audit step has its own, smaller codebook. The validation codebook quotes the eligibility criteria or the coding rules verbatim, inserted from the eligibility file rather than retyped, tells auditors what to decide, and fixes the exact fields they must return.

### 5.3 Prompts

Prompts are built from the codebook and contain no rule that is not in it.

For coding, the system prompt states the role, says that the codebook and template are the only source of truth, forbids invented values, reserves the deterministic fields for code, and lists the self-check. The paper prompt supplies the metadata, the inputs, the eligibility criteria verbatim, the task, the distinction between creating a row and being able to compute an effect, the required notes, the output structure, and guidance on how many rows to expect.

Screening audit prompts provide the source material and the rules; coding audit prompts also include the coded rows to be checked. Section 7 specifies what must be withheld from each audit role.

### 5.4 Operate

*Pilot.* I choose the number and mix of cases for the question and the variety of sources. I read unresolved items, warnings and skipped conditions first. If a result surprises me, I check the source, rule, original response and program output before deciding what to change.

*Clarify and version.* Clarifications should apply to a recurring pattern. I record the new version, which records the change could affect and how I will check them again.

*Freeze.* Before the formal run, the rules, prompts, configuration, code and inputs are recorded with hashes.

*Run.* The workflow configuration is a separate file that fixes the operational side: the models and their settings, how files are delivered, how disagreement is routed, the sampling design and seed, the retry policy, and a confirmation token without which no live request is sent. Runners validate everything offline by default and need an explicit flag to contact a provider. They never overwrite earlier output, they save every raw response, and they can resume after an interruption without resubmitting finished items.

### 5.5 Order across the whole project

The whole project runs in this order: first the goal and the eligibility criteria; then the plan memo, the coding codebook, the column template and the prompts; a small pilot, a log of ambiguities, minimal clarifications with a new version, then the freeze; next the validation codebooks and workflow configurations; and finally an implementation-ready memo that a collaborator could execute without asking me questions.

## 6. The stages, one by one

Each stage has the same four parts: who does it, what goes in and what comes out, what I do, and what I check before moving on. Stages that call an AI describe what I do in the order of Section 5.

### S0 Goal and eligibility rules

**Done by:** the researcher.
**In:** the research idea. **Out:** a short statement of the question and scope, numbered eligibility criteria, and a map from each study design to the outcome that will be coded.

**What I do.** This comes before any search. I write down what is being studied and for what purpose, then the eligibility rules, then the outcome map. I number the criteria, because every later stage refers to them by number. My project has five: the type of task, who makes the decision, the kind of outcome, how the outcome is measured, and the absence of instructions that steer behavior. Each criterion gets operational clarifications as the project goes on: concrete failing cases, cases that look like failures but are not, and a rule for papers that contain both eligible and ineligible conditions.

**Before moving on.** I check two things. First, every criterion can be answered by reading the paper: I can point to the passage that shows whether it is met. A criterion that depends on something papers do not report cannot be screened or audited. Second, the criteria have a version number. The screening rules, the audit codebooks and the coding codebook all copy the criteria word for word, so when a criterion changes, the version tells me which files must be updated and which runs used the old wording.

### S1 Search

**Done by:** the researcher.
**In:** the question and the eligibility criteria from S0. **Out:** the fixed search terms, and a dated search snapshot: databases, exact query strings, date range, records per source, and the raw exports.

**What I do.** I fix the search terms before the first search and write them down. The same terms are used in every database, adapted only to each database's syntax, and in every later update of the search, where only the date range changes. My project searches three databases: Web of Science, EBSCOhost and arXiv.

For each search I record the databases, the exact query strings, the date range and the number of records from each source. Most databases export their results directly. A source without an export function needs a small script. I use one for arXiv, and it saves the results in a format the reference manager can import. Give each cumulative search a snapshot identifier such as `search_through_2026-04-30`. An update to the search is a new snapshot, and it restarts the audit history of S5.

**Before moving on.** The search terms are identical across databases and across updates. The raw exports are saved unchanged, and the counts per source can be regenerated from them.

### S2 Remove duplicates

**Done by:** the researcher, in a reference manager. I use EndNote.
**In:** the raw exports from every source. **Out:** one deduplicated library, exported as a text file that the screening program reads, and the record counts before and after.

**What I do.** I import the search results from every source into EndNote, remove the duplicates there, and export the library as a text file. The screening program in S3 parses that file. I write down how many records came in and how many duplicates were removed, because the PRISMA flow diagram reports both.

An optional step can follow: a one-line rule that removes records which plainly fail an eligibility rule on a field that needs no reading, such as document type. For example, if the synthesis needs studies that report data, records whose title marks them as a review can be removed here. In the PRISMA 2020 flow diagram these removals are reported under "records removed before screening", which has one line for duplicates and one for records marked as ineligible by automation tools.

A reader without a reference manager can use the deduplication script that ships with the skill. It produces the same things from the raw exports: the table of records, a ledger with the reason for every removal, the pairs it is not sure about for the researcher to decide, and the counts.

The exported text file is the source from here on, and spreadsheets are only for viewing. A spreadsheet silently truncated one long abstract in my project, and the preflight check of S3 now requires exact equality between the screened text and the parsed source.

**Before moving on.** Records identified equals records removed plus records passed to screening. A pre-filter rule is kept only if I would defend every single removal it makes. Anything less clear is left to S3, where it receives a reason and can be audited.

### S3 Title and abstract screening

**Done by:** deterministic code, a rule-based algorithm.
**In:** the text file exported in S2. **Out:** a decision and a reason for every record.

**What I do.** The screen is rule-based, as in Robleto and Shehadeh (2025). I define the screening rules from the eligibility criteria, and they are written as a Python program. The program parses the exported text file into records and screens the title and abstract of each one. My own program parses EndNote's export directly. The program in this repository's templates reads a three-column table made from that export, with a record identifier, the title and the abstract, so that it does not depend on one reference manager's format. The goal at this stage is high recall. Because the screen is a program, the same record always receives the same decision, and the rule can be versioned like code. If your criteria cannot be expressed that way, the executor can screen under a codebook, prepared in the order of Section 5. The audit in S5 is the same in both cases.

**Before moving on.** Every record has a decision and a reason. The preflight check confirms that the screened text is exactly the parsed source text. When either screen changes, I compare the two runs by record ID. I check entries, exits and changes of reason even when the number retained is unchanged. I separate changes in the available material from changes in the rules.

### S4 Full-text screening

**Done by:** deterministic code.
**In:** the full texts of the records that passed S3. **Out:** criterion-by-criterion evidence and a decision for every retrieved paper.

**What I do.** This is the second phase of the same rule-based design. The program reads the text extracted from each PDF, by one extraction tool for the whole project with its version recorded, retrieves the passages relevant to each criterion, and records for every criterion whether it is supported, together with the evidence. The decision follows from the criteria.

**Before moving on.** Keep the criterion-level record, because S5 uses it to find near misses. Full texts that could not be retrieved are counted separately from eligibility exclusions, as the PRISMA flow diagram requires. I also look at every paper the screen kept before it goes on to coding, because terms cannot decide every criterion. If a decision appears wrong, I check the criterion, source and implementation before taking the action described in S5.

### S5 AI cross-validation of screening

**Done by:** independent AI auditors, three in my project; code for sampling, validation of responses and majority decisions; the researcher for a bounded adjudication.
**In:** the exclusions of S3 and S4 for one search snapshot. **Out:** audited samples, confirmed misses, and what they change: a revised full-text rule, or a frozen list of records added to the input of the full-text screen.

The question here is narrow: did the screens exclude anything they should have kept? Robleto and Shehadeh (2025) recommend reading a random sample of excluded records by hand. This stage turns that spot check into an audit that is specified in advance and carried out by independent AIs.

**Plan.** The validation memo fixes the target, which is false exclusion, and the order: the full-text stage is validated first and the title-and-abstract stage second, because the second audit resolves its candidates through the frozen full-text screen. It also fixes the sampling frame, the strata, the round size, the seed, the auditors and their routing, the stopping rules and the retry policy.

**Codebook.** The validation codebook quotes the eligibility criteria and their operational clarifications verbatim and fixes the fields an auditor must return.

**Prompts.** Full-text auditors receive only the record identifier, the title and the complete PDF. The abstract auditor receives the identifier, the title and the abstract. Nobody sees the original decision or its reason. A full-text auditor answers INCLUDE or EXCLUDE and nothing else: a criterion that the paper does not establish is not supported, because the paper has to show that it is met. What the auditor looked for and did not find goes into the answer as explanation, not as a third verdict. An incomplete or unreadable file is a technical failure, not an exclusion.

**Operate.**

*Full-text audit.* Sample from the full-text exclusions, concentrating on near misses, which I define as papers that failed exactly one criterion. Two primary auditors from different vendors work independently. A third auditor receives the same inputs only when both primary outputs are valid and disagree. The majority decision is computed by code. A record goes to human adjudication only when the AI majority says it should be included, and a false exclusion is confirmed only when the human decision agrees and cites the page.

*Title-and-abstract audit.* Draw rounds of previously unaudited exclusions, stratified by search batch. One blinded auditor reads each record. A "retain" answer is a candidate, not an error. The candidate's full text is retrieved and run through the frozen full-text screen, and papers that pass are then read by the independent auditors.

*Stopping.* Set the rule for each audit before the first request. Specify the sampling unit, what counts as a new miss, how to link duplicates and how to handle later deliveries. For example, if the unit for stopping is a new report, a citation to an already included report stays in the sample but adds no new report.

In my title-and-abstract audit, a round in which no candidate passed the full-text screen ended the audit. Rounds in which candidates passed the screen but were all excluded by independent auditors counted toward a cumulative total of three. Every third confirmed miss triggered a review for systematic failure. I required a valid answer for every record.

Another project may allow the assessed cases to count after a documented, exhausted search for a missing full text. List unavailable sources separately, with no eligibility decision. Pending retrieval, available material awaiting review, unresolved technical failures and budget interruptions leave the round open. An open round earns no stopping credit. If a source arrives later, link it to the original round, review it and recalculate affected counts and stopping status under the agreed policy. Keep the previous tally.

*What a confirmed miss changes.* No record enters or leaves the included set by hand. The included set is always what the rules produce. Rules stay fixed while an audit round runs, and they are revised after it.

- A miss confirmed in the full-text audit shows that a full-text rule is wrong. I make the smallest general revision of the rule, give it a new version, rerun the full-text screen on every paper, archive the current audit run and freeze a fresh sample under the new rule. The paper is included when the revised rules include it. Records from a run that actually started are withheld from later samples within the same snapshot.
- The title-and-abstract rules stay frozen, because changing them would change the input of every later stage. A record confirmed in the title-and-abstract audit goes onto a frozen list, which the full-text screen reads as additional input, and the full-text rules decide it. The screening program in this repository's templates reads that list with `--after-ta-audit`.
- A possible wrong inclusion found at any stage goes to the person authorized to resolve eligibility. A coder cannot drop a report. If the screening rule is wrong, I revise it and rerun the screen. If the criterion was unclear, I revise the clarifications as well. A software fault calls for a fix and a replay of the affected inputs.
- When I test a revised rule, I do not require that earlier exclusions stay excluded. An exclusion that nobody has read is not known to be right.

**Before moving on.** The stopping rule has been met under the current rule versions. Every confirmed miss is included by the current rules, and one run of the programs reproduces the included set.

### S6 Same-study check

**Done by:** code, with the researcher confirming unclear pairs from the sources.
**In:** the included records after S5. **Out:** a mapping from each record to its report, from each report to the studies it covers, and from each result to its sample. Select a representative for each study.

**What I do.** The unit of a synthesis is the study, not the report (Lefebvre et al., 2025, Section 4.6; PRISMA 2020 draws the same line between records, reports and studies). Preprints, conference versions and journal versions of one study appear as separate records. A program compares every pair of included records on title similarity, author lists, and the similarity and relative length of the full texts, against written thresholds. It groups the matches and chooses a representative with a written rule: the published version first, then the later version. The representative is the record that stands for the study in the tables. The other reports stay linked to it, and a value that only the preprint or a supplement reports is taken from there under the source precedence written in the codebook. A report describing two experiments may contribute to two studies. If a second report repeats only the first experiment, I link that component to both sources and retain the second experiment separately. I record the page ranges, shared participants and common controls so that repeated evidence can be identified. In my project, the 104 records included after the search through 2026-12-17 correspond to 84 distinct studies.

**Before moving on.** Account for every included record and check the links in both directions. A study has a representative source and can have additional sources. Check uncertain overlaps against the original reports and document the decision. If a threshold changes, keep the old results and rerun the new rule on all pairs. Code applies the documented decisions.

### S7 Data preparation (optional)

**Done by:** code, and the researcher for data requests. An AI can assist.
**In:** the included studies and whatever data they provide. **Out:** a per-paper data summary, matched comparison data, and a tracker.

**What I do.** This stage applies when a paper comes with data files or needs matched comparison data. A paper whose statistics are all in the text skips it. The reason for the stage is cost and accuracy: raw data files can be long, sending them to a model is expensive, and a model should not be doing arithmetic. So code reduces the data to a short summary, and the executor in S8 reads the summary.

An AI can assist with this stage, for example by reading a repository and writing the processing script. When it does, it must be given the same eligibility criteria as the screening and coding stages, word for word, so that the conditions it prepares are exactly the eligible ones.

1. Look for usable data: reported statistics, supplements, repositories. If there is none, record what is missing, send a data request, mark the paper as waiting, and move on. The paper stays in the coding queue. Data files that the authors send are processed in this stage like any other data. A single corrected value from the authors, or a published erratum, enters through the reconciliation record of S9, with its source.
2. List the eligible conditions from the main text. Extra conditions that appear only in a repository are not included automatically.
3. Match comparison data with a fixed hierarchy. Mine is: data from the same paper, then a source the paper names, then a project-wide bank of baselines. Finding no match is allowed. The row is kept and its effect size is left uncomputed.
4. Aggregate within independent units and write a per-paper summary file. Repeated rounds are not independent observations.

**Before moving on.** Counts, sample sizes and matches have been verified independently. The tracker keeps four states apart: materials reviewed, data available, preparation complete, coding run. Prepared does not mean coded.

### S8 AI coding

**Done by:** the AI executor under the codebook; code validates the response and writes the rows.
**In:** for each paper, the main PDF, supplements, the prepared data summary, the full codebook, the column template, the bank of comparison data and the entity cache. **Out:** per-paper coded rows in a fixed column template.

**Plan.** I used one paper per request and coded individual conditions. The memo records the inputs, output contract, pilot set, model settings, cost and rerun rules. It also specifies what scope the coder inherits, who resolves eligibility concerns and how to handle a report with no supported rows.

**Codebook.** The coding codebook described in Section 5.2.

**Prompts.** The system prompt and the paper prompt described in Section 5.3.

**Operate.** Pilot, clarify, version and freeze as in Section 5.4, then run. The executor returns one JSON object containing:

- the coded rows, each with exactly the template's columns;
- a short statement of which rows have enough information for an effect size;
- notes that justify every judgment-based moderator;
- the conditions it skipped, each with the criterion that failed;
- warnings and unresolved items;
- a self-check against the codebook.

Retain eligible observations even if statistics are missing. Enter `null` for missing values and explain the gap. The executor never computes effect sizes. If all components were skipped, identify each component and the evidence for skipping it. Report a possible eligibility error without changing the inclusion list.

The runner preserves the raw response and reports token usage. A separate step validates the JSON and exports the rows. Check a suspected error against the source, rule, response and export. If a parser or validator caused it, fix the program and replay the saved reply. Preserve the first check. A truncated response needs a documented technical remedy. Never fill in missing rows by hand.

**Before moving on.** Account for each report in the queue. Verify its rows or record the evidence, authority and reason for an approved zero-row disposition. Keep incomplete cases pending. A blank return alone cannot establish that nothing qualified.

### S9 AI cross-validation of coding

**Done by:** an AI auditor from a different vendor where feasible, a second blinded AI adjudicator, and the researcher for a restricted adjudication.
**In:** the frozen review frame, sources and rules. **Out:** a result for each target, a disposition for each material concern and a record of authorized corrections.

**Plan.** I froze the rows that would feed the analysis, with effect-size fields blank and hidden. I checked effect inputs, the pairing of rows and calculation paths, and moderators. Specify who can independently assess each kind of issue and who may authorize a change. Reviewers flag problems without editing records or changing eligibility.

**Codebook.** Give each material concern an ID. Record the target, source, applicable rule and proposed change if the evidence supports one. A possible omission can be identified by its source and comparison even when no row exists. An unresolved question, a grouping problem or a program flag needs a disposition even without a replacement value.

**Prompts.** Show the auditor the sources, rules and original rows. Give the adjudicator a neutral description of the scope, the same materials and the current values where present. Withhold the first reader's proposal, evidence and rationale. Both readers use the same production rules. Keep worked answers out of the review packets.

**Operate.** Route each substantive issue for independent verification. Under the blinded procedure I used, the adjudicator can support the current coding, identify a correction, or explain an ambiguity. Agreement requires the same targets and typed values, or the same operation on the same rows. Record a ruling with its evidence when the proposal is one-sided, readings differ or evidence is ambiguous. Keep unresolved issues open. Never retry a valid answer to select a preferred result.

**Corrections.** The project may authorize reconciliation in S9 or recoding under a revised rule. For a rule gap, clarify it generally, version it and check all affected records. Preserve earlier answers. Keep the original version for unaffected records after verifying compatibility. Corrections from authors and published errata enter the same evidence trail.

For a field change, save the old and new values. For an addition, removal, split or merge, save the source, exact operation and a mapping between old and new row IDs. Keep retired IDs and give new rows fresh IDs. Code applies authorized decisions to a new table and verifies dependent links. Reviewers never overwrite the original.

**Before moving on.** Check every target and match the issue list against the independent findings and decisions. Mark unresolved results explicitly. They cannot count as verified.

### S10 Master table and effect sizes

**Done by:** code.
**In:** the per-paper outputs and the confirmed corrections. **Out:** one table with stable row identifiers and computed effects.

**What I do.** Code builds the master table from the per-paper outputs. Each row receives a stable identifier from a registry. Normal builds are read-only and fail if they meet an unregistered row; allocating new identifiers requires an explicit flag; retired identifiers are never reused. A deterministic engine computes the effect sizes. Mine has three paths: means and standard deviations, event counts, and a reported paired test statistic. All 84 studies in my project were coded. Of these, 63 contributed 870 effect sizes. The other 21 remain in the study inventory, but none of their comparisons met the data and matching requirements for calculating an effect size.

**Before moving on.** Every effect is recomputed by a separately written script from the stored inputs. Pooled results are cross-checked in a second statistical package, which is part of S11.

### S11 Analysis and statistical validation

**Done by:** code.
**In:** the frozen master table and nothing else. **Out:** results, robustness checks, and independent numerical checks.

**What I do.** Alongside the main analysis I run checks that ask whether a conclusion depends on a construction choice: dependence among effects from the same paper, alternative ways of constructing effect sizes and moderators, sensitivity to the source of comparison data, publication-bias diagnostics, and design power.

**Before moving on.** Each block ends with an independent numerical check of the reported values.

### S12 Release and reproduction

**Done by:** code.
**In:** every completed stage. **Out:** immutable releases, pointers, and one command that rebuilds the results offline.

**What I do.** Each completed stage is saved as a dated, immutable release with a manifest of hashes. A release can be a copy of the files, or an inventory of their hashes in place, which avoids duplicating a large project inside a synchronized folder. An inventory records hashes, not contents: it shows whether a file still is what it was, and the project's history in a version-control system, or an archived copy, is what brings an earlier state back. A `CURRENT` file names the active release, and an activation record documents what changed in the working copies. The project status file records completed work as complete and does not attach inferred next steps.

**Before moving on.** One command copies the formal inputs to a fresh location, switches off network access, and rebuilds the results from the saved responses. Software environments and disposable caches live outside synchronized folders.

## 7. Rules that apply to every audit

**Blinding.** Screening auditors receive the source and rules without the original decision, reason, rank, batch, keyword flags or downstream results. Coding auditors see the source, rules and coded rows without the executor's reasoning or computed effects. For independent adjudication show the current values or a neutral source scope for a possible omission. Hide the first reader's suggested change, evidence and reasoning.

**Staged execution.** In my implementation auditors run in a fixed order with a checkpoint after each. The pauses exist to catch schema failures and provider errors before every reviewer has been paid for. They are not an opportunity to choose which records continue. No record may be added to or removed from the queue for the next reviewer.

**Technical failures.** Specify retry limits and costs in advance. In my implementation each invocation allows a finite batch of new attempts per unresolved item. Attempt numbers increase across invocations, the request stays unchanged, and there is no lifetime cap; the budget approved in the stage memo bounds the total, and attempts beyond it need a new approval. If a raw response contains several JSON objects, it is accepted only when exactly one passes every validation check. The raw response is always preserved.

**What a pass means.** For screening, no false exclusion was confirmed in the audited sample under the frozen rules for that snapshot. For coding, the checked records meet the rules in the domains reviewed. Checking supplied rows alone cannot establish that every eligible result was recorded.

## 8. What I report in the paper

- The executor and auditor models, their versions and settings, and the dates of the runs.
- The versions of the codebook and prompts, and where to find them.
- Which steps were deterministic and which used a model.
- For each validation: the sampling frame, strata, sample size, seed, stopping rule and result, including confirmed misses and confirmed corrections.
- The number of technical failures and how they were handled.
- The number and scope of human adjudications.
- Every rule change, with its timing relative to the results it could have affected.
- The command that rebuilds the results, and what it covers.
- What each validation does not establish.

## 9. Adapting RAES to another field

Replace the content: eligibility criteria, outcome map, codebook variables, comparison data, entity cache and screening rules. Keep the structure: the roles, the principles, the stage order, the four-step preparation of every AI step, the validation design and the release conventions. A reasonable first milestone in a new field is a codebook that survives a pilot of five to ten papers without a new clarification.

## 10. Limits

The validations are targeted checks, not proof of zero error. Auditors from different vendors can still share blind spots. Rule-based screening depends on the terms the rules look for, which is why S3 aims for recall and S5 audits the exclusions. Writing rules takes real effort before any paper is coded, and the approach pays off only when the literature is large or will be updated. Models change, so versions must be pinned and recorded. Copyrighted sources, and author-provided data unless the authors agree, cannot be shared, which limits how much of a run an outsider can repeat from scratch.

## Appendix A. Glossary

- **Codebook:** the versioned file that defines every variable, rule and output requirement.
- **Condition:** the unit of eligibility and coding, as the project's codebook defines it; in my project one experimental arm, role and outcome within a paper.
- **Executor:** the model that applies the codebook.
- **Auditor:** an independent model that checks a decision blind.
- **Cross-validation:** in this document, a blinded audit of a program's or a model's decisions by independent models. It is unrelated to k-fold cross-validation in machine learning.
- **Near miss:** a full-text exclusion that failed exactly one criterion.
- **False exclusion:** a record excluded at a stage where it should have been kept.
- **Snapshot:** one cumulative state of the search, with its own identifier and audit history.
- **Frozen frame:** the fixed set of rows or records a validation refers to.
- **Representative report:** the record that stands for a study in the tables; the other reports of the study stay linked to it.
- **Reconciliation record:** the file that keeps a confirmed correction with the value before and after, its evidence and its source; a correction reaches the table only through it.
- **Release:** an immutable, dated record of a completed stage: a copy of its files, or an inventory of their hashes.
- **Pointer:** the `CURRENT` file that names the active release.

## Appendix B. Folder conventions

```text
search/                  queries, exports, counts
screening/               screening rules, outputs, validation runs, same-study check
papers/<paper_id>/       input_pdf/, input_supplement/, input_author_data/, ai_output/
codebook/                versioned codebook files
prompts/                 system and paper prompts
templates/               column template
validation/              frozen frames, runs, reconciliation records
table_build/             registry, releases, activations
analysis/                scripts, releases, validation releases
archive/                 superseded material with manifests
CURRENT_STATUS.md        completed work and current scope
```

## References

Flemyng, E., Noel-Storr, A., Macura, B., Gartlehner, G., Thomas, J., Meerpohl, J. J., Jordan, Z., Minx, J., Eisele-Metzger, A., Hamel, C., Jemioło, P., Porritt, K., & Grainger, M. (2025). Position statement on artificial intelligence (AI) use in evidence synthesis across Cochrane, the Campbell Collaboration, JBI and the Collaboration for Environmental Evidence 2025. *Environmental Evidence*. https://doi.org/10.1186/s13750-025-00374-5 (co-published in the *Cochrane Database of Systematic Reviews*, *Campbell Systematic Reviews* and *JBI Evidence Synthesis*)

Lefebvre, C., Glanville, J., Briscoe, S., Featherstone, R., Littlewood, A., Metzendorf, M.-I., Noel-Storr, A., Paynter, R., Rader, T., Thomas, J., & Wieland, L. S. (2025). Chapter 4: Searching for and selecting studies. In J. P. T. Higgins, J. Thomas, J. Chandler, M. Cumpston, T. Li, M. J. Page, & V. A. Welch (Eds.), *Cochrane Handbook for Systematic Reviews of Interventions* (version 6.5.1). Cochrane.

Page, M. J., McKenzie, J. E., Bossuyt, P. M., Boutron, I., Hoffmann, T. C., Mulrow, C. D., et al. (2021). The PRISMA 2020 statement: An updated guideline for reporting systematic reviews. *BMJ*, 372, n71. https://doi.org/10.1136/bmj.n71

Robleto, E., & Shehadeh, L. A. (2025). Accelerating systematic reviews: A novel 1-wk screening protocol using rule-based automation with AI-assisted Python coding. *American Journal of Physiology-Heart and Circulatory Physiology*, 329(5), H1391–H1413. https://doi.org/10.1152/ajpheart.00374.2025

Thomas, J., Flemyng, E., Noel-Storr, A., et al. (2025). *Responsible use of AI in evidence SynthEsis (RAISE): Recommendations and guidance*. Open Science Framework. https://doi.org/10.17605/OSF.IO/FWAUD

This document is released under CC BY 4.0. See [LICENSE-docs.md](LICENSE-docs.md).
