---
name: bnjbr
description: Run a blinded near-journal benchmarking review for presubmission manuscript assessment. Use this skill in agentic coding/research environments to construct an auditable comparator pool with high-similarity checks, anonymize manuscripts, run no-tool text-only de-identification checks, score blinded dossiers with multiple reviewer agents including explicit novelty assessments, aggregate scores with gates, and produce relative journal/profile-fit guidance without predicting acceptance probability.
---

# BNJBR Skill：盲法近刊基准评审法

## 0. 核心定义

BNJBR（Blinded Near-Journal Benchmarking Review，盲法近刊基准评审法）用于回答一个投稿前参考问题：目标论文在目标期刊或相邻期刊近期相近已发表论文构成的对照池中，大致处于什么相对位置。

本 Skill 不输出真实接收概率，不替代编辑或同行评审。它输出：

- 相对科学质量；
- 匿名期刊画像适配度；
- 发表风险控制；
- 修改优先级；
- 投稿成熟度参考；
- 每一步的门控和不确定性。

## 1. 适用运行环境

本 Skill 主要面向 Codex、Claude Code、ChatGPT Agent、命令行 runner 或其他 agentic 工具。它不是为 Web 单轮对话设计的。

本方法的隔离属于 **procedural blinding**：文档定义了哪些 Agent 不应看到哪些信息。若要实现严格上下文隔离，应由外部 runner 或独立会话执行。不要把它描述成加密级或系统强制隔离。

## 2. 运行原则

1. **近邻基准优先**：优先使用目标期刊近一年同类型、同主题或高度近似主题的已发表论文；不足时扩展年份或相邻期刊。
2. **Agent-led retrieval 可接受**：检索 Agent 可以自行探索候选论文，不强制 PRISMA 式可复现检索；但必须记录纳入理由、证据层级和不确定性，便于人类复核。
3. **目标论文盲法混入**：目标论文必须随机混入对照池，统一匿名编号。
4. **admin metadata 与 reviewer packet 分离**：含 `is_target`、`source_url`、`journal_relation`、目标路径和 notes 的 admin 文件不能给评分 Agent。
5. **科学质量与期刊适配分层**：科学质量可完全盲评；期刊适配应基于匿名期刊画像 J0，而不是暴露真实期刊名、影响因子、分区或用户期望。
6. **脱敏攻击门控是 no-tool text-only gate**：攻击 Agent 只能阅读匿名评审文本，不得调用搜索、数据库、代码仓库、网页、训练集记忆提示或任何外部工具。本门控只回答一个问题：匿名文本本身是否已经足以让攻击 Agent 高把握度识别评审用论文。需要外部检索才能定位的情况不构成本门控失败。
7. **评分阶段必须独立**：评分 Agent 不应知道目标论文身份、检索过程、脱敏过程、其他 Agent 评分或用户期待。
8. **结果必须带门控和不确定性**：任何数字都必须同时报告对照池构成、证据层级、评分覆盖、一致性和 warnings。
9. **不输出接收概率**：不得输出“中稿概率”“稳收”“一定拒稿”等结论。

## 3. 标准输入

```text
Target manuscript: 待评估论文全文或结构化 manuscript dossier
Target journal: 目标期刊，仅由主控者和检索/画像构建阶段知道
Article type: 论文类型
Topic scope: 疾病/干预/方法/数据类型/研究问题范围
Comparator target N: 默认 10，最低 6
Reviewer agents K: 默认 3
Current year: 当前评估年份
```

推荐结构化文件：

```text
templates/config.json
templates/admin_comparator_pool.csv
templates/reviewer_packet_index.csv
templates/anonymized_dossier_template.md
templates/journal_profile_template.md
templates/deid_attack_report_template.json
templates/score_sheet.csv
```

## 4. 标准输出

必须输出：

```text
1. 对照池构成和纳入逻辑
2. Agent-led 检索透明度说明，而不是伪装成严格可复现检索
3. 脱敏有效性报告
4. reviewer packet 与 admin metadata 是否分离
5. 各评分 Agent 的维度分、置信度、名次和简短理由
6. 目标论文科学质量百分位
7. 目标论文匿名期刊画像适配百分位
8. 投稿成熟度分
9. 发表风险等级
10. Agent 一致性和评分完整性
11. 修改优先级：Must revise / Should revise / Optional polish
12. 投稿建议：可投 / 修改后投 / 换刊 / 重构后再投
```

