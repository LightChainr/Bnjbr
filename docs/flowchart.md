# BNJBR Mermaid 流程图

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
