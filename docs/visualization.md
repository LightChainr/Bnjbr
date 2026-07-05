# BNJBR Visualization Method

## 1. Goal

BNJBR HTML 的目标不是做漂亮宣传页，而是提供一个本地检查面板，帮助人类使用者快速判断：

- 本轮是否是正式评估还是探索性评估；
- 每个关键 artifact 是否存在；
- 对照池是什么样；
- 脱敏门控是否通过；
- 评分覆盖是否完整；
- 聚合输出和 warnings 是什么。

## 2. Renderer

```bash
python scripts/bnjbr_render_portal.py \
  --run-dir /path/to/bnjbr_run \
  --bilingual
```

单语言：

```bash
python scripts/bnjbr_render_portal.py \
  --run-dir /path/to/bnjbr_run \
  --lang zh
```

## 3. Design rules

The renderer must:

- never hard-code de-identification outcomes;
- never link to files that do not exist;
- never make a result look more formal than `bnjbr_metrics.json` says;
- show `formal_evaluation=false` visibly;
- render quality gate warnings;
- display scoring formulas and active weights from `config.json` / `bnjbr_metrics.json`;
- display high-similarity retrieval flags when `retrieval_decision_log.csv` is present;
- display reviewer novelty assessment artifacts when present;
- remain useful when optional files are missing.

## 4. Standard input artifacts

Expected:

```text
config.json
comparator_pool.csv or admin_comparator_pool.csv
score_sheet.csv
reports/bnjbr_report.md
reports/bnjbr_metrics.json
```

Optional:

```text
README.md
retrieval_decision_log.csv
reviewer_packet_index.csv
anonymized_dossier_*.md
deid_attack_report_*.json
reviewer_scores/*.csv
*novelty*assessment*.csv
```

## 5. Interpretation rule

The HTML page adds no new claims. It only renders existing run artifacts. If the artifacts are incomplete, the page should make that incompleteness visible rather than hiding it.