## 5. 标准流程

### Step 0：任务配置

由主控者确定目标期刊、候选临近期刊、文章类型、主题范围、最小对照数、目标对照数、年份窗口、评分 Agent 数量和输出格式。

建议参数：

```text
N_min = 6
N_default = 10
N_recommended = 15-20
K_default = 3
YearWindow = 1 year -> 2 years -> 3 years
```

### Step 1：Agent-led 近邻对照池构建

由人工与检索 Agent 完成。检索 Agent 是一次性候选池构建工具，不参与脱敏和评分。

本步骤不要求严格复现同一个检索路径，但要求输出足够信息让人类判断可靠性：

```text
- 为什么纳入这篇论文
- 与目标主题是否直接相关
- 文章类型是否可比
- 是否全文可得
- 若只用摘要，为什么仍保留
- 是否只用于敏感性分析
```

推荐保留 `templates/retrieval_decision_log.csv` 作为透明度记录。

### Step 2：随机混入目标论文

将目标论文加入 admin 对照池，随机分配匿名编号。映射表只由主控者保存。

### Step 3：标准化抽提与脱敏

由抽提/脱敏 Agent 生成统一匿名 dossier。必须保留科学判断所需信息，删除身份线索。

### Step 4：脱敏攻击测试

由攻击 Agent 只根据匿名 dossier 做 **no-tool text-only exposure check**。这是主流程唯一脱敏门控。

攻击 Agent 必须满足：

```text
- 不得使用搜索引擎
- 不得使用 PubMed、Google Scholar、Crossref、Semantic Scholar 等数据库
- 不得打开 URL、DOI、代码仓库、注册库或补充材料
- 不得查看原文、检索记录、admin metadata 或编号映射表
- 不得用“我可以去搜到”作为失败理由
```

判断标准：

```text
Pass：只能做低置信度主题猜测；匿名文本本身不足以定位具体论文。
Re-anonymize：匿名文本内含直接或近直接身份线索，攻击 Agent 在不使用外部工具时也能高把握度定位来源。
```

若高风险，返回重脱敏。外部检索辅助重识别可以作为额外研究敏感性分析，但不属于 BNJBR 主门控。

### Step 5：构建 reviewer packet

Reviewer packet 只能包含：

```text
- reviewer_packet_index.csv
- 匿名 dossier
- 匿名期刊画像 J0（如果评分 fit）
- 评分维度和输出格式
```

不得包含：

```text
- is_target
- source_url
- journal_relation
- 真实目标期刊名
- 影响因子或分区
- 用户希望投稿的期刊层级
```

### Step 6：盲法科学质量评分

评分 Agent 对所有匿名论文评分：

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

### Step 7：匿名期刊画像适配评分

如果需要 journal/profile fit，评分 Agent 可收到匿名期刊画像 `J0`。它评价论文是否符合 J0 的近期文章类型、证据标准、方法路线和叙事风格，但不得知道真实期刊名。

推荐维度：

```text
topic_fit
article_type_fit
method_route_fit
journal_profile_fit
narrative_appeal
interpretation_discipline
```

### Step 8：风险和修改评分

```text
publication_risk：分数越高风险越高
revision_feasibility：分数越高越容易通过修改补足
```

### Step 9：聚合与门控

运行：

```bash
python scripts/bnjbr_score.py \
  --config config.json \
  --comparators admin_comparator_pool.csv \
  --scores score_sheet.csv \
  --deid-report deid_attack_report.json \
  --out reports
```

聚合脚本会检查：

```text
minimum_comparators
minimum_reviewer_agents
minimum_score_completeness
minimum_formal_agreement
full_text comparator coverage
deid gate
```

### Step 10：HTML 检查面板

生成本地检查面板：

```bash
python scripts/bnjbr_render_portal.py --run-dir . --bilingual
```

该 HTML 只展示已有 artifacts，不写死任何结果。

## 6. 结论措辞边界

推荐措辞：

> 在本次 agent-led、人工可复核的近邻对照池中，目标论文的科学质量约处于第 X 百分位，匿名期刊画像适配度约处于第 Y 百分位。该结果受对照池构成、证据层级、评分完整性和 Agent 一致性限制。

禁止措辞：

```text
这篇论文有 X% 接收概率。
这篇一定能中。
这篇一定会被拒。
该结果等同真实编辑决策。
```
