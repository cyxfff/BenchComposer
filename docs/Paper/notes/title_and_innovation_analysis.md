# 论文标题与创新点分析

> 历史论文笔记：其中 OMP/NNLS 描述对应旧拟合器。当前实现已迁移为候选池 + MILP、硬约束与 Jaccard 多解，现行算法以 `docs/FITTING_ALGORITHM.md` 为准。

## 参考文献

Yang, Yikang; Wang, Lei; Zhan, Jianfeng. "A Linear Combination-Based Method to Construct Proxy Benchmarks for Big Data Workloads." Benchmarking, Measuring, and Optimizing, LNCS 14521, pp. 120-136, 2024. DOI: 10.1007/978-981-97-0316-6_8.

Zotero item key: `BLTHQ2JA`
BibTeX: `Paper/references/linear_combination_proxy_benchmarks.bib`
Indexed full text: `Paper/notes/linear_combination_fulltext.txt`

## 可选论文标题

1. BenchComposer: A Linearity-Aware Framework for Synthesizing Microarchitectural Proxy Benchmarks
2. Linearity-Aware Microbenchmark Composition for Hardware Counter Target Fitting
3. Composable Microbenchmarks for Reproducing Workload-Level Microarchitectural Events
4. From Module Libraries to Proxy Workloads: Sparse and Integer Benchmark Composition
5. A Verified Composition Framework for Hardware-Counter-Driven Proxy Benchmark Generation
6. Safe-Linearity Guided Benchmark Synthesis for Microarchitectural Workload Modeling
7. Counter-Accurate Proxy Benchmark Generation via Modular Pressure Decomposition
8. BenchComposer: Sparse Module Selection and Replay Validation for Proxy Benchmark Construction
9. Constructing Proxy Benchmarks with Linearity-Checked Microarchitectural Modules
10. Beyond Linear Combination: Validated Modular Benchmark Synthesis for Workload Proxying
11. Hardware Counter Target Fitting with Linearity-Tested Benchmark Modules
12. A Module-Based Proxy Benchmark Composer with Candidate Cleaning and Integer Replay

## 与 Linear Combination 文章的相似点

两者题意都落在 proxy benchmark generation：用一组可控程序片段组合出短运行时间、低依赖栈、硬件计数器特征接近真实 workload 的代理基准。

两者都把目标 workload 的微架构指标作为拟合目标，并依赖近似线性可加假设：程序片段连接后，硬件事件计数近似等于各片段计数之和；片段执行次数放大后，计数也近似放大。

两者都使用非负组合思想。Linear Combination 文献将问题转成线性方程系统并使用 NNLS；BenchComposer 当前流程则以 raw-count 向量为目标，经过候选清洗、OMP/NNLS 式稀疏选择、连续系数求解、整数 repeat 求解和 validation 回放。

## BenchComposer 可以强调的创新点

1. 从“假设线性”推进到“验证线性”

Linear Combination 文献主要在方法上假设 basic block 的连接和缩放满足线性可加，随后通过多轮迭代修正实际误差。BenchComposer 可以把创新点放在模块入库前的系统验证：单模块 count scaling 验证、组合线性实验、safe-linearity 组合过滤、异常组合诊断。这使线性可加不是默认前提，而是候选模块是否能被 solver 使用的准入条件。

2. 模块语义更细：按压力源解耦，而不是只按 basic block 类型粗分

文献的 basic blocks 分为 memory access、function access、branch prediction、arithmetic instruction。BenchComposer 可以突出更面向硬件事件维度的模块设计，例如 `data_pressure` 独立制造 D-side/DTLB/L2D/LLC 压力，`fetch_pressure` 补 branch retired/L1D hit/fetch 压力，并记录哪些形状因 L2D/LLC 交互而暂缓入库。这比粗粒度 basic block 更利于解释“哪个模块补哪个残差维度”。

3. 目标拟合不是只求连续解，而是生成可执行的整数 repeat plan

文献通过执行次数变量求解 proxy benchmark，并进行迭代调整。BenchComposer 可以强调连续解到可运行程序之间的落地问题：先稀疏选择，再求连续系数，再做整数化、本地搜索和压缩，输出 repeat plan，并对最优 plan 重新生成 benchmark 回放验证。这个闭环更贴近实际生成工具。

