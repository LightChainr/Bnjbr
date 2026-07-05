# BNJBR Visualization Method

## 1. Goal

BNJBR 可视化的目标不是做宣传页，而是把一次盲法近刊基准评审的全过程整理为可检查、可追溯、可点击的本地记录页。

默认风格：

- 冷淡、低饱和、投稿系统后台感
- 以表格、状态条、分步区块为主
- 优先可核查性，不追求装饰性

## 2. Standard output artifacts

For one BNJBR run directory, the renderer should generate:

```text
results_portal.html
results_portal.zh.html
```

These are bilingual local HTML portals for in-app browser or direct file opening.

## 3. Renderer

Use:

```bash
python scripts/bnjbr_render_portal.py \
  --run-dir /path/to/bnjbr_run \
  --bilingual
```

Single-language mode is also supported:

```bash
python scripts/bnjbr_render_portal.py \
  --run-dir /path/to/bnjbr_run \
  --lang zh
```

## 4. Required input files

The renderer expects these run artifacts to exist:

```text
README.md
config.json
comparator_pool.csv
score_sheet.csv
reports/bnjbr_report.md
reports/bnjbr_metrics.json
```

Optional but strongly recommended:

```text
anonymized_dossier_*.md
deid_attack_report_*.json
scoring_packet_round*.md
reviewer_scores/R1.csv
reviewer_scores/R2.csv
reviewer_scores/R3.csv
RESULTS_PORTAL.md
```

## 5. Information architecture

The portal should expose these sections:

1. Summary
2. Step 0. Run setup
3. Step 1. Comparator pool
4. Step 2. Anonymized dossier output
5. Step 3. De-identification attack test
6. Step 4. Blind scoring packet
7. Step 5. Raw reviewer outputs
8. Step 6. Aggregation and final output

## 6. Required summary fields

At minimum, the portal should surface:

- target paper ID
- de-identification gate status
- formal evaluation status
- target comparator count
- scored comparator count
- full_text scored comparator count
- scientific merit percentile
- journal fit percentile
- submission readiness
- publication risk level
- recommendation

## 7. Comparator-pool bias display

The portal must show comparator-pool composition and possible bias, including:

- target-journal comparator count
- direct-topic comparator count
- evidence-level mix:
  - full_text
  - abstract_only
  - metadata_only
- selected inclusion tiers

This is required because percentile-like summaries are only meaningful in the context of comparator coverage and evidence depth.

## 8. Language and wording rules

- Avoid “100 percentile therefore strongest” style wording.
- When the target is above every included comparator, use softer positioning such as:
  - `Top tier`
  - `Above all included comparators in this run`
- If `formal_evaluation=false`, the portal must visibly indicate that the run is exploratory.

## 9. Navigation rules

- Each section should provide direct clickable links to the underlying local artifacts.
- The Chinese and English pages should link to each other at the top.
- The portal should remain useful even if some optional artifacts are missing.

## 10. Operating rule

Whenever a BNJBR run is considered complete enough to inspect, regenerate the HTML portal so that the visible page stays aligned with the current `config.json`, `comparator_pool.csv`, and `bnjbr_metrics.json`.
