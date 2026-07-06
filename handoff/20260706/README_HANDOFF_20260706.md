# BNJBR Project Handoff README

## 1. Project Identity

Project name:

- BNJBR validation project

Expanded form:

- Blinded Near-Journal Benchmarking Review validation workflow for presubmission manuscript assessment

Primary domain:

- computational biology
- bioinformatics

Current role of this package:

- a transfer-ready project bundle for a new agent batch
- intended for scaling tests beyond the current 9-paper representative layer

## 2. What This Project Is Trying to Do

This project builds and validates a local workflow for judging a manuscript
against nearby published comparators rather than relying only on direct model
prompting.

The central idea is:

- direct prompting can be overly optimistic, weakly anchored, and hard to audit
- comparator-based blinded review should be more interpretable and more stable

The workflow therefore compares three evaluation modes:

- direct full-text prompting
- deidentified direct prompting
- full BNJBR comparator-based blinded review

The current manuscript does not yet claim final benchmark superiority. It is a
protocol-and-calibration paper plus a representative direct-comparison layer.

## 3. Current Status

The project is already operational.

What has been completed:

- frozen protocol scaffold
- target-run structure
- dossier construction workflow
- deidentification gate logic
- blinded reviewer scoring workflow
- novelty review packet workflow
- cross-target aggregation
- representative direct-comparison layer
- manuscript backbone
- rendered figures
- DOCX draft

What is not yet complete:

- larger retrospective cohort
- final validation statistics
- citation-complete submission manuscript
- release-grade one-command rebuild pipeline for all final assets

## 4. Current Evidence Layer

The project currently includes 9 representative targets.

These 9 are distributed across:

- initial calibration block
- multi-omics prediction / biomarker modeling
- software / database / web-server tools

These 9 should be treated as locked anchors for continuity.

They are useful for:

- checking whether the workflow runs end to end
- checking whether direct full-text vs deidentified direct differences persist
- checking whether mapping instability and article-type asymmetry remain visible

They are not enough for:

- final cohort-level overestimation claims
- robust subgroup statistics
- definitive manuscript conclusions about general performance

## 5. Top-Level Folder Guide

### `manuscript/`

Main manuscript assets.

Important files:

- `manuscript_v2.md`
- `figure_captions.md`
- `deliverables/BNJBR_manuscript_draft_v2.docx`
- `scripts/build_figures.R`
- `scripts/build_docx_draft.py`
- `tables/`
- `figures/`

Use this folder when:

- updating claims
- regenerating figures
- regenerating the DOCX draft
- preparing a new manuscript version

### `protocol/`

Frozen logic and methodological constraints.

Important files:

- `frozen_protocol_v0.1.md`
- `direct_llm_baseline_contract_v0.1.md`
- `journal_tier_definition.md`
- `predicted_tier_mapping_rules.md`
- `inclusion_exclusion_criteria.md`

Use this folder when:

- verifying scope rules
- preserving method continuity
- checking what may or may not be changed during expansion

### `cohort_registry/`

Cohort bookkeeping and candidate selection scaffolding.

Important files:

- `calibration_registry.csv`
- `pilot_paper_registry_template.csv`
- `calibration_selection_notes_20260705.md`

Use this folder when:

- expanding beyond the current 9 papers
- logging new candidate papers
- documenting inclusion and exclusion decisions

### `runs/`

Run artifacts for the initial calibration line.

Use this folder when:

- inspecting completed target packets
- extending the same run pattern to new papers
- tracing source artifacts behind manuscript claims

### `direction2_multiomics_prediction/`

Direction-specific materials for multi-omics prediction and biomarker modeling.

Contains:

- run directories
- execution board
- cross-target summary
- direction-specific README

### `direction3_software_resources/`

Direction-specific materials for software, databases, and web-server style
papers.

Contains:

- run directories
- execution board
- cross-target summary
- direction-specific README

### `direction4_ml_conference_venuefit/`

Supplementary branch.

Current rule:

- do not merge this into the main manuscript scope unless the new test batch is
  explicitly asked to evaluate conference-style portability

