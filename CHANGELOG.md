# Changelog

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
