# Contributing

## Scope of contribution

This repository accepts contributions in four areas:

- workflow documentation
- prompt and template improvements
- scoring, validation, and visualization scripts
- reproducible validation datasets and analyses

## Before opening a change

1. State the problem precisely.
2. Identify whether the change affects:
   - blindness and context isolation
   - evidence-level handling
   - comparator selection logic
   - aggregation logic
   - result wording
3. If the change alters scoring behavior, update tests and the relevant docs together.

## Non-negotiable constraints

Contributions must preserve:

- separation between controller-only metadata and blind-review inputs
- explicit evidence-level labeling
- exploratory downgrade when `full_text` coverage is insufficient
- softer interpretation of percentiles as within-run positions only

## Pull request checklist

- update docs if behavior changed
- add or update tests if the scoring gate or schema changed
- keep examples clearly marked as toy or synthetic
- do not add proprietary manuscripts or non-OA comparator text

## Development commands

```bash
python3 -m unittest discover -s tests
python3 -m py_compile scripts/bnjbr_score.py scripts/bnjbr_render_portal.py
```