### `scripts/`

Project scripts for run bootstrapping and aggregation.

Important files:

- `bootstrap_target_run.py`
- `materialize_run_dossiers.py`
- `merge_reviewer_outputs.py`
- `summarize_profile_reruns.py`

Use this folder when:

- creating new runs
- materializing dossiers
- merging reviewer outputs
- summarizing rerun behavior

## 6. Main Manuscript State

Current main manuscript:

- `manuscript/manuscript_v2.md`

Current DOCX draft:

- `manuscript/deliverables/BNJBR_manuscript_draft_v2.docx`

Current manuscript message:

- the engineering workflow is real and reproducible
- the workflow already supports a representative direct-comparison layer
- deidentification helps, but only partially
- some interpretation rules still need calibration
- the current 9-paper layer is not the final validation cohort

## 7. What Must Be Preserved

The new agent batch should preserve:

- the frozen protocol framing
- the current 9-paper anchors
- the existing project directory logic
- the distinction between manuscript-facing language and engineering shorthand

Avoid:

- starting a parallel project tree
- replacing the 9 anchors unless there is a documented reason
- rewriting manuscript claims before updating the evidence base
- mixing the supplementary direction into the manuscript without explicit scope
  control

## 8. Main Handoff Goal

Primary objective for the next batch:

- expand the current representative 9-paper layer into a materially larger
  cohort

Recommended cohort size:

- minimum: 24 total papers
- preferred: 30 to 36 total papers

This means:

- retain the current 9 anchors
- add 15 to 27 new papers

Recommended allocation of new papers:

- initial calibration-like computational methods: add 4 to 6
- multi-omics prediction / biomarker modeling: add 6 to 10
- software / database / web-server tools: add 5 to 8

## 9. Required Testing Questions

The next batch should explicitly test:

1. Does the workflow remain operationally stable beyond 9 papers?
2. Does the deidentification penalty persist at larger scale?
3. Does the mapping instability remain concentrated in calibration-style papers,
   or does it generalize?
4. Does software/resource article-type asymmetry remain visible after expansion?
5. Do current manuscript claims still hold after larger-cohort regeneration?

## 10. Recommended Execution Plan

### Stage 1. Anchor audit

- inspect the 9 existing representative targets
- confirm they remain the locked anchor set
- note any artifact gaps before expansion

### Stage 2. Cohort expansion

- extend `cohort_registry/`
- log candidate papers and rationale
- maintain article-type balance across directions

### Stage 3. Run materialization

- create new run directories following the existing structure
- materialize comparator pools and dossiers
- ensure deidentification-safe artifacts are produced for each target

### Stage 4. Evaluation expansion

For each added paper, run:

- direct full-text prompting
- deidentified direct prompting
- full BNJBR review

### Stage 5. Aggregation

- merge new outputs into cross-target summaries
- update manuscript tables
- update figure data sources
- regenerate visual assets

### Stage 6. Claim revision

- check whether the enlarged cohort strengthens or weakens current conclusions
- draft a new manuscript version only after regenerated evidence is available

## 11. Expected Deliverables From the Next Agent Batch

- expanded cohort registry
- new run directories for added papers
- updated cross-target consistency summaries
- expanded direct-comparison outputs
- regenerated figures and tables
- revised manuscript draft, likely `manuscript_v3.md`
- short validation memo summarizing what changed after scaling

## 12. Practical Cautions

- Do not confuse the current representative layer with final validation.
- Do not over-interpret the current 9-paper direct-comparison statistics.
- Keep internal shorthand in run artifacts if useful, but prefer descriptive
  language in manuscript-facing outputs.
- If a rule must change, document the change explicitly rather than silently
  drifting from the frozen protocol.

## 13. Immediate First Task

If the new batch needs one starting instruction, use this:

- Expand the BNJBR project from the current 9 locked representative targets to
  a 24- to 36-paper cohort while preserving protocol continuity, then rebuild
  the manuscript evidence layer and reassess all manuscript claims.
