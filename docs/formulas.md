# BNJBR Formulas

## 1. Dimension aggregation

For a paper `p` and dimension `d`, reviewer scores are aggregated by confidence weighting:

```text
score(p,d) = sum_i confidence(i,p,d) × raw_score(i,p,d) / sum_i confidence(i,p,d)
```

## 2. Scientific merit score

Default dimensions and weights are read from `config.json`:

```text
novelty
significance
method_rigor
evidence_strength
reproducibility
validation_depth
interpretation_discipline
presentation_quality
```

```text
scientific_merit(p) = weighted_sum(scientific_dimensions)
```

## 3. Journal/profile fit score

Fit is not scored against a revealed real journal name. It is scored against an anonymous Journal Profile J0 or, if J0 is absent, against the current comparator-pool style with an explicit uncertainty note.

Default dimensions:

```text
topic_fit
article_type_fit
method_route_fit
journal_profile_fit
narrative_appeal
interpretation_discipline
```

```text
journal_profile_fit_score(p) = weighted_sum(fit_dimensions)
```

## 4. Comparator weights

Comparator weights combine recency, journal relation, topic similarity, article-type similarity, and evidence level:

```text
w(p) = year_weight × journal_relation_weight × topic_weight × type_weight × evidence_level_weight
```

Evidence-level defaults:

```text
full_text = 1.00
abstract_only = 0.70
metadata_only = 0.40
```

## 5. Weighted percentile

For target score `s_t` and comparator scores `s_j`:

```text
percentile = 100 × weighted_count(comparators below target) / weighted_count(all comparators)
```

Ties count as half.

## 6. Risk control

`publication_risk` is higher-is-worse. The script converts it to:

```text
risk_control = 10 - publication_risk
```

## 7. Submission readiness

Default:

```text
readiness =
  0.40 × scientific_percentile
+ 0.30 × journal_profile_fit_percentile
+ 0.15 × 10 × revision_feasibility
+ 0.15 × 10 × risk_control
```

## 8. Formal evaluation gate

A run is formal only if all required gates pass:

```text
valid_comparator_count >= minimum_comparators
full_text_scored_comparator_count >= minimum_comparators
reviewer_agent_count >= minimum_reviewer_agents
score_completeness >= minimum_score_completeness
overall_agent_agreement >= minimum_formal_agreement
deid_gate_status == passed
```

Otherwise the run is exploratory.


## 9. Formula display in HTML

The HTML inspection portal renders the active formulas directly from `config.json`, including scientific dimension weights, journal/profile fit weights, readiness weights, evidence-level weights, and formal gate thresholds. This is intended to make the scoring model transparent to human users reviewing an agent-run workflow.
