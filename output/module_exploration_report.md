# Module Exploration Report

## 目标

本轮目标是补齐 `gromacs_stmv_28M_np1` 拟合缺失的模块维度。这里的“模块”按当前规则定义为：

- 单模块自身可以随重复次数 `count` 近似成倍增长；
- 与其他已验证模块组合后，主要指标可以近似线性相加；
- 通过上述验证后，才允许进入 `output/augmented_module_library.csv` 并参与拟合。

当前 target 来自 `fit/settings/fit_config.json`，关键指标如下：

| metric | target | MPKI |
| --- | ---: | ---: |
| `instructions:u` | 11,008,347,933 | 1000.0000 |
| `br_retired:u` | 2,190,096,520 | 198.9487 |
| `br_mis_pred:u` | 59,341,600 | 5.3906 |
| `l1i_cache_refill:u` | 3,045 | 0.0003 |
| `l1d_cache:u` | 3,512,066,480 | 319.0367 |
| `l1d_cache_refill:u` | 30,193,969 | 2.7428 |
| `l1d_tlb_refill:u` | 19,048,941 | 1.7304 |
| `l2d_cache_refill:u` | 43,336,961 | 3.9367 |
| `ll_cache_miss:u` | 21,547,474 | 1.9574 |

## 之前为什么拟合不出

`output/raw_count_sparse_solver_report.md` 里的旧拟合结果显示：

- `feasible=False`
- `integer_feasible=False`
- integer plan 对 `instructions:u` 仍低 78.14%
- integer plan 对 `br_retired:u` 仍低 90.25%
- `l1d_cache_refill:u` 低 58.80%
- `l1d_tlb_refill:u` 低 45.98%
- `l2d_cache_refill:u` 低 29.28%
- `ll_cache_miss:u` 已经接近，误差 2.94%

这说明旧候选库不是简单“搜索不够”，而是基向量不够。旧库里能制造 LLC miss / DTLB miss 的模板，会同时带来过多或过少的 branch、instruction、I-side 噪声；能补 instruction / branch 的模板，又缺少 target 需要的 D-side 压力。求解器只能在少数极端模板之间折中，无法同时满足：

- 高 `br_retired`，但 `br_mis_pred` 只有约 5.39 MPKI；
- 极低 `l1i_cache_refill`；
- 中等 `l1d_cache_refill / l1d_tlb_refill / l2d_cache_refill / ll_cache_miss`；
- 很高 `l1d_cache`。

因此本轮探索重点不是继续调 solver，而是增加新的、可线性组合的模块维度。

## 已成功入库：`data_pressure`

`data_pressure` 是独立 pointer-chase data 模块，用小固定代码体反复访问可控 data ring。验证文件：

- `output/data_pressure_linearity_check.json`
- `output/data_pressure_linearity_check.md`
- `output/data_pressure_module_library.csv`
- `output/data_pressure_hot_module_library.csv`

典型验证配置为 `data_pages=32768`、`data_nodes_per_page=1`、`data_mode=page_stride`、`access_count=4096`。重复倍率结果：

| count | instructions | l1d_refill | l1d_tlb_refill | l2d_refill | ll_miss |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1 | 1.000x | 1.000x | 1.000x | 1.000x | 1.000x |
| 2 | 1.984x | 2.002x | 1.999x | 1.985x | 1.992x |
| 4 | 3.951x | 4.002x | 3.999x | 3.950x | 3.979x |
| 8 | 7.887x | 8.006x | 7.997x | 7.890x | 7.962x |

结论：D-side / DTLB / L2D / LLC 主信号随 `count` 近似成倍增长，满足入库条件。

为什么能推进拟合：它把原先只能由 instruction 模块附带产生的 D-side 压力拆成了独立维度。solver 可以单独增加 `l1d_cache_refill / l1d_tlb_refill / l2d_cache_refill / ll_cache_miss`，而不必同时引入大量 branch miss 或 I-cache miss。

当前状态：已追加到 `output/augmented_module_library.csv`。

## 已成功入库：`fetch_pressure`

`fetch_pressure` 是本轮新增的 fetch/branch/data-hit 压力模块，已接入：

- `modules/fetch_pressure.py`
- `modules/manager.py`
- `config/base_config.py`
- `generator/args.py`
- `generator/memory.py`
- `generator/pipeline.py`
- `suites/definitions.py`
- `suites/labels.py`
- `suites/runner.py`
- `fit/core/candidate_pool.py`
- `fit/validation/combo_codegen.py`

