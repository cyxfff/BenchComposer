# icache_test

这个仓库现在只保留一条主路径：

- 4 个 instruction 模块
- 每个 instruction 模块都挂载一份 attached-data
- 用单模块 sweep 和多模块组合实验检查硬件计数是否近似线性相加

旧的 standalone data 模块和旧的 `mixed_region_loop` 组合入口已经不再作为当前工作流的一部分。

**当前模块**

- `hot_region_loop`
- `fetch_amplifier`
- `cold_block_sequence`
- `itlb`

## 目录

- [suites/definitions.py](/home/tchen/icache_test/suites/definitions.py:1)
  负责定义 instruction 参数扫法、data 模板、single/combo suite
- [tools/run_single_module.py](/home/tchen/icache_test/tools/run_single_module.py:1)
  单模块 offline sweep：本地批量生成/编译，目标机按绑定核并发运行，本地解析日志
- [tools/run_combo_linearity.py](/home/tchen/icache_test/tools/run_combo_linearity.py:1)
  跑随机组合线性实验，验证组合指标是否近似可相加
- [tools/generate_from_labels.py](/home/tchen/icache_test/tools/generate_from_labels.py:1)
  根据字符串 case 或 `caseA+caseB` 组合生成目标程序并可直接运行，方便手动排查和合成后校验
- [generator/pipeline.py](/home/tchen/icache_test/generator/pipeline.py:1)
  把配置展开成 C 源码
- [modules/mixed_region.py](/home/tchen/icache_test/modules/mixed_region.py:1)
  负责 attached-data 的 node ring、stride、page traversal、ldr 注入底座
- [fit/settings/fit_config.json](/home/tchen/icache_test/fit/settings/fit_config.json:1)
  当前拟合流程的输入配置：候选 CSV、目标指标、阈值和搜索参数
- [fit/solvers/raw_count_sparse_solver.py](/home/tchen/icache_test/fit/solvers/raw_count_sparse_solver.py:1)
  主拟合入口：把单模块候选库拟合成一组稀疏组合
- [fit/validation/validate_fitted_bench.py](/home/tchen/icache_test/fit/validation/validate_fitted_bench.py:1)
  读取 best plan，重新生成组合 benchmark 并实际跑一次做校验
- [fit/core/candidate_pool.py](/home/tchen/icache_test/fit/core/candidate_pool.py:1)
  拟合共用的候选池加载、指标归一和误差计算工具

## 运行

常用参数统一放在 [config/run_config.toml](/home/tchen/icache_test/config/run_config.toml:1)，平时优先改配置文件，不推荐把一长串参数写在命令行里。

配置分三段：

- `[benchmark_defaults]`: 单个 benchmark 的基础默认值，包含 `iters`、`warmup_iters`、`rounds`、默认核号和默认内存策略。
- `[single]`: 单模块 offline sweep，包含 `cpu_cores`、case 过滤、prepare/analyze 输出路径、编译器覆盖。
- `[combo]`: 组合线性验证，包含组合规模、采样数量、shuffle 轮数、并发和绑定核。
- `[labels]`: 手动字符串生成/运行，包含 label 表达式、输出 C 文件、默认 profile、是否运行。

`config/` 现在也按职责拆开了：

- [config/metrics.py](/home/tchen/icache_test/config/metrics.py:1): 原始 metric 和派生 metric 常量
- [config/profiles.py](/home/tchen/icache_test/config/profiles.py:1): Linux / OHOS build+run profile，和 `build_knobs()`
- [config/base_config.py](/home/tchen/icache_test/config/base_config.py:1): benchmark 基础模板、展开函数、`build_base_cfg()`
- [config/config.py](/home/tchen/icache_test/config/config.py:1): 兼容层，保留旧 import 入口

### 单模块 offline sweep

单模块流程已经改成配置文件驱动，不再把 case 数、核号等作为位置参数传给脚本。也就是说下面这些不是当前用法：

