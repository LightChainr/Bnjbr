# Changelog

## 1.3.1 - 2026-07-05

- packaged BNJBR as a publishable local open-source repository
- added repository metadata files and validation-facing documentation
- added explicit method overview and limitations documents
- added a draft retrospective external evaluation protocol
- added tests for de-identification gate, comparator coverage, full-text gate, low-agreement downgrade, and output schema
- tightened aggregator input validation for missing columns, missing dimensions, unknown paper IDs, and insufficient reviewer-agent coverage

## 1.3.0 - 2026-07-05

- raised default comparator target to 10 with minimum 6
- enforced evidence-level labeling: `full_text`, `abstract_only`, `metadata_only`
- added formal gate requiring at least 6 scored `full_text` comparators
- added comparator-pool composition reporting and sensitivity analyses
- added bilingual HTML result portal generation
- added controller-only private selection notes schema