验证文件：

- `output/fetch_pressure_linearity_check.json`
- `output/fetch_pressure_linearity_report.md`
- `output/fetch_pressure_module_library.csv`

通过验证的子方向是 `hot-hit fetch + hot-hit data burst`。入库判据只看主信号 `instructions / br_retired / br_mis_pred / l1d_cache`；其余 miss 计数在 count=1 时低于 1 MPKI，按噪声地板处理，不作为该模块的承诺信号。

已接受的 3 个 case：

- `fpress_b128_d1_bp2_s16_a512_r1_lin_n512_p1_np512`
- `fpress_b128_d1_bp4_s16_a512_r1_lin_n512_p1_np512`
- `fpress_b256_d1_bp2_s16_a2048_r1_lin_n512_p1_np512`

其中第一个 case 的倍率：

| metric | x1 | x2 ratio | x4 ratio | x8 ratio |
| --- | ---: | ---: | ---: | ---: |
| `instructions:u` | 4,020,110 | 1.995 | 3.984 | 7.961 |
| `br_retired:u` | 651,999 | 1.992 | 3.977 | 7.946 |
| `br_mis_pred:u` | 125,279 | 1.974 | 3.938 | 7.865 |
| `l1d_cache:u` | 1,180,730 | 1.989 | 3.965 | 7.924 |

结论：作为 high-branch / high-L1D-hit 模块，`fetch_pressure` 可重复放大，满足入库条件。

为什么能推进拟合：target 的 `br_retired` 约 198.95 MPKI，旧拟合 integer plan 对 `br_retired` 低 90.25%。`fetch_pressure` 提供了一个可放大的 branch retired 和 L1D hit 维度，可以补旧库最缺的 instruction/branch 侧总量。不过它的 `br_mis_pred` MPKI 仍偏高，因此它不是最终答案，只是把拟合空间往 target 方向推进。

当前状态：已追加到 `output/augmented_module_library.csv`。

## 失败方向：`branch_pressure` 常规扩展

验证文件：

- `output/branch_pressure_linearity_check.json`
- `output/branch_pressure_cold_linearity_check.json`
- `output/branch_pressure_expansion_report.md`

探索过的方向包括：

- 4K hot linear；
- 128K node-stride + 16K code；
- 32M page-stride + 16K code。

结果：

- 4K hot linear 的 `instructions / br_retired / l1d_cache` 可以放大，但 miss 类计数基本在噪声地板附近，不适合作为 miss 模块；
- 128K node-stride 的 `l2d_cache_refill / ll_cache_miss` 不随 count 放大；
- 32M page-stride 的 `l1d_cache_refill / l1d_tlb_refill` 很线性，但 `ll_cache_miss` x8 只有 4.167x，不能作为完整 LLC 模块。

结论：这些方向不能按“完整可线性相加模块”入库。它们说明 `branch_pressure` 可以产生一些需要的局部信号，但还没有形成稳定、可组合的 target 维度。

## 新尝试但未入库：`predictable_miss` 低访问分支压力族

为了补 target 的“高 `br_retired`、低 `br_mis_pred`、中等 D-side miss”形状，本轮尝试了一个新的参数族：

- `branch_pressure` code footprint 16K；
- `branch_pairs_per_unit=4`；
- data pool 8192 pages，每页 1 个 node；
- `access_count=8/16/32/64`；
- `page_stride` 和 `random` 两种访问模式。

probe 文件：

- `output/predictable_miss_probe.json`
- `output/predictable_miss_linearity_check.json`
- `output/predictable_miss_rand_linearity_check.json`
- `output/predictable_miss_combo_linearity_check.json`

其中 `access_count=8` 的单模块形状很接近缺失方向：

| case | br MPKI | br_mis MPKI | l1d_refill MPKI | l1d_tlb_refill MPKI | l2d_refill MPKI | ll_miss MPKI |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `bp16k_a8_page_stride` | 249.31 | 0.26 | 2.03 | 2.08 | 5.27 | 3.77 |
| `bp16k_a8_random` | 249.31 | 0.25 | 2.03 | 2.08 | 5.44 | 3.72 |

单模块 `count=1/2/4/8` 验证也比较好：

