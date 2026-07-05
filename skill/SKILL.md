---
name: bnjbr
description: Run a blinded near-journal benchmarking review for manuscript evaluation. Use this skill when assessing a manuscript against recent similar papers from a target journal or adjacent journals, with context-free disposable sub-agents, anonymized dossiers, weighted multidimensional scoring, ranking aggregation, uncertainty checks, and submission-readiness recommendations.
---

# BNJBR Skill：盲法近刊基准评审法

## 0. 核心定义

BNJBR, Blinded Near-Journal Benchmarking Review，中文名为“盲法近刊基准评审法”。它用于回答一个投稿前问题：目标论文在目标期刊及临近水平期刊近期已发表相近论文中，处于什么相对位置。

本 Skill 不输出“真实接收概率”。它输出相对科学质量、目标期刊适配度、发表风险、修改优先级和投稿成熟度。最终结论必须是基准定位，不得伪装为编辑部决定。

## 1. 必须遵守的运行原则

1. 近邻基准优先。优先使用目标期刊近一年相近已发表论文；不足时扩展至近两年、近三年；仍不足时才加入临近水平期刊。
2. 目标论文盲法混入。目标论文必须随机混入对照论文池，统一匿名编号，例如 `P001` 至 `P0NN`。
3. 子 Agent 全部无上下文、阅后即抛。每个子 Agent 只接收当前步骤所需材料，不继承前序上下文，不保留记忆，任务结束即关闭。
4. 处理阶段与评分阶段强隔离。负责检索、抽提、脱敏攻击的 Agent 不得参与最终评分；评分阶段必须重新启动新的无上下文 Agent。
4a. 检索阶段允许生成“私有选刊备注层”，记录期刊 IF、期刊主题、纳入理由和首轮主观评价；但这类私有备注不得进入脱敏、脱敏攻击和评分链路。
5. 去标识不是删除作者名这么简单。必须删除或泛化作者、机构、期刊名、DOI、PMID、预印本编号、基金号、伦理号、试验注册号、数据库 accession、代码仓库、唯一短语、独特组合线索。
6. 期刊权重只用于参照池接近度和目标期刊适配度，不得把影响因子、分区或出版社声誉直接作为单篇论文科学质量。
7. 任何总分必须同时附带维度解释、一致性、不确定性和风险提示。
8. 若脱敏攻击测试为高风险，禁止进入评分阶段，必须返回重脱敏。
9. 主分析默认目标对照数为 10 篇；若确因资料不足无法达到 10 篇，可降至最低 6 篇。若对照论文不足 6 篇，不输出正式排名，只输出探索性评估。
10. 若 Agent 间一致性低，不给强确定性结论。
11. 聚合脚本必须读取脱敏攻击报告；若脱敏门控未通过，禁止评分。
12. 盲法门控按“非检索暴露”定义。只有当匿名文本本身在不调用任何工具、搜索或外部检索的情况下即可暴露作者、机构、期刊、注册号或其他身份线索时，才视为脱敏失败；若必须借助检索才能定位来源，不单独构成门控失败。

## 2. 标准输入

最少输入：

```text
Target manuscript: 待评估论文全文
Target journal: 目标期刊
Article type: 论文类型
Topic scope: 疾病/干预/方法/数据类型/研究问题范围
Comparator target N: 对照论文目标数量，默认 10，最低 6
Reviewer agents K: 默认 3
Current year: 当前评估年份
```

推荐使用 `templates/config.json`、`templates/comparator_pool.csv`、`templates/score_sheet.csv` 和 `templates/deid_attack_report_template.json` 作为结构化输入。
若需要结果可视化，使用 `scripts/bnjbr_render_portal.py` 生成投稿系统风格的中英双语 HTML 门户。
可视化结构与展示要求见 `docs/visualization.md`。
模型权重、证据层级处理和结论措辞原则见 `docs/model_rationale.md`。
如需为主控者保留选刊背景备注，使用 `templates/private_selection_notes.csv`，并严格隔离于盲评材料之外。

## 3. 标准输出

必须输出：

```text
1. 对照池构成和纳入逻辑
2. 脱敏有效性报告
3. 各评分 Agent 的维度分、置信度、名次和简短理由
4. 目标论文科学质量百分位
5. 目标论文期刊适配百分位
6. 投稿成熟度分
7. 发表风险等级
8. Agent 一致性和不确定性
9. 坐标化定位：Scientific Merit × Journal Fit
10. 修改优先级：Must revise / Should revise / Optional polish
11. 投稿建议：可投 / 修改后投 / 换刊 / 重构后再投
```

