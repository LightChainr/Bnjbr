# Changelog

## 1.4.2-similarity-novelty-formulas

This revision implements three workflow clarifications requested for agentic use.

### Changed

- De-identification gate now explicitly blocks scoring when the no-tool text-only attack agent can identify or high-confidence guess the review-use paper. Such cases must be returned for re-anonymization before scoring.
- Retrieval Agent prompt and templates now require a high-similarity / near-duplicate check after retrieval, including same-dataset/cohort and same-method-pipeline flags.
- Reviewer Agent prompt now requires a separate per-paper novelty assessment CSV from each scoring agent, in addition to numeric novelty scores.
- HTML inspection portal now displays the active scoring formulas and evidence-level weights from `config.json` / `bnjbr_metrics.json`.
- HTML inspection portal now renders retrieval similarity flags and reviewer novelty assessment artifacts when present.

## 1.4.1-text-only-deid-gate

This revision tightens the de-identification gate definition.

### Changed

- Defines the primary de-identification gate as `no_tool_text_only`.
- Clarifies that the attack agent must not use web search, literature databases, DOI/URL lookup, code repositories, registries, accession lookup, original files, retrieval logs, or admin metadata.
- Clarifies that search-assisted retrievability is not, by itself, a failure of the primary BNJBR de-identification gate.
- Adds `docs/deidentification_gate.md`.
- Adds `attack_scope` and `external_tool_use_prohibited` fields to de-identification report templates.
- Scoring script now rejects primary de-identification reports that are not marked as no-tool text-only gates.

## 1.4.0-agentic-auditable

This revision aligns BNJBR with its intended use in Codex/Claude Code-style agentic environments.

### Changed

- Reframed comparator retrieval as `agent_led_auditable` rather than strict reproducible systematic search.
- Clarified that BNJBR is a reference workflow for human-inspectable presubmission benchmarking, not an acceptance-probability predictor.
- Split fully blinded scientific quality scoring from anonymous `Journal Profile J0` fit scoring.
- Replaced `journal_preference_fit` with `journal_profile_fit`; the scorer still accepts the old name as an alias.
- Clarified procedural blinding vs technically enforced isolation.
- Rewrote the HTML renderer as a simpler inspection portal that never hard-codes outcomes or links to missing files.

### Added

- `templates/admin_comparator_pool.csv`
- `templates/reviewer_packet_index.csv`
- `templates/retrieval_decision_log.csv`
- `templates/journal_profile_template.md`
- `minimum_reviewer_agents` and `minimum_score_completeness` config fields
- score completeness checks
- reviewer-agent count gate
- target-matched de-identification report check
- quality gate details and warnings in `bnjbr_metrics.json`

### Fixed

- README path now uses `bnjbr`, not `bnjbr_skill`.
- Readiness weights are synchronized across config, formulas, and scorer.
- Overall agreement dimensions are de-duplicated.
- Missing/invalid score columns and out-of-range scores now raise clear errors.
- The toy example expected outputs were regenerated with the updated scorer.
