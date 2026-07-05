# BNJBR Aggregated Report

## 1. Quality gate

- Target paper ID: `P003`
- Target comparators: 10
- Minimum comparators for formal evaluation: 6
- Minimum reviewer agents: 3
- Valid weighted scored comparators: 6
- Scored full_text comparators: 6
- Reviewer agents found: 3
- Score completeness: 100.00%
- Formal evaluation allowed: True
- De-identification gate: passed
- Text-only identification confidence threshold: 0.70

Gate details:
- enough_comparators: True
- enough_full_text_comparators: True
- enough_reviewer_agents: True
- score_completeness_passed: True
- agreement_gate_passed: True
- deid_gate_passed: True
- minimum_reviewer_agents: 3
- minimum_score_completeness: 1.0

Warnings:
- Target comparator count 10 not reached; this run scored 6 comparators.

## 2. Target coordinates

- Scientific Merit Position: Lower-middle tier in this run
- Weighted Scientific Merit Percentile: 31.5
- Journal/Profile Fit Position: Lower-middle tier in this run
- Weighted Journal/Profile Fit Percentile: 31.5
- Submission Readiness Score: 43.4
- Publication Risk Level: Low
- Overall Agent Agreement: 1.00

## 3. Recommendation

Substantial revision or lower/adjacent journal tier should be considered.

## 4. Comparator pool composition and bias

- Retrieval mode: agent_led_auditable
- Selected tiers used in this run: primary, year_extended, adjacent_expanded
- Eligible pool comparators before score completeness filter: 6
- Scored comparators in main analysis: 6
- Scored full_text comparators: 6
- Target-journal comparators in scoring set: 4
- Direct-topic comparators in scoring set (topic_weight >= 0.85): 2
- Evidence mix in scoring set: {"full_text": 6, "abstract_only": 0, "metadata_only": 0}

Interpretation: comparator retrieval can be agent-led and non-deterministic in this workflow. Reliability should be judged by transparent inclusion notes, evidence levels, reviewer coverage, gate status, and human inspection of the run artifacts.

## 5. Scientific merit ranking

- 1. P001: 8.13
- 2. P006: 7.75
- 3. P002: 7.67
- 4. P003: 7.27 <- target
- 5. P004: 6.96
- 6. P005: 6.67
- 7. P007: 6.17

## 6. Journal/profile fit ranking

- 1. P001: 8.21
- 2. P006: 7.83
- 3. P002: 7.76
- 4. P003: 7.56 <- target
- 5. P004: 7.04
- 6. P005: 6.76
- 7. P007: 6.25

## 7. Dimension reliability

- article_type_fit: Kendall W=1.00, reliability=0.81
- evidence_strength: Kendall W=1.00, reliability=0.81
- interpretation_discipline: Kendall W=1.00, reliability=0.81
- journal_profile_fit: Kendall W=1.00, reliability=0.81
- method_rigor: Kendall W=1.00, reliability=0.81
- method_route_fit: Kendall W=1.00, reliability=0.81
- narrative_appeal: Kendall W=1.00, reliability=0.81
- novelty: Kendall W=1.00, reliability=0.81
- presentation_quality: Kendall W=1.00, reliability=0.81
- publication_risk: Kendall W=1.00, reliability=0.81
- reproducibility: Kendall W=1.00, reliability=0.81
- revision_feasibility: Kendall W=1.00, reliability=0.81
- significance: Kendall W=1.00, reliability=0.81
- topic_fit: Kendall W=1.00, reliability=0.81
- validation_depth: Kendall W=1.00, reliability=0.81

## 8. Sensitivity analyses

- only_target_journal: evaluable=False, remaining=4, full_text=4, merit=NA, fit=NA
- only_direct_topic: evaluable=False, remaining=2, full_text=2, merit=NA, fit=NA
- leave_one_cluster_out:adjacent_journal: evaluable=False, remaining=4, full_text=4, merit=NA, fit=NA
- leave_one_cluster_out:computational_mechanism: evaluable=False, remaining=4, full_text=4, merit=NA, fit=NA
- leave_one_cluster_out:direct_topic: evaluable=False, remaining=4, full_text=4, merit=NA, fit=NA
- leave_one_cluster_out:journal_target: evaluable=False, remaining=2, full_text=2, merit=NA, fit=NA
- leave_one_cluster_out:pf_meta: evaluable=False, remaining=3, full_text=3, merit=NA, fit=NA

## 9. Interpretation note

This report gives a blinded near-journal benchmark position, not a true acceptance probability. Percentile labels should be interpreted relative to the included comparator set and its evidence-level mix. If full_text comparator coverage, reviewer count, score completeness, or agreement is below threshold, the run is exploratory even when numeric scores are present.
