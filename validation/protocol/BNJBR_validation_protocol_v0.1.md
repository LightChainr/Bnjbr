# BNJBR Validation Protocol v0.1

## Objective

Evaluate whether BNJBR can recover journal-tier and near-journal fit signals from already published OA papers under blinded retrospective conditions.

## Primary question

Can BNJBR place a manuscript closer to its actual publication tier and journal neighborhood than simpler direct LLM judgment baselines?

## Non-objective

This protocol does not evaluate true acceptance probability or editorial decision prediction.

## Cohorts

1. Journal-tier recovery cohort
   - published OA papers from multiple journal tiers within a defined topic family
2. Journal-origin fit cohort
   - published OA papers with plausible neighboring journals in the same topic space
3. Overestimation-control cohort
   - papers likely to be overcalled by direct prestige-biased LLM assessment

## Inclusion rules

- OA full text available in HTML or PDF
- article type comparable within the cohort
- recent enough to fit the defined comparator window
- sufficient topic overlap for controlled benchmarking

## Exclusion rules

- non-OA papers without reproducible body-text access
- incomparable article types mixed into the same primary analysis
- comparator pools with fewer than 6 scored `full_text` comparators

## Comparator construction

- default target comparator count: 10
- minimum formal comparator count: 6
- priority order: target journal recent papers, then expanded years, then adjacent journals
- comparator records must include `evidence_level` and `cluster_tags`

## Blind-review safeguards

- retrieval-stage journal metadata remains controller-only
- anonymized dossier includes abstract plus body text only
- reviewers do not receive title, authors, affiliations, journal name, DOI, or controller notes
- de-identification attack is text-only and tool-free

## Endpoints

### Primary endpoints

- journal-tier recovery accuracy
- journal-origin fit recovery accuracy

### Secondary endpoints

- overestimation rate relative to direct unguided LLM evaluation
- agreement stability across repeated blind runs
- sensitivity of target percentile to leave-one-cluster-out analyses

## Baselines

- direct non-benchmarking LLM journal recommendation
- simplified comparator-based ranking without evidence-level handling

## Reporting rules

- report comparator-pool composition
- report evidence-level composition
- distinguish `formal_evaluation=true` from exploratory runs
- avoid acceptance-probability language

## Frozen items

The following should be fixed before main validation:

- dimension weights
- evidence-level weights
- minimum comparator threshold
- minimum `full_text` threshold
- minimum formal agreement threshold
- wording rules for strong percentile claims