```bash
python3 tools/run_single_module.py -prepare 128
python3 tools/run_single_module.py prepare 128
```

如果想改“跑多少个 case”，编辑 [config/run_config.toml](/home/tchen/icache_test/config/run_config.toml:1)：

```toml
[single]
max_cases = 128
```

如果想改“目标机上绑定哪些核并发跑”，编辑：

```toml
[single]
cpu_cores = [0, 31, 63, 127]
```

这里列几个核就会起几个 worker；每个 worker 都是单进程 benchmark，只是分别绑定到对应核上跑。比如上面是 4 个进程并发；如果只想绑定一个核，就写成 `cpu_cores = [128]`。

如果想改“本地 prepare 阶段生成/编译并发数”，编辑：

```toml
[single]
prepare_jobs = 4
```

本地 prepare：

```bash
python3 tools/run_single_module.py prepare
```

裸跑也等价于 prepare：

```bash
python3 tools/run_single_module.py
```

上传生成的 offline 目录到目标机后运行：

```bash
cd <uploaded_folder>
sh run.sh
```

`prepare` 会把 `[single]` 里的 `cpu_cores`、`iters`、`rounds` 写到 offline 目录的 `run.env`，`run.sh` 会自动读取。

下载日志后本地 analyze：

```bash
python3 tools/run_single_module.py analyze
```

少数临时覆盖仍然可以用命令行参数，例如：

```bash
python3 tools/run_single_module.py prepare --max-cases 128
python3 tools/run_single_module.py prepare --cpu-cores "0 31 63 127"
```

但常规使用建议只改 `config/run_config.toml`，这样脚本命令保持固定，不需要每次记一长串参数。

组合线性实验：

```bash
python3 tools/run_combo_linearity.py
```

先跑一个小样本 smoke：

```bash
python3 tools/run_combo_linearity.py --total-groups 4 --shuffle-rounds 1
```

根据字符串生成并运行一个手动排查用 benchmark：

```bash
python3 tools/generate_from_labels.py
```

## 拟合

`fit/` 现在按“配置 / 候选池工具 / 求解器 / 验证”拆开：

- `fit/settings/`
  放拟合输入配置
- `fit/core/`
  放候选库、指标工具和候选导出工具
- `fit/solvers/`
  放 Python 稀疏求解器和可选 C 求解器
- `fit/validation/`
  放拟合后组合程序生成与回跑校验
- `fit/reporting/`
  放 markdown 报告生成脚本

当前主流程默认直接使用单模块 offline analyze 的结果，也就是 [offline_run_single_module/result.csv](/home/tchen/icache_test/offline_run_single_module/result.csv:1)。不再依赖旧的 `output/merge_module_library.csv`。

### 1. 准备候选库

先完成单模块流程，拿到：

```bash
python3 tools/run_single_module.py prepare
# 目标机跑 run.sh
python3 tools/run_single_module.py analyze
```

拟合默认读取：

```text
offline_run_single_module/result.csv
```

如果你想换成别的候选库，改 [fit_config.json](/home/tchen/icache_test/fit/settings/fit_config.json:1) 里的：

```json
"candidate_csv": "offline_run_single_module/result.csv"
```

### 2. 配目标和搜索参数

核心配置都在 [fit_config.json](/home/tchen/icache_test/fit/settings/fit_config.json:1)：

- `target`
  你想逼近的目标指标，既可以放 raw count，也可以放 MPKI / miss rate
- `fit_total_instructions`
  用来把 MPKI / miss rate 目标反推出 raw count 目标时的总指令规模
- `primary_count_mpki_threshold`
  自动划分主指标/次指标时，MPKI 大于这个阈值的 raw count 会优先作为主指标拟合
- `primary_metrics` / `secondary_metrics`
  可以手工指定主指标和次指标；默认 `auto`
- `count_scale_mpki_threshold`
  区分“大计数”和“小计数”的阈值
