# MILP 拟合算法

BenchComposer 的拟合主流程已从 OMP/NNLS/局部整数化迁移为整数规划搜索。算法参考 `icache_bench_search` 的 `eval`、`solve`、`pricing`、`pool` 和 `driver` 设计，并适配到本项目的 `CandidateLibrary`、`FitTarget`、`FitResult` 与 `Application.fit()`。

## 入口与代码结构

用户入口没有变化：

```python
fitting = load_fitting_settings(root / "config" / "fitting.toml")
result = app.fit(
    FitRequest(
        library=library,
        target=fitting.targets["gromacs_stmv_28m_np1"],
        config=fitting.config,
        output_dir=settings.artifact_root / "fits",
    )
)
```

算法代码按职责放在独立子目录：

```text
benchcomposer/fitting/
├── candidate.py          # CandidateLibrary -> FitCandidate
├── cleaning.py           # 可选的候选合法性、Pareto、相似度清洗
├── config.py             # schema_version=2 配置
├── solver.py             # 对外算法编排
└── milp/
    ├── matrices.py       # repeat/selected-once 系数矩阵
    ├── model.py          # MILP 变量、目标、硬约束、Jaccard cut
    ├── scipy_solver.py   # SciPy/HiGHS 求解适配
    ├── pool.py           # LP pricing 与分通道候选池
    ├── evaluation.py     # 独立精确复算和硬门断言
    └── search.py         # 多解循环
```

## 预测模型

每个候选、每个原始事件拆成两类贡献：

- `X[i,m]`：随整数 repeat `x_i` 线性放大的贡献；
- `Z[i,m]`：模板只要被选择一次就产生的固定贡献，由二进制变量 `z_i` 控制。

总预测为：

```text
P_m = sum_i x_i X[i,m] + sum_i z_i Z[i,m]
```

模型同时求解整数 repeat 和模板选择，不再先用连续 NNLS 拟合、再对结果四舍五入。

## F15 目标

`objective_mode = "f15"` 时，目标由三部分构成：

```text
J = J_counter + J_rate + lambda * sum(z_i)
```

- `J_counter`：全部目标 raw counter 的归一化绝对误差；
- `J_rate`：miss-rate 的线性居中误差，非 TLB 和 TLB 使用不同权重；
- 稀疏项：惩罚选择过多模板。

`metric_weights` 可以覆盖单个 raw event 的 counter 权重。

## PKI 目标

`objective_mode = "pki"` 时，每个非 instructions counter 围绕目标 PKI 比例居中，即比较：

```text
P_m - (T_m / T_instructions) * P_instructions
```

iTLB、dTLB 和其他指标可以使用不同权重。PKI 模式还使用 instruction anchor，以及 `minimum_repeat` 对长尾线性模型的适用区间进行约束。

## 硬约束

目标误差不是唯一判断条件。MILP 和求解后的独立复算都会检查：

1. 所有非 TLB miss-rate 必须位于目标的 `gate_tolerance` 范围；
2. 每个 rate 的分母不得低于目标分母的 `denominator_floor_fraction`；
3. F15 模式的 instructions 必须位于目标的 `instructions_tolerance` 范围；
4. PKI 模式的 instructions 必须位于 anchor 区间；
5. `x_i` 与 `z_i` 严格联动，未选择模板时 repeat 必须为零；
6. 模板数量必须位于 `[1, max_templates]`。

因此，某个组合即使平均 raw-counter 误差较小，只要 miss-rate 或 instructions 越界，也不会作为拟合结果返回。

## 候选池和多解

当清洗后的候选数超过 `candidate_pool_size` 时，先求完整候选集的 LP relaxation，并结合以下通道构造有限候选池：

- LP support；
- reduced-cost 排名；
- 目标 rate 两侧候选；
- counter density；
- module family 保留；
- 固定 seed 的随机探索。

仓库默认 `cleaning.enabled = false`，只过滤缺失 instructions、负数或非有限计数等非法记录，避免旧 Pareto/余弦预筛提前删除 MILP 需要的列。确有大规模预处理需求时仍可显式开启清洗。

得到第一个整数解后，模型加入 Jaccard cut。后续结果与已有结果的模板集合距离必须不小于 `diversity_jaccard_distance`。结果收集器会再次计算距离；若不满足则视为模型实现错误，而不是静默过滤。

## 搜索配置

现行配置是 `config/fitting.toml` 的 schema 2。仓库默认值和含义如下：

| 字段 | 默认值 | 含义 |
|---|---:|---|
| `objective_mode` | `f15` | `f15` 或 `pki` |
| `max_templates` | `20` | 单个解最多选择多少模板 |
| `top_k` | `10` | 最多返回多少个结构不同的解 |
| `candidate_pool_size` | `1200` | 进入整数模型的候选上限 |
| `candidate_pool_seed` | `20260606` | 随机探索通道的可复现 seed |
| `pricing_time_limit_seconds` | `60` | 候选池 LP pricing 时间上限 |
| `solve_time_limit_seconds` | `300` | 每轮 MILP 时间上限 |
| `total_time_limit_seconds` | `900` | 整个多解搜索时间上限 |
| `mip_relative_gap` | `0.05` | 允许的 MIP 相对 gap |
| `gate_tolerance` | `0.15` | 非 TLB rate 相对误差硬门 |
| `denominator_floor_fraction` | `0.5` | rate 分母相对目标的下界 |
| `instructions_tolerance` | `0.05` | F15 instructions 相对误差硬门 |
| `sparsity_lambda` | `0.01` | 每个被选模板的目标惩罚 |
| `diversity_jaccard_distance` | `0.34` | 解之间的最小结构距离 |
| `maximum_repeat` | `5000000` | 单候选 repeat 的绝对上限 |
| `repeat_upper_scale` | `2.5` | 根据目标 instructions 估算 repeat 上界的放大系数 |
| `counter_weight` | `1.0` | F15 raw-counter 默认权重 |
| `rate_nontlb_weight` | `6.0` | F15 非 TLB rate 居中权重 |
| `rate_tlb_weight` | `1.5` | F15 TLB rate 居中权重 |
| `pki_weight` | `1.0` | PKI 普通 counter 权重 |
| `pki_itlb_weight` | `0.3` | PKI iTLB counter 权重 |
| `pki_dtlb_weight` | `0.1` | PKI dTLB counter 权重 |
| `rate_centering_weight` | `1.0` | PKI 非 TLB rate 居中权重 |
| `instruction_anchor_lower` | `0.8` | PKI instructions/target 下界 |
| `instruction_anchor_upper` | `3.0` | PKI instructions/target 上界 |
| `minimum_repeat` | `100` | PKI 模式选中候选的最小 repeat |

求解使用项目已有的 SciPy `milp`/`linprog`，底层同样是 HiGHS，不要求额外安装 `highspy`。`FitResult.schema_version` 已升级为 2；旧的 schema 1 拟合结果不再按新算法结果读取。
