# BNJBR Model Rationale

## 1. Design goal

BNJBR 的模型目标不是预测接收概率，而是给出一个在近邻对照池中的相对定位，并且把这种定位的证据边界写清楚。

因此模型强调三件事：

1. 科学质量优先于叙事包装
2. 证据层级差异必须显式进入模型
3. 高分结论必须被不确定性和敏感性分析约束

## 2. Why the weights were adjusted

旧版权重在实践中容易让以下因素被高估：

- 新颖性叙事
- 页面呈现质量
- 混合型稿件在方法描述上的“丰富感”

而以下因素容易被低估：

- 方法严谨性
- 证据强度
- 验证深度
- 可复现性

因此新版权重做了两类调整：

### Scientific merit

新版科学质量分更强调：

- `method_rigor`
- `evidence_strength`
- `validation_depth`
- `reproducibility`

并降低：

- `presentation_quality`
- `novelty` 的主导性

这是为了减少“故事强但证据浅”的稿件在聚合中的虚高。

### Journal fit

新版期刊适配更强调：

- `topic_fit`
- `method_route_fit`
- `journal_preference_fit`

弱化单纯的：

- `narrative_appeal`
- 文章表面包装

## 3. Evidence-level handling

这是本次最重要的模型升级之一。

每篇对照论文必须显式标注：

- `full_text`
- `abstract_only`
- `metadata_only`

原因很简单：

- 全文级 dossier 能支持对 `method_rigor`、`reproducibility`、`presentation_quality`、`validation_depth` 做相对完整判断
- 摘要级 dossier 对这些维度天然信息不足
- metadata 级 dossier 更不适合与全文目标稿件做同强度比较

因此新版模型同时做两层控制：

### Layer A. Formal gate

若进入评分的 `full_text` 对照少于 6 篇，整轮自动降级为 `exploratory`。

### Layer B. Comparator weighting

在对照权重中加入 `evidence_level_weight_map`：

- `full_text = 1.00`
- `abstract_only = 0.70`
- `metadata_only = 0.40`

这意味着即使摘要级或 metadata 级对照被保留在池中，它们对 percentile 的影响也会自动更弱。

## 4. Confidence is not a decoration

BNJBR 的 `confidence` 不是礼貌性附注，而是聚合的一部分。

新版 Agent 提示词要求：

- 对 `abstract_only` 论文，在 `method_rigor`、`reproducibility`、`validation_depth`、`presentation_quality` 上不得给出过高置信度
- 对 `metadata_only` 论文，这些维度必须使用明显更保守的置信度

这能减少“信息缺失被误当成证据完整”的问题。

## 5. Why percentile language was softened

即使数学上出现 100 percentile，也不应写成“最强”或“稳收”。

原因：

- 对照池规模有限
- 证据层级可能不完全一致
- 主题簇分布可能有偏
- Agent 判断不是确定性的

因此新版把结果文字改成：

- `Top tier`
- `Above all included comparators in this run`

而不是做跨运行、跨期刊、跨文献宇宙的强推断。

## 6. Why sensitivity analysis is mandatory

在这类稿件里，结论很容易受某个 comparator cluster 主导，比如：

- 只和某一刊近期文献比
- 只和肺纤维化 meta 文献比
- 计算机制类论文过多
- 某个高度接近的单篇论文影响过大

因此新版要求：

- 显示 cluster tags
- 做 leave-one-cluster-out 分析

这不是附加美化，而是为了防止 percentile 看起来过硬。

## 7. Practical interpretation

新版 BNJBR 应该被这样理解：

- `formal_evaluation=true` 时，它是一个相对严格的近邻基准定位
- `formal_evaluation=false` 时，它只是一轮有价值的探索性比较

换句话说，BNJBR 的价值不在于给出一个漂亮数字，而在于把：

- 对照是谁
- 证据有多完整
- 评分为什么这样
- 结论哪里不稳

全部显性化。