| metric | x2 ratio | x4 ratio | x8 ratio |
| --- | ---: | ---: | ---: |
| `instructions:u` | 1.994 | 3.981 | 7.956 |
| `br_retired:u` | 1.994 | 3.983 | 7.960 |
| `l1d_cache_refill:u` | 1.966 | 3.900 | 7.760 |
| `l1d_tlb_refill:u` | 1.987 | 3.960 | 8.140 |
| `l2d_cache_refill:u` | 1.798 | 3.436 | 6.662 |
| `ll_cache_miss:u` | 1.959 | 3.775 | 6.719 |

但组合验证失败。把该方向与已入库的 `fetch_pressure` 组合后，关键结果是：

| metric | expected sum | measured combo | rel err |
| --- | ---: | ---: | ---: |
| `instructions:u` | 3,279,939 | 3,270,451 | -0.29% |
| `br_retired:u` | 677,567 | 675,819 | -0.26% |
| `br_mis_pred:u` | 50,616 | 49,521 | -2.16% |
| `l1d_cache:u` | 486,926 | 482,210 | -0.97% |
| `l1d_cache_refill:u` | 3,543 | 3,207 | -9.48% |
| `l1d_tlb_refill:u` | 3,522 | 3,658 | 3.86% |
| `l2d_cache_refill:u` | 9,649 | 17,007 | 76.26% |
| `ll_cache_miss:u` | 6,446 | 14,464 | 124.39% |

结论：这个方向作为 `instructions / br_retired / l1d_cache / l1d_tlb_refill` 的局部形状很有价值，但不能承诺 `l2d_cache_refill / ll_cache_miss` 线性相加。按当前规则，它还不能作为完整新模块入库。

为什么仍然有参考价值：它指出了一个非常接近 target 的缺失形状，尤其是高 branch retired + 极低 branch mispredict。但下一步需要解决它与 fetch/data 模块共享缓存层级时的 L2D/LLC 交互，可能需要更强的 arena 隔离、更小 data access、或把它定义成“只承诺 branch/L1D/DTLB，不承诺 L2D/LLC”的局部模块。

## 对拟合的影响

本轮结束后，候选库 `output/augmented_module_library.csv` 已包含：

- 原始 `merge_module_library`: 7665 rows；
- `data_pressure_module_library`: 18 rows；
- `data_pressure_hot_module_library`: 6 rows；
- `branch_pressure_module_library`: 8 rows；
- `fetch_pressure_module_library`: 3 rows；
- 总计 7700 rows。

已经能明确推进拟合的成功模块是：

- `data_pressure`: 补 D-side / DTLB / L2D / LLC 可控维度；
- `fetch_pressure`: 补 branch retired / branch miss / L1D hit 可控维度。

它们可以让 solver 在两个原先耦合的方向上分开调节：一个负责 data miss 压力，一个负责 branch 和 L1D hit 压力。因此下一轮拟合相比旧报告更有机会降低 `instructions / br_retired / l1d_cache / l1d_cache_refill / l1d_tlb_refill / l2d_cache_refill` 的整体误差。

但还不能宣称 target 已可拟合，原因是：

- `fetch_pressure` 的 `br_mis_pred` MPKI 仍高于 target；
- `predictable_miss` 虽然单模块形状接近 target，但与其他模块组合时 L2D/LLC 不线性；
- target 的 `l1i_cache_refill` 只有 3045，I-side miss 空间极窄，任何冷代码模块都容易把它打爆。

## 推荐下一步

1. 重新运行 solver，使用当前 `output/augmented_module_library.csv`，观察 `fetch_pressure` 加入后是否被选中，以及 `br_retired / l1d_cache` 误差是否下降。
2. 对 `predictable_miss` 做隔离实验：使用 `allocator=arena`、`advice=nohugepage`、更大的 `arena_gap_bytes`，分别测试与 `data_pressure` 和 `fetch_pressure` 的组合线性。
3. 如果隔离后 L2D/LLC 仍不线性，则把该方向拆成局部模块，只承诺 `instructions / br_retired / l1d_cache / l1d_tlb_refill`，不要让 solver 用它拟合 `l2d_cache_refill / ll_cache_miss`。
4. 继续寻找低 `br_mis_pred` 的 branch retired 模块。target 需要约 198.95 MPKI 的 `br_retired`，但只允许约 5.39 MPKI 的 `br_mis_pred`；这是当前剩余最大缺口。