- `search_config`
  beam search / NNLS / top-k / 并发参数
  其中比较关键的几个新开关是：
  `prefilter_top_candidates` 先按单模板拟合残差预筛候选池；
  `prefilter_keep_per_module` 给每个模块保留少量代表，避免被全局 top-n 全挤掉；
  `continue_after_feasible_depths` 找到可行解后继续向下搜几层，不会一命中就立刻停；
  `integer_refine_steps` 对整数 repeat plan 做局部修正，通常会比简单四舍五入更稳。

当前求解器内部做的是：

1. 从候选 CSV 读取每个单模块 case；
2. 用 `outer_iters` 把计数还原成单次模板的 unit count；
3. 把 `target` 转成 raw count 目标向量；
4. 先用单模板残差给候选池打分，按配置做一次预筛；
5. 先按主指标做稀疏组合搜索，避免小 count 把 repeats 压得过小；
6. 次指标只参与评分，不直接主导 NNLS 系数求解；
7. 找到连续系数解后，先量化成整数 repeat，再做一轮局部增减修正；
8. 输出连续系数解和整数 repeat plan。

### 3. 跑拟合

现在默认走 `C++` 原生求解后端，`Python` 负责配置解析、候选预筛、统一评分、整数 repeat 修正和报告输出：

```bash
python3 fit/solvers/raw_count_sparse_solver.py
```

脚本会自动执行：

```bash
make -C fit/cpp
```

然后调用：

```text
fit/cpp/bin/raw_count_solver
```

如果你只是想调策略、排查实现细节，或者想和原生后端做对照，可以切回 Python 参考实现：

```bash
python3 fit/solvers/raw_count_sparse_solver.py --use-python
```

当前推荐的分工是：

1. `fit/cpp/`
   原生搜索内核，负责 beam search 和连续系数组合搜索；
2. `fit/solvers/raw_count_sparse_solver.py`
   负责 target 解析、候选预筛、主指标/次指标策略、整数化修正、结果导出；
3. `fit/reporting/`
   负责 markdown 报告生成；
4. `fit/validation/`
   负责把最佳组合重新生成为真实 benchmark 并回跑校验。

旧的 `fit/solvers/sparse_solver.c` 历史方案和对应 CLI 入口已经去掉，不再维护 `--use-c`、`--use-milp` 这些旧参数。

输出文件默认写到 `output/`：

- `output/raw_count_sparse_solver.log`
- `output/raw_count_sparse_solver_results.json`
- `output/raw_count_sparse_solver_best.json`
- `output/raw_count_sparse_solver_report.md`

其中 `best.json` 是后续验证脚本默认读取的 plan。

如果你改了 `candidate_csv`，或者单模块候选库的 case label 已经换过一轮，那么旧的 `output/raw_count_sparse_solver_best.json` 很可能就不能再拿来做验证了。遇到这种情况，先重新跑一遍 solver，再用新的 best plan 做校验。

### 4. 跑拟合后校验

拟合得到 `best.json` 后，可以直接把它重新生成成一个真实组合 benchmark，再实际运行一遍：

```bash
python3 fit/validation/validate_fitted_bench.py
```

也可以手工指定一个结果文件：

```bash
python3 fit/validation/validate_fitted_bench.py output/raw_count_sparse_solver_best.json
```

这个脚本会：

1. 读取 `best_result` 里的 `repeat_plan_integer`；
2. 回查候选 case 的原始参数；
3. 生成一个真实组合 C 程序；
4. 编译并运行；
5. 把实际跑出来的指标和目标指标逐项对比。

校验输出默认写到：

```text
output/fitted_bench_validation.csv
```

如果要把 validation 结果也并进 markdown 报告：

```bash
python3 fit/reporting/generate_fit_report.py \
  --best-json output/raw_count_sparse_solver_best.json \
  --validation-csv output/fitted_bench_validation.csv \
  --output output/raw_count_sparse_solver_report.md \
  --title "Raw Count Sparse Solver Report"
```

