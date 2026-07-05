# BNJBR Output Schema

## 1. Admin comparator pool CSV

This file is for the controller and aggregation script. Do **not** show it to reviewer agents.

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
- `source_url`: admin-only source URL or local path
- `cluster_tags`: semicolon-separated tags for sensitivity analysis
- `notes`: admin-only inclusion rationale

## 2. Reviewer packet index CSV

This file may be shown to reviewer agents.

```csv
paper_id,year_or_bucket,article_type,evidence_level,dossier_path,topic_cluster,method_cluster
```

It must not include `is_target`, source URLs, true journal names, journal_relation, or admin notes.

## 3. Retrieval decision log CSV

Optional but recommended for transparency:

```csv
candidate_id,query_or_source,agent_search_step,screening_decision,reason,evidence_level,source_url,human_checked
```

This is an audit trail, not a strict reproducibility claim.

## 4. De-identification attack report JSON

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

## 5. Score sheet CSV

```csv
paper_id,dimension,agent_id,score,confidence,rank,reason,revision_implication
```

Required dimensions are defined by `config.json`. Current recommended fit dimension is `journal_profile_fit`. Older `journal_preference_fit` is accepted as an alias by the aggregation script.

## 6. `bnjbr_metrics.json`

Core keys:

- `target_paper_id`
- `retrieval_mode`
- `retrieval_reproducibility_note`
- `target_comparators`
- `minimum_comparators`
- `minimum_reviewer_agents`
- `minimum_score_completeness`
- `valid_comparator_count`
- `full_text_scored_comparator_count`
- `formal_evaluation`
- `quality_gate_details`
- `score_completeness`
- `deid_gate_status`
- `selected_inclusion_tiers`
- `comparator_pool_composition`
- `aggregated_dimension_scores`
- `scientific_merit_scores`
- `journal_profile_fit_scores`
- `risk_scores_higher_is_worse`
- `risk_control_scores`
- `revision_feasibility_scores`
- `target_scientific_percentile`
- `target_journal_fit_percentile`
- `target_submission_readiness`
- `target_publication_risk_level`
- `overall_agent_agreement`
- `sensitivity_analyses`
- `recommendation`
- `quality_gate_warnings`

`formal_evaluation=false` means the report must be interpreted as exploratory.
