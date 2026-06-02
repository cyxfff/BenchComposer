# 100 模块混入 3 cold + 3 itlb 的线性排查

## 实验目的

另一台机器上出现模块组合预测值和真实值偏离的问题。这里用当前机器做受控排查，核心问题是：偏离到底来自架构差异、程序生成/预测逻辑、hot 模块太多、repeat=100 太少，还是一次组合里模块数量太多。

## 代码修复

本轮发现两个程序侧问题：

1. `fit/validation/validate_fitted_bench.py` 原来解析 `cold_block_sequence` 标签时只接受 `lin|bitrev|shuffle`，但候选库里有大量 `cold_b..._linear_...`，导致含 cold 的组合无法生成。已补充 `linear` 解析。
2. `experiments/hot_fetch_combo_linearity/run_hot_fetch_combo_linearity.py` 原来预测值复用了 fit solver 的 `effective_repeat_amount()`。这个函数会让低 MPKI 指标不随 repeat 放大，适合拟合时抑制噪声，但不适合线性实验。线性实验应该使用 `repeat_count * unit_count`。脚本已增加 `--prediction-mode {linear,solver}`，默认改为 `linear`。

这两个问题会造成误判：尤其是 `l1i_cache_refill:u`，在 solver 预测口径下看起来偏差接近 100 倍；改成真实线性口径后，cold/itlb 组合中的 `l1i_cache_refill:u` 基本能对上。

## 实验组合

所有实验均为 `repeat=100`、`iters=1`、`rounds=1`，无 large repeat。

| 实验 | 输出目录 | 目的 |
| --- | --- | --- |
| 6 hot/fetch | `single_6_hot_r100_linear` | 看小规模 hot/fetch 是否已经有偏差 |
| 6 cold+itlb | `single_6_3cold_3itlb_r100_linear` | 隔离 cold/itlb 模块本身 |
| 100 hot/fetch | `single_100_hot_r100_linear` | 看 100 个 mostly hot/fetch 的组合效应 |
| 100 + 3 cold + 3 itlb | `single_100_hot_3cold_3itlb_r100_linear` | 用户指定场景 |

## 关键结果

只看预测值大于等于 100000 的稳定指标：

| 实验 | 大多数稳定指标 | 主要异常 |
| --- | --- | --- |
| 6 hot/fetch | 只有 `instructions`、`br_retired` 足够大，误差约 1-2% | 其他指标预测计数太小，不适合用百分比判断 |
| 6 cold+itlb | 指令、branch、I-cache refill、D-side、TLB、L2D 多数在 0-7% | `ll_cache_miss:u` 为 -68.36% |
| 100 hot/fetch | 指令、branch、L1D/TLB 多数在 0-11% | `l2d_cache_refill:u` +81.06%，`ll_cache:u` +73.45%，`ll_cache_miss:u` +159.06% |
| 100 + 3 cold + 3 itlb | 指令、branch、I-cache refill、D-side、TLB、L2D 多数在 0-8% | `ll_cache:u` +15.45%，`ll_cache_miss:u` +88.41% |

用户指定场景的完整结果：

| metric | predicted | measured | rel_error |
| --- | ---: | ---: | ---: |
| `instructions:u` | 101729270.926049 | 101854942 | +0.12% |
| `br_retired:u` | 7655742.934996 | 7673380 | +0.23% |
| `br_mis_pred:u` | 747844.022922 | 753033 | +0.69% |
| `l1i_cache:u` | 23322135.227780 | 24180161 | +3.68% |
| `l1i_cache_refill:u` | 9574147.590853 | 9654097 | +0.84% |
| `l1d_cache:u` | 19919188.488406 | 19957786 | +0.19% |
| `l1d_cache_refill:u` | 2819330.103834 | 2939212 | +4.25% |
| `l1d_tlb:u` | 21487775.342779 | 21611386 | +0.58% |
| `l1d_tlb_refill:u` | 1137610.919580 | 1146616 | +0.79% |
| `l2d_cache:u` | 54919711.669634 | 55130471 | +0.38% |
| `l2d_cache_refill:u` | 17201660.526245 | 18537788 | +7.77% |
| `l2d_tlb:u` | 1137775.550567 | 1147429 | +0.85% |
| `l2d_tlb_refill:u` | 123520.235795 | 130613 | +5.74% |
| `ll_cache:u` | 8000559.266924 | 9236345 | +15.45% |
| `ll_cache_miss:u` | 1252248.588873 | 2359365 | +88.41% |

## 判断

