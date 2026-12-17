# S3 Title and abstract screening, S4 Full-text screening

Goal: rule-based screens written from the criteria. Every record receives a decision and a reason; at full text, every criterion receives its own evidence. The criterion-level record is what the screening audit uses to find near misses.

## Ask

- For each criterion in `codebook/eligibility.json`: can it be decided from terms? Which terms or patterns support it, which terms block it, and is it checked at the title-and-abstract phase, the full-text phase or both?
- Which criteria cannot be decided from terms (for example whether a prompt steered the behaviour). They are left to the full-text reading, or to a model that screens under the criteria.
- How strict the title-and-abstract screen may be. The clarifications written in S0 decide it. "A record is kept when the abstract does not show ..." is the right default for recall, but a term screen can then exclude only explicit failures, and most records go on to the full text. Put the choice to the researcher with its cost: a lenient term screen and many full texts to retrieve; a stricter term screen, with its recall measured on known includes; or a model that screens under the criteria.
- Which tool extracts text from the PDFs, and its version. One tool for the whole project.
- Which papers the researcher already knows should be included. They are the first test of the rules. In Audit Mode, use independent cases only. Never use the audited list to tune the rules.

## Write

- `screening/screening_rules.md` from `assets/screening/screening_rules.md`: one row per criterion, the decision logic of each phase, the checks before a run, the version log.
- The `CRITERIA` table at the top of `screening/screen_rules_template.py` (copied from `assets/screening/`): one entry per criterion with the same IDs as the eligibility file. The program's example entries are only an illustration; replace them.

## Writing the rules

- Besides whole-word terms, the program takes patterns (`any_of_regex`, `none_of_regex`), blocking terms that count only in the title (`title_none_of`, for example "systematic review"), and a check on a field of the record (`field` with `field_any_of`, for example the language). A record without an abstract is kept for the full text.
- The first failed criterion is the reason the PRISMA flow reports. Put the criteria about the type of report first, and treat the reason of every exclusion as an output that must be right, not only the decision.
- Full-text rules written from the criteria alone are usually wrong, because a full text also talks about other studies: "randomized" for a cited trial, depression in the discussion, an age range from a background sentence. Give the full-text phase its own table (`CRITERIA_FT`) and tie each term to the report's own study: its entry criteria, its allocation, its outcome measures. The table lists every criterion, and the program checks the IDs; a criterion the full text does not check keeps an entry whose `check_at` leaves out `ft`.
- Text extracted from PDFs splits words at line breaks ("ran- domized") and ends "sentences" at the period of "et al."; allow for both in the patterns.
- Develop full-text rules on papers you have read. After a revision, match records by stable ID. Check which entered or left the retained set and which kept the same decision but changed reason or failed criteria. Separate changes in available material from changes in rules. Equal counts can conceal substitutions.

## Run

- Title and abstract: `python screening/screen_rules_template.py ta records.csv --output <new folder>`. The records file is the export from S2, with the columns `record_id`, `title`, `abstract`.
- Full text: `python screening/screen_rules_template.py ft records.csv --after-ta <ta folder>/decisions.csv --texts <folder of record_id.txt files> --output <new folder>`. It screens the records kept at the first phase, checks that the first phase covered exactly this records file (every `record_id`, and the input hash in the run's `summary.json`, which has to be next to the decisions file), and stops if any record lacks its text. Records that the title-and-abstract audit confirmed enter from a frozen list passed with `--after-ta-audit`; the title-and-abstract decisions stay as they are. A record whose full text truly cannot be obtained is listed, one identifier per line, in a file passed with `--not-retrieved`; the program skips it and lists it in `summary.json`, so that it is reported as not retrieved, not as excluded.
- For a revision on the same records file, add `--compare-with <previous run directory>`. Inspect `changes.csv` for entries, exits, changed reasons and changes of frame or availability. Compare evidence for each changed ID. A change of file or source version needs a separate, documented input comparison.

## Retrieving the full texts

- Decide before retrieval starts how far it goes: every kept record, or a cap the researcher sets, or a model-based pre-screen that lowers the number. Run a small pilot first and report the yield and the time per record.
- Routes, in this order: an open-access interface meant for programs (for example the REST interface of Europe PMC, which returns open-access full texts as XML); the researcher's library access, by DOI; then one web search per remaining record for a legitimate copy (a repository, the publisher's open version). Website links that are meant for readers often refuse programs.
- A script stops at the first refusal from a server. It does not send the remaining requests.
- Keep a retrieval log: the record, the route, the source address, the file's SHA-256, or the reason for failure. Records that stay without a full text go into the not-retrieved list.
- In a browser driven by a model, the researcher signs in, never the model; a download dialog of the operating system cannot be closed by the model, so save files through the page where possible; after every reconnection of the browser, check that it is still the researcher's intended browser before opening anything.

## Check before moving on

- Check the known relevant papers selected independently for the pilot. The target review’s published selections stay hidden until comparison in Audit Mode.
- Title-and-abstract phase: the goal is recall; a record is excluded only when a criterion checked at that phase clearly fails. Full-text phase: every criterion must be supported.
- Keep the decision, reason and version for every record. Give each rule revision a new version. Preserve the earlier output, the old and new reasons for affected records, and the evidence used to check each change.

## When a decision turns out wrong

- Before coding, specify who verifies proposed inclusions and how eligibility concerns are handled later. S5 checks exclusions. For each inclusion check, record the criterion evidence and who read it. A rule author's own review is a self-check. If the plan assigns an eligibility check during coding, send any concern and its source to the designated reviewer. The coding model cannot silently remove a report.
- Resolve a possible screening error under the project's eligibility policy. Keep the original decision and the evidence for any ruling. If a screening rule needs correction, make the smallest general revision, version it and rerun the affected screen. Update the eligibility clarifications if the criterion changed. Code regenerates the included set. A missing statistic alone does not overturn eligibility.
- The title-and-abstract rules stay frozen once the full-text stage has started, because changing them changes the input of every later stage. A record that the title-and-abstract audit confirms goes onto a frozen list that the full-text screen reads as additional input (`--after-ta-audit` in the template program).
- When testing a revised rule, do not require that earlier exclusions stay excluded. An exclusion that nobody has read is not known to be right.

## If a model screens instead of code

Prepare it as an AI step (`ai-step-order.md`): the eligibility file is the codebook, and the prompts in `assets/validation/screening/` are a starting point for the screening prompts. The audit in S5 is the same in both cases.

## Watch for

- Removals by document type belong to S2, not to the screening program.
- A missing full text is a preparation problem, not a screening decision.
