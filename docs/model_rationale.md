# BNJBR Model Rationale

## 1. Design goal

BNJBR 的目标不是预测接收概率，而是把目标稿件放入一个 agent-led、人工可复核的近邻对照池中，得到相对定位，并把每一步的可靠性边界显性化。

它强调三件事：

1. 科学质量优先于叙事包装；
2. 证据层级和评分完整性必须进入门控；
3. 高分结论必须被对照池构成、一致性和不确定性约束。

## 2. Agent-led retrieval 的定位

BNJBR 允许检索 Agent 自行探索候选论文。这个选择符合本 Skill 的实际用途：投稿前参考评估，而不是系统综述或文献计量研究。

因此，BNJBR 不把“严格复现同一检索结果”作为硬目标，而把以下内容作为可靠性来源：

- 每篇对照的纳入理由；
- evidence level；
- topic/type similarity；
- cluster tags；
- human-check notes；
- admin metadata 与 reviewer packet 分离；
- 脱敏、评分完整性、reviewer 数量、一致性和 full-text 覆盖门控。

如果要把 BNJBR 用于正式论文验证，可以额外添加更严格的 retrieval log；但内部参考使用不要求 PRISMA 式检索。


## 3. De-identification gate scope

BNJBR 的主脱敏门控是 **no-tool text-only attack gate**。攻击 Agent 只接收匿名 dossier，不接收原文、admin metadata、检索记录、编号映射表或评分上下文，也不得调用外部工具。

本门控的评价问题是：

```text
Can the attack agent identify the review-use paper from the anonymized text alone, without external retrieval or tool use?
```

因此，以下情况构成失败或需要重脱敏：

- 文本保留 DOI、PMID、注册号、数据 accession、代码仓库、项目名、试验名、作者/机构等直接线索；
- 文本中的组合线索极其独特，使攻击 Agent 在不检索的情况下也能高把握度定位具体论文；
- 文本保留明显自引身份语句或专属资源名称。

以下情况不单独构成本门控失败：

- 攻击 Agent 只能低置信度猜测研究领域或主题；
- 需要搜索引擎、文献数据库、代码仓库、网页或 DOI 查询才能定位来源；
- “可能被全网检索出来”的一般可检索性。

搜索辅助重识别、模型记忆泄漏和版权文本相似度检查可以作为附加敏感性分析，但它们不是 BNJBR 主流程的脱敏 gate。

## 4. Scientific quality 与 Journal/Profile fit 分层

完全盲法适合科学质量评分，但严格意义上无法直接评价真实目标期刊适配度。因此 BNJBR 将 fit 改写为：

```text
Journal/Profile fit = 与匿名期刊画像 J0 的适配度
```

J0 可以描述目标期刊近期文章类型、证据标准、方法路线和叙事风格，但不得暴露真实期刊名、影响因子、分区、出版社或用户期望。

## 5. Evidence-level handling

每篇论文必须标注：

- `full_text`
- `abstract_only`
- `metadata_only`

门控：进入评分的 `full_text` 对照少于 `minimum_comparators` 时，整轮自动降级为 exploratory。

默认权重：

- `full_text = 1.00`
- `abstract_only = 0.70`
- `metadata_only = 0.40`

## 6. Reviewer count and score completeness

正式评估默认要求：

```text
minimum_reviewer_agents = 3
minimum_score_completeness = 1.0
```

也就是说，每个 reviewer agent 应覆盖主分析中的所有 paper × required dimensions。否则输出仍可供参考，但应标记为 exploratory。

## 7. Confidence is not decoration

`confidence` 参与聚合。证据层级较低的论文应给更低置信度，尤其是方法严谨性、可复现性、验证深度和呈现质量等维度。

## 8. Readiness score

默认 readiness 权重：

```text
0.40 × scientific percentile
0.30 × journal/profile fit percentile
0.15 × revision feasibility
0.15 × risk control
```

其中 `publication_risk` 是反向维度，脚本内部转换为：

```text
risk_control = 10 - publication_risk
```

## 9. Why percentile language is softened

百分位只在本次对照池内成立。即使目标稿超过所有 comparator，也只能写为：

```text
Top tier; above all included comparators in this run
```

不能解释为整个期刊、领域或真实投稿池中的绝对排名。