## 4. 优化后的完整流程

### Step 0：任务配置

由主控者确定目标期刊、候选临近期刊、论文类型、主题范围、最小对照数、目标对照数、年份窗口、评分 Agent 数量和输出格式。

建议参数：

```text
N_min = 6
N_default = 10
N_recommended = 15-20
K_default = 3
YearWindow = 1 year -> 2 years -> 3 years
```

### Step 1：构建近邻对照池

由人工与子 Agent1 完成。子 Agent1 是一次性检索/筛选工具，只负责生成候选池，不参与脱敏和评分。

纳入优先级：

```text
Tier A: 目标期刊 + 近一年 + 同文章类型 + 高主题相似度
Tier B: 目标期刊 + 近两/三年 + 同或近似文章类型
Tier C: 临近水平期刊 + 近一至三年 + 高主题相似度
Tier S: 敏感性分析参照，不进入主分析
```

每篇候选论文记录到 `comparator_pool.csv`：

```csv
paper_id,is_target,year,year_delta,journal_relation,topic_weight,type_weight,inclusion_tier,evidence_level,source_url,cluster_tags,notes
```

如需保留主控者内部选刊背景信息，应单独记录到 `private_selection_notes.csv`：

```csv
paper_id,journal_name,journal_if,journal_scope_summary,inclusion_rationale,first_pass_subjective_assessment,evidence_level,source_url,cluster_tags
```

这份私有备注表只供主控者在最终结果整理时使用，不得交给脱敏 Agent、脱敏攻击 Agent 或评分 Agent。

证据来源层级必须强制标注：

```text
full_text
abstract_only
metadata_only
```

主控者与检索 Agent 必须优先直接从 OA 网站读取全文 HTML 或 PDF。若网站可得全文，就不得仅用摘要或 metadata 代替。

推荐剔除条件：

```text
topic_weight < 0.50: 不进入主分析
article type 不可比较: 剔除
明显综述与原始研究混排: 剔除或仅用于敏感性分析
```

### Step 2：随机混入目标论文

将目标论文加入对照池，随机分配匿名编号。编号映射表只由主控者保存，不给任何子 Agent。

```text
P001, P002, ..., P0NN
```

### Step 3：标准化抽提与脱敏

由子 Agent2 完成。子 Agent2 只接收单篇或批量论文文本，以及统一抽提模板。它不得知道目标论文身份，不得知道目标期刊投稿意图。

抽提材料范围必须限制为摘要与正文文稿部分。不得把作者信息、期刊页眉、投稿历史、版权说明、参考文献、补充材料导航、网页菜单或广告模块带入匿名 dossier。

生成统一的匿名评审文本，即 `Anonymized Review Dossier`。建议格式见 `templates/anonymized_dossier_template.md`。

必须保留：

```text
年份
文章类型
研究问题
研究设计
数据类别，但不保留具体 accession
核心方法
主要结果
验证策略
统计或计算严谨性信息
图表/表格内容概述
作者自述局限性
潜在审稿问题
```

必须删除或泛化：

```text
作者、机构、国家地区、期刊名、卷期页码
DOI、PMID、arXiv/bioRxiv/medRxiv 编号
基金号、伦理号、临床注册号
GSE、PRJNA、SRA、TCGA 项目编号等 accession
GitHub、Zenodo、OSF、Figshare 链接
致谢、作者贡献、利益冲突
高度唯一的数值组合或短语
明显可反向检索的标题式句子
```

### Step 4：脱敏攻击测试

由子 Agent3 完成。子 Agent3 是一次性攻击测试工具，只接收匿名评审文本，不接收原文、不接收论文池映射、不接收检索记录。

这里的攻击测试是“文本内暴露测试”，不是“全网可搜索性测试”。子 Agent3 必须只根据收到的匿名文本本身判断：是否存在无需任何外部工具或检索就足以暴露身份的明示或近明示线索。若仅能在调用搜索、数据库或其他检索工具后定位来源，这属于可检索性问题，不单独判为本门控失败。

输出见 `templates/deid_attack_report_template.json`。脱敏攻击报告必须是机器可读 JSON。必须包含：

```text
潜在可识别线索
是否能猜测论文来源/期刊/作者团队/数据集
再识别风险：Low / Medium / High
需要重脱敏的内容
是否允许进入评分阶段
```

决策规则：

```text
High risk: 必须返回 Step 3 重脱敏
Medium risk: 主控者判断；重要评估建议重脱敏
Low risk: 可进入评分阶段
```

