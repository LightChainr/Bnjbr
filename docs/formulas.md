# BNJBR 公式说明

## 1. 置信度加权维度分

```math
\bar{s}_{i,d}=\frac{\sum_{k=1}^{K} c_{i,d,k}s_{i,d,k}}{\sum_{k=1}^{K} c_{i,d,k}}
```

## 2. 科学质量分

```math
S_i^M=\sum_{d\in D_M}\alpha_d\bar{s}_{i,d},\quad \sum\alpha_d=1
```

## 3. 期刊适配分

```math
S_i^F=\sum_{d\in D_F}\beta_d\bar{s}_{i,d},\quad \sum\beta_d=1
```

## 4. 风险控制分

```math
S_i^{RC}=10-\bar{s}_{i,publication\_risk}
```

## 5. 对照论文权重

```math
w_i=w_i^{year}w_i^{journal}w_i^{topic}w_i^{type}w_i^{evidence}
```

```math
w_i^{year}=e^{-\lambda\Delta_i},\quad \lambda=\frac{\ln 2}{h}
```

证据层级权重默认：

```text
full_text = 1.00
abstract_only = 0.70
metadata_only = 0.40
```

## 6. 目标论文加权百分位

```math
P_t^M=100\times\frac{\sum_{i\neq t}w_i[I(S_t^M>S_i^M)+0.5I(S_t^M=S_i^M)]}{\sum_{i\neq t}w_i}
```

```math
P_t^F=100\times\frac{\sum_{i\neq t}w_i[I(S_t^F>S_i^F)+0.5I(S_t^F=S_i^F)]}{\sum_{i\neq t}w_i}
```

## 7. Borda 排名积分

```math
b_{i,d,k}=N-r_{i,d,k}+1
```

```math
B_{i,d}=\frac{\sum_k c_{i,d,k}b_{i,d,k}}{\sum_k c_{i,d,k}}
```

## 8. Kendall's W

```math
W_d=\frac{12\sum_{i=1}^{N}(R_{i,d}-\bar{R}_d)^2}{K^2(N^3-N)}
```

## 9. 投稿成熟度

```math
S_t^{Ready}=0.35P_t^M+0.40P_t^F+1.5S_t^{Revise}+S_t^{RC}
```

其中 `SRevise` 和 `SRC` 为 0-10 分，因此分别乘以 10 后再按 0.15 和 0.10 权重计入。

## 10. 正式评估门禁

正式评估要求同时满足：

```text
有效已评分对照数 >= 6
full_text 已评分对照数 >= 6
总体一致性 >= minimum_formal_agreement
脱敏门禁通过
```

否则只能输出 exploratory assessment。

## 11. 敏感性分析

至少支持：

```text
only_target_journal
only_direct_topic
leave-one-cluster-out:<cluster_tag>
```

若配置或对照池中缺少 `cluster_tags`，报告必须明确写明敏感性分析受限。
