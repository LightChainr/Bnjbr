# BNJBR Scoring Dimensions

All dimensions use a 0–10 score except where noted. Higher is better for all dimensions except `publication_risk`, where higher means worse.

## Scientific quality

### novelty

How new the question, method, data combination, or finding is relative to the comparator pool.

### significance

Importance of the scientific or clinical question.

### method_rigor

Appropriateness and rigor of study design, statistical/computational methods, controls, and bias handling.

### evidence_strength

Whether the evidence supports the claims. Consider sample size, data quality, triangulation, robustness, and result consistency.

### reproducibility

Availability and clarity of data, code, parameters, protocols, and enough implementation detail.

### validation_depth

Depth of internal validation, external validation, experimental validation, sensitivity analyses, or independent replication.

### interpretation_discipline

Whether claims remain within the evidence. Penalize overclaiming, causal language from correlation-only designs, and unsupported generalization.

### presentation_quality

Clarity of narrative, figures, tables, structure, and transparency.

## Journal/Profile fit

Fit should be scored against the anonymous Journal Profile J0, if provided. Do not infer real journal prestige.

### topic_fit

How well the paper's topic fits J0 or the main comparator-pool topic.

### article_type_fit

Whether the article type matches J0's recent article pattern.

### method_route_fit

Whether the methodological route resembles what J0 typically publishes.

### journal_profile_fit

Overall fit to J0's evidence standard, scope, validation expectations, and editorial style. Earlier versions used `journal_preference_fit`; the aggregation script accepts it as an alias.

### narrative_appeal

Whether the paper has a coherent, compelling, journal-appropriate narrative without overstatement.

## Risk and revision

### publication_risk

Higher is worse. Consider obvious reviewer objections, missing validation, unsupported claims, irreproducibility, mismatch with J0, and ethical/statistical concerns.

### revision_feasibility

Higher means the paper's main weaknesses are fixable without fundamentally redesigning the study.