### Step 5：关闭处理阶段 Agent

关闭 Agent1、Agent2、Agent3。不得沿用它们的上下文或中间记忆。

这是本方法的关键隔离点。评分阶段必须从零上下文重新开始。

### Step 6：启动新的评分 Agent 组

重新启动 `K` 个无上下文评分 Agent，例如 `R1`、`R2`、`R3`。每个评分 Agent 只接收匿名论文池、评分维度和评分格式。

评分 Agent 不得知道：

```text
哪篇是目标论文
哪些论文来自目标期刊
前序检索过程
前序脱敏过程
其他评分 Agent 的判断
用户希望投稿的期刊或预期结论
检索阶段形成的私有选刊备注、期刊 IF 或首轮主观判断
```

### Step 7：独立维度评分、排序和理由

每个评分 Agent 对每篇论文按维度评分。每个评分项必须包含：

```text
paper_id
dimension
score: 0-10
confidence: 0-1
rank
reason
revision_implication
```

评分结果填入 `score_sheet.csv`。

### Step 8：聚合评分

使用 `scripts/bnjbr_score.py` 聚合评分，或手动按 `docs/formulas.md` 计算。
正式运行时必须同时提供脱敏攻击报告。

基本聚合规则：

```math
\bar{s}_{i,d}=\frac{\sum_{k=1}^{K} c_{i,d,k}s_{i,d,k}}{\sum_{k=1}^{K} c_{i,d,k}}
```

其中：

```text
i = 论文编号
d = 评价维度
k = 评分 Agent
s = 原始分数
c = 置信度
```

### Step 9：参照池权重校正

对照论文权重只用于相对百分位和适配判断，不用于直接抬高或压低目标论文的科学质量。

```math
w_i = w_i^{year} \times w_i^{journal} \times w_i^{topic} \times w_i^{type}
```

年份权重：

```math
w_i^{year}=e^{-\lambda\Delta_i}, \quad \lambda=\frac{\ln 2}{h}
```

默认 `h = 1.5` 年。

期刊接近度默认值：

```text
target = 1.00
adjacent_close = 0.85
adjacent_moderate = 0.70
supplemental = 0.50
sensitivity_only = 不进入主分析
```

### Step 10：输出百分位、坐标和投稿建议

科学质量百分位：

```math
P_t^M=100\times\frac{\sum_{i\neq t}w_i[I(S_t^M>S_i^M)+0.5I(S_t^M=S_i^M)]}{\sum_{i\neq t}w_i}
```

期刊适配百分位：

```math
P_t^F=100\times\frac{\sum_{i\neq t}w_i[I(S_t^F>S_i^F)+0.5I(S_t^F=S_i^F)]}{\sum_{i\neq t}w_i}
```

投稿成熟度：

```math
S_t^{Ready}=0.35P_t^M+0.40P_t^F+1.5S_t^{Revise}+S_t^{RC}
```

其中 `S_t^{Revise}` 和 `S_t^{RC}` 均为 0-10 分。上式把它们换算到 0-100 量级：`0.15 × 10 × SRevise` 与 `0.10 × 10 × SRC`。

风险控制分：

```math
S_t^{RC}=10-\bar{s}_{t,publication\_risk}
```

坐标解释：

```text
X 轴：Scientific Merit Percentile
Y 轴：Journal Fit Percentile
点大小：Submission Readiness
点颜色：Publication Risk
误差线：Agent disagreement / leave-one-agent-out uncertainty
```

## 5. 默认评价维度

使用 `rubrics/dimensions.md` 中的定义。默认维度如下：

```text
novelty
significance
method_rigor
evidence_strength
reproducibility
validation_depth
interpretation_discipline
presentation_quality
topic_fit
article_type_fit
method_route_fit
journal_preference_fit
narrative_appeal
publication_risk
revision_feasibility
```

其中 `publication_risk` 是反向维度，分数越高风险越高。

## 6. 默认权重

科学质量分：

```json
{
  "novelty": 0.15,
  "significance": 0.12,
  "method_rigor": 0.18,
  "evidence_strength": 0.18,
  "reproducibility": 0.12,
  "validation_depth": 0.10,
  "interpretation_discipline": 0.08,
  "presentation_quality": 0.07
}
```

期刊适配分：

```json
{
  "topic_fit": 0.25,
  "article_type_fit": 0.15,
  "method_route_fit": 0.15,
  "journal_preference_fit": 0.20,
  "narrative_appeal": 0.15,
  "interpretation_discipline": 0.10
}
```

