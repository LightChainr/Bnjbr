# BNJBR 评分维度细则

所有维度使用 0-10 分。0 表示极弱或严重问题，10 表示在近邻对照池中表现极强。

## 证据层级通用约束

评分时必须先看 dossier 中的 `Evidence level`：

- `full_text`：可按正常粒度判断所有维度
- `abstract_only`：对 `method_rigor`、`reproducibility`、`validation_depth`、`presentation_quality` 必须更保守，且置信度不应虚高
- `metadata_only`：只能做非常保守的粗粒度判断；对方法、可复现性、展示质量等维度不得给出高把握度高分

缺信息不等于自动判零分，但也绝不应被当作“默认充分”。

## novelty
评价问题、方法、数据组合、机制解释或理论框架的新颖性。不是简单看“是否首次”。

## significance
评价对领域知识、临床问题、方法体系或后续研究的推进程度。

## method_rigor
评价研究设计、统计策略、阈值选择、对照设置、混杂控制、敏感性分析和方法适配性。

## evidence_strength
评价核心结论是否由多条独立证据支持，是否存在证据闭环。

## reproducibility
评价数据可获得性、代码可获得性、参数透明度、流程可复跑性和补充材料完整性。

## validation_depth
评价外部队列、交叉验证、负/正对照、扰动验证、模拟验证、临床结果验证等层级。

## interpretation_discipline
评价结论是否克制，是否避免由相关性直接推因果，是否充分说明局限性。

## presentation_quality
评价标题、摘要、逻辑结构、图表、图注、术语一致性和可读性。

## topic_fit
评价与目标期刊近期主题、读者群和栏目方向的契合度。

## article_type_fit
评价文章类型是否符合目标期刊近期接收形态，例如 original article、systematic review、bioinformatics analysis 等。

## method_route_fit
评价方法路线是否符合目标期刊近年已发表论文的常见证据标准。

## journal_preference_fit
评价是否符合目标期刊近期偏好，包括研究对象、证据强度、叙事方式、数据类型和结论边界。

## narrative_appeal
评价标题摘要吸引力、研究问题清晰度、故事线完整性和编辑初筛友好度。

## publication_risk
反向维度。分数越高风险越高。包括伦理、统计、数据泄露、重复发表、过度声称、图表问题、不可复现等风险。

## revision_feasibility
评价通过可行修改提升论文的空间。高分表示问题明确、可修复、投入产出比高；低分表示需要重做设计或核心证据不足。