1. 不是单纯的程序完全不能线性组合。指令数、branch、L1D、DTLB、L2D/TLB 这些高计数指标在用户指定的 100 模块场景下基本可以线性相加，多数误差在 0-8%。
2. 原先最夸张的 `l1i_cache_refill` 偏差主要是预测口径错误：线性实验不应该使用 solver 的低计数不放大规则。修正后，`l1i_cache_refill` 在 cold/itlb 场景中误差约 0.84%。
3. repeat=100 对小组合里的小事件确实太少。6 hot/fetch 中很多指标预测只有几十到几千，百分比会被噪声和固定开销放大，不能直接当作线性失败。
4. “100 个模块太多”不是唯一根因。6 cold+itlb 已经能看到 `ll_cache_miss` 偏差；100 hot/fetch 也有 LLC 相关偏差。因此 LLC miss 不是由“强制 3 cold + 3 itlb”单独触发。
5. 真正不稳定的是 LLC/末级 cache miss 维度。它更像状态相关指标：模块顺序执行后，前一个模块留下的 LLC residency、replacement 状态、预取/写分配状态会影响后一个模块。即使代码是 A...A B...B，不是 ABAB，B 仍然会继承 A 执行后的 cache 状态；这和指令/branch 这类局部计数不同。

## 对另一台机器问题的解释

如果另一台机器也是 LLC 或 L2 refill/miss 偏差很大，而指令、branch、L1D/TLB 大体能对上，那么更可能是架构/微架构 cache 行为差异或 LLC 状态继承导致，不是模块生成完全错误。如果另一台机器连 `instructions:u`、`br_retired:u`、`l1d_cache:u` 都大幅偏离，那才更像程序生成、perf event 映射、编译选项或运行环境不同。

## 另一台机器截图结果的补充判断

用户提供的另一台机器结果不是本机这类“多数指标线性、LLC/miss 不稳”的形态。截图中 `device` 相对 `pred` 在几乎所有指标上都系统性偏低：

| 指标类型 | 截图中的现象 | 判断 |
| --- | --- | --- |
| `instructions` | `pred≈4.3e8`，`device≈3.74e8`，约 -13% | 指令数本应最接近，偏这么多通常不是 cache 架构差异 |
| `br_retired` / `br_mis_pred` | 约 -23% | branch 也系统性偏低，说明执行量或事件口径可能不一致 |
| I-side cache/TLB | 多数 -23% 到 -58% | 不只是 I-cache refill 噪声 |
| D-side cache/TLB | 多数 -55% 到 -89% | D-side 也整体偏低，像归一化/运行轮数/事件映射问题 |
| LLC | `ll_cache` 约 -64%，`ll_cache_miss` 约 -99% | LLC 仍然可能受架构影响，但它不是唯一异常 |

因此这张表优先不应解释为“hot 太多”“100 个模块太多”或“repeat=100 太少”。如果只是这些原因，`instructions`、`br_retired`、`l1d_cache` 不应该一起大幅低于预测。更可能的方向是：

1. `pred` 和 `device` 的 repeat/iters 口径不一致，例如生成时 `region_reps=100`，但预测按另一套 repeat_multiplier 或 completed_iters 算。
2. 另一台机器的 runner 可能没有完整执行完目标 iters，或被超时/信号提前结束；需要检查 raw log 里的 `completed_iters`、退出码、运行秒数。
3. perf event 名或事件组在另一台机器上的含义不完全一致，尤其是 ARM/不同内核/不同 PMU 下 cache/TLB 事件可能映射不同。
4. 编译目标、优化参数、sysroot 或二进制版本不同，导致实际代码形态和本机预测用的候选库不一致。
5. 候选库 CSV 来自本机，但 device 在另一台机器上运行。这样 `pred` 用的是本机单位向量，`device` 用的是另一台机器实测，跨机器本来就不能要求 raw event 线性一致；至少要在另一台机器上重新采单模块库，才能判断模块是否线性。

最关键的排查顺序：

1. 先只跑一个单模块，比较 `pred` 和 `device` 的 `instructions`。如果单模块 `instructions` 就差 10% 以上，先不要看 cache。
2. 再跑 6 个模块组合，确认 `instructions` 是否等于 6 个模块预测和。如果不等，查 repeat/iters/生成代码。
3. 确认 `instructions`、`br_retired` 能对上后，再看 L1/L2/LLC。否则 cache 误差没有解释价值。
4. 如果另一台机器是不同架构或不同 PMU，必须在那台机器上重建 `augmented_module_library.csv`，不能直接复用本机候选库做 raw count 预测。

下一步建议：

1. 在线性实验中固定使用 `--prediction-mode linear`。
2. 对 LLC 类指标单独建立“可线性验证门槛”：只接收 repeat sweep 后稳定且组合误差可控的模块。
3. 如果目标是拟合 gromacs，LLC miss 不能直接和 hot/fetch/cold/itlb 共享一套线性假设；需要专门设计 LLC miss 模块，并单独验证组合线性。
