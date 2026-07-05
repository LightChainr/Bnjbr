# BNJBR

BNJBR is a presubmission, author-side, blinded near-journal benchmarking workflow for relative manuscript-journal fit assessment. It does not predict acceptance probability or replace peer review.

中文定位：

> BNJBR 是一个投稿前、作者侧、盲法近刊基准评审流程，用于评估稿件相对期刊适配度、风险与修改优先级；它不预测接收概率，也不替代同行评审。

## What this repository contains

This repository packages BNJBR as a reproducible local workflow with:

- a Codex skill under [`skill/`](skill/)
- prompt templates under [`prompts/`](prompts/)
- scoring and visualization scripts under [`scripts/`](scripts/)
- schemas and controller templates under [`templates/`](templates/)
- scoring rubric under [`rubrics/`](rubrics/)
- toy example inputs and expected outputs under [`examples/`](examples/)
- validation materials under [`validation/`](validation/)

## Core design constraints

BNJBR is built around five hard constraints:

1. Comparator papers are selected from the target journal and adjacent journals, with recent and topically close papers prioritized.
2. The target manuscript is mixed into the pool under anonymous paper IDs.
3. Retrieval, de-identification, de-identification attack, and scoring are context-isolated stages.
4. Reviewer agents only receive objective anonymized text, not journal names, IF, selection rationale, or controller notes.
5. Strong conclusions are blocked when evidence quality, comparator coverage, or agent agreement is insufficient.

## Blindness and isolation model

The workflow separates public blind-review material from controller-only metadata:

- [`templates/comparator_pool.csv`](templates/comparator_pool.csv): operational comparator pool used by the workflow
- [`templates/private_selection_notes.csv`](templates/private_selection_notes.csv): controller-only journal IF, journal scope, inclusion rationale, and first-pass subjective notes

`private_selection_notes.csv` must never be passed to:

- de-identification agents
- de-identification attack agents
- reviewer/scoring agents

This is not optional. The scoring packet must contain only anonymized objective manuscript text plus neutral run metadata required for scoring.

## Evidence model

Each comparator must be labeled with one of three evidence levels:

- `full_text`
- `abstract_only`
- `metadata_only`

Two controls are enforced:

1. Formal evaluation requires at least 6 scored `full_text` comparators.
2. Comparator weights are reduced for lower-evidence records.

If the workflow cannot reach 6 scored `full_text` comparators, the run is downgraded to exploratory even if numeric scores are produced.

## Repository layout

```text
bnjbr/
  README.md
  LICENSE
  CITATION.cff
  CODE_OF_CONDUCT.md
  CONTRIBUTING.md
  CHANGELOG.md
  pyproject.toml
  skill/
  prompts/
  templates/
  rubrics/
  docs/
  scripts/
  examples/
  tests/
  validation/
```

## Quick start

1. Prepare a run directory with:
   - `config.json`
   - `comparator_pool.csv`
   - `score_sheet.csv`
   - one or more de-identification attack reports in JSON
2. Aggregate:

```bash
python3 scripts/bnjbr_score.py \
  --config examples/example_config.json \
  --comparators examples/example_comparator_pool.csv \
  --scores examples/example_score_sheet.csv \
  --deid-report examples/example_deid_attack_report.json \
  --out /tmp/bnjbr_example_out
```

3. Render HTML portals:

```bash
python3 scripts/bnjbr_render_portal.py \
  --run-dir /tmp/bnjbr_example_out
```

## Output interpretation

BNJBR reports:

- relative scientific position in the included comparator set
- relative journal-fit position in the included comparator set
- publication-risk summary
- revision priority
- uncertainty, agreement, and sensitivity analyses

BNJBR does not report:

- true acceptance probability
- editorial decisions
- counterfactual submission outcomes

Use percentile language as within-run relative positioning only.

## Documentation map

- Method overview: [`docs/method_overview.md`](docs/method_overview.md)
- Model rationale: [`docs/model_rationale.md`](docs/model_rationale.md)
- Output schema: [`docs/output_schema.md`](docs/output_schema.md)
- Visualization: [`docs/visualization.md`](docs/visualization.md)
- Limitations: [`docs/limitations.md`](docs/limitations.md)
- Validation protocol index: [`docs/validation_protocol.md`](docs/validation_protocol.md)
- Full validation protocol draft: [`validation/protocol/BNJBR_validation_protocol_v0.1.md`](validation/protocol/BNJBR_validation_protocol_v0.1.md)

## Development status

Current repository version: `1.3.1`

This release is intended as a reproducible workflow release. The recommended validation path is:

1. publish the workflow and its schemas
2. run retrospective external evaluation on published papers
3. evaluate recovery of journal tier and near-journal fit
4. only then write a method and validation paper

## Testing

Run the local test suite with:

```bash
python3 -m unittest discover -s tests
```

The tests cover:

- de-identification gate enforcement
- minimum comparator gate
- minimum `full_text` comparator gate
- low-agreement downgrade
- output schema surface

## License

Released under the MIT License. See [`LICENSE`](LICENSE).