### 5. 当前注意点

当前这批单模块数据来自一次“单 perf group”运行，所以 instruction 侧指标更可靠，D-cache / D-TLB / LLC 侧有一部分 `<not counted>`。如果拟合目标主要是 I-cache / I-TLB，这批候选库可以直接用；如果要强依赖 D-side 指标，建议先用已经修正成 2 组 event 的 `run.sh` 重跑单模块结果，再做拟合。

## instruction 参数

### `hot_region_loop`

- `size`
  指令 footprint，单位 B，内部按 64B 对齐
- `branch_pairs_per_unit`
  每个 64B 指令单元里插入多少对 always-not-taken 条件分支
- `region_reps`
  每轮外层迭代执行多少次

当前 sweep 在 [definitions.py](/home/tchen/icache_test/suites/definitions.py:259)：

- `size`: `4096, 8192`
- `branch_pairs_per_unit`: `2, 3, 4`

### `fetch_amplifier`

- `blocks`
  basic block 数量
- `direct_run_len`
  连续直接跳转长度
- `branch_pairs_per_block`
  每个 block 里插入多少对 always-not-taken 条件分支
- `block_slots`
  每个 block 的指令 slot 数
- `layout`
  block 物理布局
- `region_reps`

当前 sweep 在 [definitions.py](/home/tchen/icache_test/suites/definitions.py:268)：

- `blocks`: `64, 128`
- `direct_run_len`: `1, 2, 4, 8`
- `branch_pairs_per_block`: `0, 1, 2, 4`
- `block_slots`: 固定 `16`
- `layout`: 固定 `linear`

### `cold_block_sequence`

- `blocks`
- `direct_run_len`
- `layout`
- `region_reps`

当前 sweep 在 [definitions.py](/home/tchen/icache_test/suites/definitions.py:281)：

- `blocks`: `1000, 2000, ..., 20000`
- `direct_run_len`: `1, 2, 4, 8, 16`
- `layout`: `in_page_shuffle`, `linear`

### `itlb`

- `funcs`
  函数数量，主要控制代码页数量和 ITLB 压力
- `lines_per_page`
  每页放几条代码行
- `mode`
  当前固定 `chain`
- `direct_run_len`
- `region_reps`

当前 sweep 在 [definitions.py](/home/tchen/icache_test/suites/definitions.py:290)：

- `funcs`: `256, 512, 1024, 2048, 4096`
- `lines_per_page`: `1, 2`
- `direct_run_len`: `0, 4`

## attached-data 参数

attached-data 不再按旧的“64B cache line 个数”描述，而是按 `8B node` 建模。

### 核心语义

- `data_pool_nodes`
  pool 中参与 pointer ring 的节点总数
- `data_nodes_per_page`
  每页放多少个 node
- `data_pages`
  派生出的页数，`ceil(data_pool_nodes / data_nodes_per_page)`
- `data_mode`
  ring 的访问顺序
- `data_stride_nodes`
  `node_stride` 模式下的步长
- `data_stride_pages`
  `page_stride` 模式下的步长
- `fusion_ldr_per_unit`
  每个 64B instruction unit 中插入多少条 `ldr x11, [x11]`
- `region_reps`

### 访问模式

- `linear`
  按页序、页内 node 序顺次连成 ring
- `node_stride`
  在所有 node 的平铺序列上按步长循环
- `page_stride`
  页顺序按 stride 循环，页内 node 顺序固定
- `line_shuffle`
  当前保留在 runtime 底座里，但默认 sweep 不再使用
- `random`
  全局随机打乱

实现见 [mixed_region.py](/home/tchen/icache_test/modules/mixed_region.py:20) 和 [mixed_region.py](/home/tchen/icache_test/modules/mixed_region.py:102)

## data 模板

data 现在分 3 个模板族，每个模板族内部继续做参数遍历。

定义见 [definitions.py](/home/tchen/icache_test/suites/definitions.py:135)

