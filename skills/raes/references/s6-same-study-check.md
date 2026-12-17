# S6 Same-study check

Goal: link search records to reports, reports to the studies they describe, and results to the samples they use. A report can contain several studies. A study can appear in several reports. Preserve all sources and use the codebook's precedence rule when they overlap.

## Ask

- Which signals identify the same study: title similarity, author lists, similarity and relative length of the full texts, identifiers. Which thresholds.
- How to identify distinct experiments or cohorts within a report, link shared samples and controls across reports, and choose a representative for each study. One report may serve as the representative for more than one study.
- How an unclear pair is confirmed: from the sources, with the evidence written down.

## Write

`screening/SAME_STUDY_RULE.md`: document the signals, thresholds, representative rule and version. Save the links between records, reports, studies and sample IDs. Give the relevant chapter, experiment or page range for each link and flag partial or uncertain overlap.

## Check before moving on

- Account for every included record and every eligible study component. Check links in both directions. For example, if a report covers studies A and B and another repeats A, retain both studies and both sources for A. Reuse shared observations only once and mark dependent comparisons for analysis.
- If a threshold changes, the earlier result is kept and the new rule is rerun on all pairs. No pair is merged by hand: the researcher confirms an unclear pair from the sources, writes the evidence down, and the program applies the confirmation.
