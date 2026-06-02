# 新模块探索记录

## 背景

之前对 `gromacs_stmv_28M_np1` 的拟合结果显示，旧候选库不是简单“搜索不够”，而是模块维度不足。旧模块能制造 D-side / LLC 压力的 case 往往同时带来过强 I-side 或 branch 副作用；能补 `instructions` / `br_retired` 的模块，又缺少 target 需要的 D-cache、DTLB、L2D、LLC 形状。因此本轮探索的目标是补齐可线性组合的新模块。

这里的“可入库模块”按三个条件判断：

1. 单模块计数能随 `count=1/2/4/8` 近似成倍增长；
2. 与其他模块组合后，主要指标能近似线性相加；
3. 该模块能提供旧候选库缺失的拟合维度，而不是只重复已有形状。

## 成功方向：`data_pressure`

新增模块：`modules/data_pressure.py`。

用途：独立制造 data-side pointer-chase 压力。它使用小固定代码体访问可控 data ring，主要调节 `l1d_cache_refill`、`l1d_tlb_refill`、`l2d_cache_refill`、`ll_cache_miss` 等 D-side 计数。

验证结果：成功。典型 page-stride 配置在 `count=1/2/4/8` 下，D-side 和 LLC 指标基本按倍率增长。例如 `l1d_refill`、`l1d_tlb_refill`、`l2d_refill`、`ll_miss` 在 x8 时接近 8 倍。报告见：

- `output/data_pressure_linearity_check.md`
- `output/data_pressure_linearity_check.json`
- `output/data_pressure_module_library.csv`
- `output/data_pressure_hot_module_library.csv`

简单分析：`data_pressure` 把 data miss 压力从 instruction 模块中拆出来，减少了“为了补 D-side，不得不引入大量 branch/I-side 副作用”的问题。它是本轮最明确可入库的新模块方向。

## 部分成功方向：`fetch_pressure`

新增模块：`modules/fetch_pressure.py`。

用途：制造 hot-hit fetch / branch / L1D hit 压力，主要补 `instructions`、`br_retired`、`br_mis_pred`、`l1d_cache` 这些旧拟合中明显不足的维度。

验证结果：成功入库的是 hot-hit 子方向。通过 `count=1/2/4/8` 验证的 case 包括：

- `fpress_b128_d1_bp2_s16_a512_r1_lin_n512_p1_np512`
- `fpress_b128_d1_bp4_s16_a512_r1_lin_n512_p1_np512`
- `fpress_b256_d1_bp2_s16_a2048_r1_lin_n512_p1_np512`

这些 case 的 `instructions`、`br_retired`、`br_mis_pred`、`l1d_cache` 都随 count 稳定放大。其他 miss 类指标在 count=1 时低于 1 MPKI，按噪声地板处理，不作为该模块承诺信号。报告见：

- `output/fetch_pressure_linearity_report.md`
- `output/fetch_pressure_linearity_check.json`
- `output/fetch_pressure_module_library.csv`

简单分析：`fetch_pressure` 能推进拟合，因为 target 的 `br_retired` 很高，而旧 integer plan 对 branch retired 严重不足。但它的 `br_mis_pred` MPKI 仍偏高，所以它不是最终完整答案，而是补上了一个重要但仍需约束的 branch/L1D-hit 维度。

## 失败方向：`branch_pressure` 常规扩展

新增模块：`modules/branch_pressure.py`。

尝试方向包括 hot linear、node-stride、page-stride 等多个参数族。验证结果不满足完整入库要求：

- 4K hot linear 的 `instructions` / `br_retired` / `l1d_cache` 可以放大，但 miss 类计数基本在噪声地板附近；
- 128K node-stride 的 `l2d_cache_refill` / `ll_cache_miss` 不随 count 稳定增长；
- 32M page-stride 的 `l1d_cache_refill` / `l1d_tlb_refill` 很线性，但 `ll_cache_miss` 放大不足。

报告见：

- `output/branch_pressure_expansion_report.md`
- `output/branch_pressure_linearity_check.json`
- `output/branch_pressure_cold_linearity_check.json`

简单分析：`branch_pressure` 能产生局部有用信号，但常规扩展的形状要么太热、要么太冷、要么 LLC 不稳定，不能作为完整可线性相加模块承诺。

## 探索但未入库：`predictable_miss` 参数族

这个方向不是独立新文件，而是在 `branch_pressure` 内尝试低访问次数的大页数据池参数。目标是制造“高 `br_retired`、低 `br_mis_pred`、中等 D-side miss”的形状。

单模块结果很有吸引力，例如 `access_count=8` 时：

- `br_retired` 约 249 MPKI；
- `br_mis_pred` 约 0.25 MPKI；
- `l1d_cache_refill` 约 2 MPKI；
- `l1d_tlb_refill` 约 2 MPKI；
- `l2d_cache_refill` 和 `ll_cache_miss` 也接近 target 需要的量级。

但组合验证失败：与已入库的 `fetch_pressure` 组合时，`instructions`、`br_retired`、`br_mis_pred`、`l1d_cache` 基本可加，`l1d_tlb_refill` 也还可以；但 `l2d_cache_refill` 和 `ll_cache_miss` 明显超出线性相加预期，误差分别约 76% 和 124%。相关文件：

- `output/predictable_miss_probe.json`
- `output/predictable_miss_linearity_check.json`
- `output/predictable_miss_rand_linearity_check.json`
- `output/predictable_miss_combo_linearity_check.json`

简单分析：这个方向指出了一个非常接近 target 的缺失形状，但 L2D/LLC 与其他模块组合时存在强交互，不能作为完整模块入库。后续可以考虑加强 arena 隔离，或者把它拆成只承诺 branch/L1D/DTLB 的局部模块，禁止 solver 用它拟合 L2D/LLC。

## 总结

本轮真正成功入库的方向是：

- `data_pressure`：补 D-side / DTLB / L2D / LLC 可控压力；
- `fetch_pressure`：补 branch retired / branch miss / L1D hit 可控压力。

失败或暂缓入库的方向是：

- `branch_pressure` 常规扩展：局部可用，但完整线性形状不稳定；
- `predictable_miss`：单模块形状很接近 target，但组合 L2D/LLC 不线性。

当前结论是：模块库已经比旧版本更完整，但还不能保证 `gromacs_stmv_28M_np1` 已经可拟合。剩余最大缺口是低 `br_mis_pred` 的高 branch-retired 模块，以及能在组合中稳定保持 L2D/LLC 线性的中等 miss 模块。



新的fit拟合流程是 真正的全搜索吗？会不会出现搜不到的情况？（针对这种，我需要你做个实验，用现在的参数库 随机搭配组合生成50组 target，（也就是随机选择N个模块，然后这N个模块的权重也随机）。然后对每一项指标都添加波动（例如10%左右的偏差），然后看是否能拟合出来。
实验新起一个文件夹，写一个python文件自动生成target然后调用fit拟合脚本。实验日志记录记录在文件夹的log中，每一条实验记录要包括 选择了哪些模版，模版的参数做的波动幅度是多少，然后拟合的结果是什么，参考之前log实现的画表格的方式，将这三组数据进行记录，横坐标就是 原始、波动后、拟合结果，然后百分比则是比较 拟合结果和波动后的