### `hot`

目标：小 data pool，尽量留在小 cache 层级里，观察高命中、预取、短 stride 的影响

- pool 大小：`2k, 4k, 8k, 16k`
- mode：`node_stride`, `random`
- `data_nodes_per_page`：固定 dense，等于 `512`
- `data_stride_nodes`：`1, 2, 4, 8, 16, 32, 64, 128`

### `cold`

目标：让工作集逐渐跨出 L1D、L2、LLC，重点看 D-cache 容量效应，不主动制造 DTLB 压力

- pool 大小：`64k, 128k, 256k, 512k, 1m, 2m, 4m`
- mode：`node_stride`, `random`
- `data_nodes_per_page`：固定 dense，等于 `512`
- `data_stride_nodes`：`1, 2, 4, 8, 16, 32, 64, 128, 256, 512, 1024, 2048`

### `dtlb`

目标：显式制造跨页访问，主要打 DTLB，不再追求 cache 层级拟合

- pool 大小：`16m, 32m, 64m, 128m, 256m, 512m, 1g`
- mode：`page_stride`, `random`
- `data_nodes_per_page`：`1, 2, 4, 8`
- `data_stride_pages`：`1, 2, 3, 4, 5, 7, 9, 17, 33, 65, 129, 257`

## case label

case label 由 instruction 前缀和 attached-data 后缀组成。

例子：

```text
hot_b64_bp2_r100_hot_2k_nstr_n256_p1_np512_l1_sn1
```

拆开看：

- `hot_b64_bp2_r100`
  `hot_region_loop`
  `b64` 表示 64 个 64B unit，也就是 `4096B`
  `bp2` 表示 `branch_pairs_per_unit=2`
  `r100` 表示 `region_reps=100`
- `hot_2k_nstr_n256_p1_np512_l1_sn1`
  `data_template=hot`
  `data_level=2k`
  `nstr` 表示 `node_stride`
  `n256` 表示 `data_pool_nodes=256`
  `p1` 表示 `data_pages=1`
  `np512` 表示 `data_nodes_per_page=512`
  `l1` 表示 `fusion_ldr_per_unit=1`
  `sn1` 表示 `data_stride_nodes=1`

label 格式实现见 [labels.py](/home/tchen/icache_test/suites/labels.py:68)

## 内存策略

组合实验默认使用：

- `allocator=arena`
- `prefault=1`
- `warmup_iters=1`

含义：

- `arena`
  所有 attached-data region 从同一个大 `mmap` arena 中切出来，虚拟地址更可控
- `prefault=1`
  测量前逐页 touch，排除首次缺页噪声
- `warmup_iters=1`
  在 perf 统计前先跑一轮完整工作负载

内存布局会在运行输出里打印：

- `arena_span`
- 每个 `data_region`
- 每个 `code_region`

## 输出

### `output/*.csv`

原始结果表。主组合实验默认写：

- `output/combo_linearity.csv`

### `output/*.md`

把 CSV 转成更适合人工看的摘要表。

### CSV 主要字段

当前 CSV 首列只保留当前主路径所需字段：

- `suite, case, order_tag, modules`
- `hot_region_loop_*`
- `fetch_amplifier_*`
- `cold_block_sequence_*`
- `itlb_*`
- `seed, opt_level, iters, warmup_iters, rounds, cpu_core`
- `memory_allocator, memory_advice, memory_arena_gap_bytes, memory_arena_hint, memory_prefault`
- 原始 perf counters
- 派生指标：miss rate、MPKI、IPC

这些字段由 [config/base_config.py](/home/tchen/icache_test/config/base_config.py:130) 的 `flatten_cfg()` 统一展开。

## 当前约定

- 默认研究对象只有 4 个 instruction 模块
- data 一律通过 attached-data 注入
- 不再维护旧 standalone data 路径
- 不再维护旧 `mixed_region_loop` 组合入口