投稿成熟度：

```json
{
  "scientific_percentile": 0.35,
  "fit_percentile": 0.40,
  "revision_feasibility": 0.15,
  "risk_control": 0.10
}
```

## 7. 一致性与不确定性

对每个维度计算 Kendall's W，作为 Agent 间排序一致性。

```math
W_d=\frac{12\sum_{i=1}^{N}(R_{i,d}-\bar{R}_{d})^2}{K^2(N^3-N)}
```

解释：

```text
W >= 0.75: 评价稳定
0.50 <= W < 0.75: 中等稳定
W < 0.50: 不稳定，不宜给强结论
```

同时建议做三组敏感性分析：

```text
1. 仅目标期刊对照池
2. 去除年份权重
3. 仅同文章类型对照池
```

若主结论在敏感性分析中不稳定，应降低结论强度。

## 8. Mermaid 流程图

```mermaid
flowchart TD
    A[Step 0 配置任务\n目标期刊/文章类型/主题范围/N/K] --> B[Step 1 构建近邻对照池\n人工 + Agent1]
    B --> B1{目标期刊近一年\n相近论文是否足够}
    B1 -- 是 --> C[Tier A 主对照池]
    B1 -- 否 --> B2[扩展至近两年/三年]
    B2 --> B3{数量是否足够}
    B3 -- 是 --> C
    B3 -- 否 --> B4[加入临近水平期刊\n形成 Tier C/S]
    B4 --> C
    C --> D[Step 2 随机混入目标论文\n统一匿名编号]
    D --> E[Step 3 Agent2 标准化抽提与脱敏]
    E --> F[Step 4 Agent3 脱敏攻击测试]
    F --> G{再识别风险可接受}
    G -- 否 --> E
    G -- 是 --> H[Step 5 关闭 Agent1/2/3\n清空处理上下文]
    H --> I[Step 6 启动新的无上下文评分 Agent R1...RK]
    I --> J[Step 7 独立评分/排序/置信度/理由]
    J --> K[Step 8 聚合维度分]
    K --> L[Step 9 年份/期刊接近度/主题/类型权重校正]
    L --> M[Step 10 百分位/Borda/Kendall W/不确定性]
    M --> N[输出坐标化报告\n质量/适配/风险/修改优先级/投稿建议]
```

## 9. 推荐调用方式

1. 先用 `prompts/agent1_retrieval_prompt.md` 生成候选论文池。
2. 用 `prompts/agent2_extraction_deidentification_prompt.md` 生成匿名评审文本。
3. 用 `prompts/agent3_deid_attack_prompt.md` 检查脱敏。
4. 关闭全部处理阶段 Agent。
5. 新开评分 Agent，用 `prompts/reviewer_agent_prompt.md` 分三批逐维度评分，避免长 CSV 截断。
6. 将评分填入 `score_sheet.csv`。
7. 运行：

```bash
python scripts/bnjbr_score.py \
  --config templates/config.json \
  --comparators templates/comparator_pool.csv \
  --scores templates/score_sheet.csv \
  --out reports
```

8. 查看 `reports/bnjbr_report.md` 和 `reports/bnjbr_metrics.json`。
9. 如需可点击的本地结果页，运行：

```bash
python scripts/bnjbr_render_portal.py \
  --run-dir /path/to/bnjbr_run \
  --bilingual
```

## 10. 质量控制门槛

正式报告前必须检查：

```text
对照论文数 >= 6
full_text 对照论文数 >= 6
目标论文已盲法混入
所有论文均有匿名评审文本
所有 High re-identification risk 已重脱敏
每个核心维度至少有 3 个独立评分 Agent
publication_risk 已反向处理
期刊权重没有进入科学质量分
Kendall W 已计算
对照池构成偏倚已显示
leave-one-cluster-out 敏感性分析已显示或明确说明缺失 cluster_tags
结果附带敏感性或不确定性说明
```

## 11. 禁止性输出

不得输出：

```text
“该论文一定会接收”
“该论文接收概率为 xx%”
“因为某刊影响因子高，所以该论文质量高”
“综合分第几，因此无需修改”
“脱敏失败但仍继续评分”
```

应输出：

```text
“在本次近邻对照池中，目标论文科学质量处于约第 X 百分位。”
“目标期刊适配度高/中/低，主要受主题契合、文章类型和近期发表偏好影响。”
“该结论受对照池规模和 Agent 一致性限制。”
```
