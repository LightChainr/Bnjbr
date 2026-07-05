# BNJBR Output Schema

## 1. `comparator_pool.csv`

Required columns:

```csv
paper_id,is_target,year,year_delta,journal_relation,topic_weight,type_weight,inclusion_tier,evidence_level,source_url,cluster_tags,notes
```

Field meanings:

- `paper_id`: anonymous paper identifier
- `is_target`: `true` only for the target manuscript
- `year`, `year_delta`: publication year and distance from current evaluation year
- `journal_relation`: `target` / `adjacent_close` / `adjacent_moderate` / `supplemental` / `sensitivity_only`
- `topic_weight`: topical similarity, 0-1
- `type_weight`: article-type similarity, 0-1
- `inclusion_tier`: `primary` / `year_extended` / `adjacent_expanded` / `sensitivity_only` / `target`
- `evidence_level`: `full_text` / `abstract_only` / `metadata_only`
- `source_url`: OA article landing page, OA HTML, OA PDF, or local target manuscript path
- `cluster_tags`: semicolon-separated tags for sensitivity analysis, e.g. `journal_bmc_cmt;pf_meta;computational_mechanism;geng_2024`
- `notes`: concise inclusion rationale

Related config gates in `config.json`:

- `target_comparators`: default target comparator count, currently `10`
- `minimum_comparators`: minimum scored comparators for formal evaluation, currently `6`
- `minimum_reviewer_agents`: minimum distinct scoring agents required in `score_sheet.csv`, currently `3`

## 1b. `private_selection_notes.csv`

Private controller-only notes. This file must never be passed to de-identification or scoring agents.

```csv
paper_id,journal_name,journal_if,journal_scope_summary,inclusion_rationale,first_pass_subjective_assessment,evidence_level,source_url,cluster_tags
```

Field meanings:

- `paper_id`: anonymous paper identifier used across the run
- `journal_name`: real journal title, controller-only
- `journal_if`: impact factor or equivalent journal metric, controller-only
- `journal_scope_summary`: one- to two-sentence summary of the journal's topical scope
- `inclusion_rationale`: why this paper was selected into the comparator pool
- `first_pass_subjective_assessment`: controller-side early judgment; must not reach blind reviewers
- `evidence_level`, `source_url`, `cluster_tags`: mirrored operational fields for alignment with the public comparator pool

## 2. De-identification attack report JSON

Required keys:

```json
{
  "paper_id": "P000",
  "reviewer_agent_id": "A1",
  "text_only_blind_rule": true,
  "potential_identifying_clues": ["..."],
  "guessability_assessment": "...",
  "re_identification_risk": "Low",
  "required_anonymization_revisions": [],
  "gate_decision": "Pass"
}
```

Allowed values:

- `re_identification_risk`: `Low` / `Medium` / `High`
- `gate_decision`: `Pass` / `Re-anonymize before scoring`

## 3. `bnjbr_metrics.json`

Core keys:

- `target_paper_id`
- `target_comparators`
- `minimum_comparators`
- `minimum_reviewer_agents`
- `evidence_level_weight_map`
- `valid_comparator_count`
- `full_text_scored_comparator_count`
- `formal_evaluation`
- `deid_gate_status`
- `selected_inclusion_tiers`
- `comparator_pool_composition`
- `aggregated_dimension_scores`
- `scientific_merit_scores`
- `journal_fit_scores`
- `risk_scores_higher_is_worse`
- `revision_feasibility_scores`
- `target_scientific_percentile`
- `target_journal_fit_percentile`
- `target_scientific_position_label`
- `target_journal_fit_position_label`
- `target_submission_readiness`
- `target_publication_risk_level`
- `kendalls_w_by_dimension`
- `dimension_reliability`
- `overall_agent_agreement`
- `sensitivity_analyses`
- `recommendation`
- `quality_gate_warning`

Notes:

- Numeric percentile keys remain numeric even when the report text uses softer labels such as `top tier / above all included comparators in this run`.
- `formal_evaluation=false` means the report must be interpreted as exploratory.
- `report_schema_version=1.3.1` adds stricter public documentation for reviewer-agent coverage and input validation.

## 4. Visualization outputs

Renderer outputs:

```text
results_portal.html
results_portal.zh.html
```

These are generated from the run directory by `scripts/bnjbr_render_portal.py`.
Presentation and section requirements are documented in `docs/visualization.md`.