4. 候选库不是越大越好，而是有清洗、聚类和覆盖分析

Linear Combination 文献提到 basic block 冗余会增强相互影响，因此需要选择 basic block。BenchComposer 已经有候选合法性过滤、保守 dominated pruning、shape clustering、模块维度覆盖分析和残差分析。论文中可以把它写成“candidate library management”：在保证表达能力的同时，降低重复候选、相似形状和强交互候选对拟合的干扰。

5. 显式处理非线性失败案例

文献承认 basic blocks 会相互影响、测量有误差、系统环境不稳定，但主要通过迭代补偿。BenchComposer 项目里已经有更具体的失败诊断，例如 `predictable_miss` 单模块很接近 target，但与 `fetch_pressure` 组合时 L2D/LLC 误差显著放大，因此不直接入库。这个可以成为论文亮点：不只报告成功拟合，还建立了判定和隔离非线性交互的机制。

6. 面向 raw event counts，而不是只面向派生 rate

文献用 CPI、miss rate、instruction mix 等指标构造方程。BenchComposer 更适合强调 raw-count fitting：先把 MPKI/rate 转成目标 raw counts，再按事件计数直接构造向量。这样可以避免比率指标在分母变化时引入额外耦合，也更符合硬件 counter 的可加性质。

## 文献不足或未充分考虑的点

1. 线性可加验证不足

文献给出了理想条件下的连接和缩放公式，但没有系统区分哪些 basic block 在单独运行时线性、哪些在组合运行时仍线性。对于 cache/TLB/LLC 这类共享状态敏感指标，单模块可缩放不代表组合可加。

2. 对模块间干扰的处理偏粗

文献承认 mutual influences，但主要通过 10 轮迭代增加执行次数来修正误差。对于强交互指标，这种后验修正可能掩盖问题来源，也不一定能泛化到新 target 或新硬件配置。

3. 缺少候选库质量管理细节

文献说要选择合适 basic block set，但没有充分展开候选冗余、相似 shape、dominated candidate、目标残差覆盖等问题。候选库过大时，NNLS 可能给出数学上可行但工程上不稳定的组合。

4. 多线程特征保持不足

文献在 HT case study 中指出 proxy benchmark 对多线程真实 benchmark 的保持能力较弱，因为 proxy benchmarks 是单线程程序。BenchComposer 如果后续扩展到多线程/并发模块，可以直接针对这个短板提出改进方向。

5. L2/L3 cache 指标误差相对更大

文献实验中 cache behavior 平均准确率低于 processor/branch/TLB/instruction mix，prefetch 和 HT 场景下 L2/L3 误差也更明显。这说明深层 cache/LLC 受交互、预取、共享资源和运行环境影响更强，正好对应 BenchComposer 里 safe-linearity 和异常组合诊断的必要性。

6. 缺少失败样本和不可拟合条件的讨论

文献主要展示 15 个成功 proxy benchmark 和两个 case study。BenchComposer 可以补上“什么时候不能拟合、为什么不能拟合、还缺什么模块维度”的分析，这会让论文更像一个可靠生成系统，而不是单纯的成功案例展示。

## 推荐主线表述

本文不是简单重复“线性组合生成 proxy benchmark”，而是研究如何让线性组合在真实硬件计数器上可用、可诊断、可回放。核心主张可以写成：

BenchComposer treats linear combination as a hypothesis to be tested and managed, not merely as a solver assumption. It builds a module library whose members are admitted through scaling and composition checks, fits raw hardware-event targets using sparse non-negative and integer optimization, and validates the generated benchmark by replaying the composed program.

对应中文表述：

BenchComposer 将线性组合作为需要验证和管理的工程假设，而不是直接采信的数学前提。系统通过单模块缩放、组合可加性验证和异常组合诊断筛选候选模块，再基于 raw hardware event counts 做稀疏非负拟合与整数 repeat 规划，最终重新生成并运行组合 benchmark 进行回放验证。
