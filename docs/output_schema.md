# BNJBR Output Schema

## 1. Admin comparator pool CSV

This file is for the controller and aggregation script. Do **not** show it to reviewer agents.

Required columns:

```csv
paper_id,is_target,year,year_delta,journal_relation,topic_weight,type_weight,inclusion_tier,evidence_level,source_url,cluster_tags,similarity_to_target,high_similarity_flag,similarity_basis,notes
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
- `similarity_to_target`: 0-1 agent-estimated closeness to the target manuscript
- `high_similarity_flag`: `none` / `highly_similar` / `near_duplicate` / `same_dataset_or_cohort` / `same_method_pipeline` / `needs_human_check`
- `similarity_basis`: admin-only rationale for high-similarity or near-duplicate status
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
candidate_id,query_or_source,agent_search_step,screening_decision,reason,evidence_level,source_url,similarity_to_target,high_similarity_flag,similarity_basis,human_checked
```

This is an audit trail, not a strict reproducibility claim. It must also record whether the retrieval agent detected highly similar, near-duplicate, same-dataset/cohort, or same-method-pipeline papers.

## 4. De-identification attack report JSON

Required keys:

```json
{
  "paper_id": "P000",
  "reviewer_agent_id": "A1",
  "attack_scope": "no_tool_text_only",
  "external_tool_use_prohibited": true,
  "text_only_blind_rule": true,
  "potential_identifying_clues": ["..."],
  "guessability_assessment": "...",
  "identified_review_paper": false,
  "identification_confidence": 0.0,
  "most_likely_identity_text_only": "",
  "re_identification_risk": "Low",
  "required_anonymization_revisions": [],
  "gate_decision": "Pass"
}
```

Allowed values:

- `attack_scope`: `no_tool_text_only`
- `external_tool_use_prohibited`: `true`
- `text_only_blind_rule`: `true`
- `re_identification_risk`: `Low` / `Medium` / `High`
- `identified_review_paper`: `true` if the no-tool attack agent can identify or high-confidence guess the review-use paper from text alone
- `identification_confidence`: 0-1 confidence for text-only identification
- `most_likely_identity_text_only`: optional text-only identity guess; leave empty if no reliable guess
- `gate_decision`: `Pass` / `Re-anonymize before scoring`

This gate must not use external retrieval. Search-assisted retrievability may be reported separately, but it is not the primary de-identification gate.

## 5. Score sheet CSV

```csv
paper_id,dimension,agent_id,score,confidence,rank,reason,revision_implication
```

Required dimensions are defined by `config.json`. Current recommended fit dimension is `journal_profile_fit`. Older `journal_preference_fit` is accepted as an alias by the aggregation script.


## 6. Novelty assessment CSV

Required from each reviewer agent for human inspection, but not currently used by the aggregation formula unless the user chooses to analyze it separately.

```csv
paper_id,agent_id,novelty_category,novelty_strengths,novelty_limitations,closest_comparator_logic,confidence
```

Allowed `novelty_category` values:

```text
breakthrough
substantial_increment
moderate_increment
minor_increment
unclear_or_insufficient_information
```

## 7. `bnjbr_metrics.json`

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
