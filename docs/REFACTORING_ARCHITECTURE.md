# BenchComposer 全量重构方案

> 历史设计基线：本文记录最初的重构方案。2026-08-04 起，Data 已按独立 family 拆分，fusion 参数已删除，多模块构建默认读取 TOML；2026-08-31 起，拟合主算法已由 OMP/NNLS 更换为候选池 + MILP。相关旧章节不再是当前接口规范。当前用法以 `BENCHMARK_CONFIG.md`、`DATA_ARCHITECTURE.md`、`FITTING_ALGORITHM.md` 和代码为准。

> 文档性质：总体方案与架构决策  
> 配套文档：`REFACTORING_TECHNICAL_SPEC.md`  
> 实施方式：一次性整体替换，不保留旧运行时接口或兼容层  
> Python 版本：3.11 及以上

## 1. 文档边界

本文回答以下问题：

- 为什么需要彻底重构；
- 重构后的系统由哪些层组成；
- 每一层负责什么、禁止负责什么；
- 模块如何由 Instructions、Data 和内联融合构成；
- 生成、构建、运行、拟合、验证和分析如何形成清晰流程；
- 旧代码如何一次性退出；
- 什么条件代表重构完成。

本文不定义函数的完整参数、返回值和调用位置。所有实现级细节统一写在 `REFACTORING_TECHNICAL_SPEC.md`，实现者不得绕过技术文档自行发明接口。

## 2. 已锁定决策

以下决策为最终决策，不再留给实现者选择：

1. 使用全新的小写 Python package：`benchcomposer`。
2. 最低运行版本为 Python 3.11。
3. 本次重构覆盖代码生成、编译、Local perf、HDC、离线包、模块库、拟合、真机验证、线性实验、模块空间分析、报告和可视化。
4. 最终代码中删除旧 `Generator`、`module_runs`、`Compose`、`analysis` 和 `tools` 主链路，不设置 `legacy` 或 `compat` 包。
5. 旧 CLI、配置、label、日志、CSV 和 JSON 都不是新系统公共契约；新代码不读取旧格式，也不提供运行时兼容。
6. 现有实验数据和论文材料可以作为历史文件保留，但新系统必须重新生成自己的模块库和结果。
7. 第一版不提供 Python CLI；只提供稳定 Python Facade。未来 CLI 只能调用该 Facade，不得复制业务逻辑。
8. 拟合算法保持现有数学语义：候选清洗、OMP 稀疏选择、加权 NNLS、整数 repeat 求解、局部细化、结果排序和误差定义不得在架构重构中改变。
9. 代码生成不要求与旧源码字节级一致，但必须保留当前七类能力的实验意图，并允许修复明显语法、导入、日志和重复实例问题。
10. 模块必须包含 Instructions；Data 是可选的，但只要存在就必须内联插入 Instructions。
11. 不存在纯 Data 模块，不支持 `before`、`after` 或独立 data burst 融合模式。
12. 第一版实现 Local perf、HDC 直连和离线包三种运行方式。
13. 第一版输出 JSON、CSV、Markdown 和静态 PNG；PNG 使用 Matplotlib 生成。
14. 新系统的 case 描述符必须可逆。拟合结果 JSON 必须仅凭自身保存的 case 描述符和 repeat 数重建当前模块配置，不得要求内存中预先存在固定数量的 case，也不得依赖 CSV 行号回查参数。

## 3. 当前系统的根本问题

### 3.1 没有统一领域模型

当前配置在嵌套字典、扁平字典、`argparse.Namespace` 和临时字典之间反复转换。字段名称同时包含当前命名、历史缩写和未接入主流程的预留字段，核心生成器无法区分正式能力与残留代码。

### 3.2 存在两套 C 生成器

普通 benchmark 使用 `Generator/pipeline.py`，拟合组合回放使用 `Compose/validation/combo_codegen.py`。两套实现分别维护公共头文件、函数生成、内存初始化、执行循环和日志，已经产生行为漂移。

### 3.3 一个文件跨越多个架构层

`Generator/benchmark.py` 同时包含源码生成、编译命令、HDC 上传、远程运行、perf 解析、符号补全、指标计算和 CSV 写入。任何一处变化都会影响其他流程。

### 3.4 对象构建没有唯一入口

模块 manager、配置、compiler 和 runner 在不同工具中重复创建。调用方必须了解内部对象图，导致薄入口不断增加，却没有真正形成稳定抽象。

### 3.5 当前模型不能表达重复同类实例

模块以 `modules[module_name]` 存储，同类模块最多一个。拟合计划需要多个同类候选时会覆盖，因此被迫绕过普通生成器。

### 3.6 旧新实现混杂

历史字段 fallback、旧 CLI no-op 参数、包名 fallback、`sys.path` 修改和未接入的生成字段位于核心路径。继续渐进适配只会把混乱固化为永久兼容层。

## 4. 重构目标

重构后的系统必须达到：

- 一种配置模型；
- 一种模块组合模型；
- 一套 C 代码生成器；
- 一个对象构建入口；
- 一组稳定 Python API；
- 一条显式 artifact 数据流；
- 一套版本化日志协议；
- 三种运行方式共享相同构建、解析和指标逻辑；
- 拟合、验证和线性实验共享相同模块库与 benchmark builder；
- 纯计算逻辑与文件、子进程、设备和图表完全分离；
- 所有关键流程可以在没有真机时通过 fake adapter 测试。

## 5. 总体架构

```text
调用者
  |
  v
Application Facade
  |
  +--------------------+--------------------+--------------------+
  |                    |                    |                    |
  v                    v                    v                    v
Build/Run         Module Library       Fitting/Validation   Linearity/Analysis
Workflows          Workflow              Workflows             Workflows
  |                    |                    |                    |
  +--------------------+--------------------+--------------------+
                               |
                               v
                         Domain Models
                               |
                +--------------+--------------+
                |                             |
                v                             v
          Unified Codegen               Mathematical Core
                |                             |
                +--------------+--------------+
                               |
                               v
                    Infrastructure Adapters
          Compiler / Local / HDC / Offline / Storage / Plotting
```

依赖方向只能由外向内：

```text
api -> workflows -> config + domain
api -> infrastructure factories
workflows -> ports + config + domain + fitting + suites
codegen -> domain
fitting -> domain
infrastructure -> ports + config + domain
reporting -> config + domain + fitting + application ports
```

禁止反向依赖：

- `domain` 不导入项目其他层；
- `codegen` 不导入 workflow、runner、storage、fitting 或 reporting；
- `fitting` 不导入 codegen、runner 或具体文件实现；
- workflow 不导入具体 HDC、subprocess、CSV 或 Matplotlib 实现；
- reporting 不参与指标计算和拟合决策。

## 6. 目标目录

```text
benchcomposer/
├── __init__.py
├── api.py
├── bootstrap.py
├── domain/
│   ├── enums.py
│   ├── module.py
│   ├── case.py
│   ├── benchmark.py
│   ├── artifacts.py
│   ├── metrics.py
│   ├── requests.py
│   ├── results.py
│   ├── serialization.py
│   └── errors.py
├── config/
│   ├── models.py
│   └── loader.py
├── codegen/
│   ├── fragments.py
│   ├── symbols.py
│   ├── registry.py
│   ├── instructions/
│   │   ├── hot_loop.py
│   │   ├── block_chain.py
│   │   ├── itlb_walk.py
│   │   └── data_access_loop.py
│   ├── data/
│   │   └── pointer_chain.py
│   ├── fusion.py
│   ├── memory.py
│   ├── execution.py
│   ├── runtime.py
│   ├── program.py
│   └── writer.py
├── application/
│   ├── ports.py
│   ├── build.py
│   ├── execution.py
│   └── workflows/
│       ├── run.py
│       ├── library.py
│       ├── offline.py
│       ├── fitting.py
│       ├── validation.py
│       ├── linearity.py
│       └── analysis.py
├── infrastructure/
│   ├── compiler.py
│   ├── process.py
│   ├── hdc.py
│   ├── runners/
│   │   ├── local_perf.py
│   │   └── hdc_perf.py
│   ├── offline/
│   │   ├── bundle.py
│   │   └── importer.py
│   ├── parsing/
│   │   ├── protocol.py
│   │   └── perf_stat.py
│   └── storage/
│       ├── json_store.py
│       └── csv_store.py
├── fitting/
│   ├── config.py
│   ├── models.py
│   ├── serialization.py
│   ├── candidate.py
│   ├── target.py
│   ├── matrix.py
│   ├── cleaning.py
│   ├── nnls.py
│   ├── sparse.py
│   ├── integer.py
│   ├── evaluation.py
│   └── solver.py
├── suites/
│   ├── definitions.py
│   └── expansion.py
└── reporting/
    ├── tables.py
    ├── markdown.py
    ├── plots.py
    └── reports.py

config/
├── project.toml
├── toolchains.toml
├── targets.toml
├── metrics.toml
└── fitting.toml

tests/
├── unit/
├── golden/
├── integration/
├── fixtures/
└── architecture/
```

根目录同时增加 `pyproject.toml`，统一声明 Python 版本、运行依赖、开发依赖和 pytest 配置。

## 7. 核心模块模型

### 7.1 ModuleInstance

系统的最小可执行单元是 `ModuleInstance`：

```text
ModuleInstance
  ├── 唯一 instance_id
  ├── 稳定 template_id（拟合分组与报告）
  ├── 必需 InstructionSpec
  ├── 可选 DataSpec
  ├── Data 存在时必需 InlineFusionSpec
  └── 每次 benchmark outer iteration 的 repeat_count
```

执行顺序由 `BenchmarkSpec.modules` 的列表顺序决定，不再保留 `pos` 字段。

`template_id` 不参与 C 行为，只用于 suite case、候选清洗分组和报告。这样可以在 codegen 层复用同一个 `BlockChainSpec`，同时保持 cold/fetch 等实验模板在拟合数学上的分组边界。

### 7.2 Instructions

第一版只实现四种 instruction family：

1. `HotLoopSpec`：固定大小热代码区、可控条件分支对；
2. `BlockChainSpec`：线性、页内打散、页打散或全打散的代码块链；
3. `ItlbWalkSpec`：跨 4KB 页函数链或 for-call；
4. `DataAccessLoopSpec`：为高密度 data access 提供纯指令承载结构。

旧能力映射：

| 旧能力名称 | 新组合 |
|---|---|
| `hot_region_loop` | `HotLoopSpec` |
| `cold_block_sequence` | `BlockChainSpec` |
| `fetch_amplifier` | `BlockChainSpec` 的 fetch 参数配置 |
| `itlb` | `ItlbWalkSpec` |
| `data_pressure` | `DataAccessLoopSpec + PointerChainSpec + InlineFusionSpec` |
| `branch_pressure` | `HotLoopSpec + PointerChainSpec + InlineFusionSpec` |
| `fetch_pressure` | `BlockChainSpec + PointerChainSpec + InlineFusionSpec` |

旧名称不进入新领域模型，只允许出现在重构对照文档和测试说明中。

### 7.3 Data

第一版只实现当前真正生效的 `PointerChainSpec`。它描述：

- page count；
- nodes per page；
- pointer 遍历次序；
- node stride 或 page stride；
- 确定性布局规则；实际 seed 由 BenchmarkSpec.seed、instance_id 和 namespace 派生。

pool bytes、node count 和 offsets 全部由生成器推导，不允许调用者同时提供两个可能冲突的容量字段。

未接入旧主流程的 stream、indirect gather、call-ret 等字段不迁移，也不在第一版伪造空实现。未来新增 family 必须通过新的 spec、emitter 和测试扩展。

### 7.4 内联融合

`DataSpec` 不能独立存在。Data emitter 生成数据状态、初始化和单次访问指令；Instruction emitter 生成带有明确可替换 slot 的 instruction plan；Fusion engine 将 data access 均匀、确定性地填入有效 slot。

第一版只有一种融合策略：

```text
InlineFusionSpec.loads_per_unit
```

规则：

- `loads_per_unit > 0`；
- 每个 instruction unit 的有效 slot 数由 instruction family 定义；
- load 在有效 slot 中按确定性等间距分布；
- 控制流尾指令、return、dispatch 和必须保留的 payload 不能被覆盖；
- load 数超过有效 slot 数时在 spec validation 阶段失败；
- Data 存在但 Fusion 缺失、Fusion 存在但 Data 缺失都失败；
- 不生成独立 burst function，不允许在 instruction kernel 外执行 data access。

### 7.5 可逆 Case 描述符

模块库中的一个候选不是“某个固定数组里的第 N 项”，而是一组完整模块参数的规范化表达。新系统为此定义唯一的 `CaseCodec`：

```text
ModuleBlueprint(template_id + instruction + optional data/fusion)
  <-> versioned case_id
```

`case_id` 必须编码 template、Instruction family 及其全部行为参数、Data 参数和 Fusion 参数；解码后必须能得到与编码前完全相同的 `ModuleBlueprint`。`instance_id` 和拟合得到的运行 repeat 不属于候选形状，由使用该 case 的 workflow 在实例化时提供。

该描述符同时承担三项职责：模块库候选身份、拟合结果中的候选引用、从拟合结果 JSON 反解当前模块配置。它不是文件路径或 C symbol；需要路径时使用描述符哈希生成短 artifact key，避免长名称和路径字符问题。

## 8. 统一代码生成

统一生成器只接受 `BenchmarkSpec`，只返回结构化 `GeneratedProgram`。它不读取配置文件、不写文件、不编译、不运行。

```text
BenchmarkSpec
  -> validate
  -> build instruction plans
  -> build data plans
  -> inline fusion
  -> global memory layout
  -> module fragments
  -> execution fragment
  -> runtime fragment
  -> GeneratedProgram
  -> C source rendering
  -> SourceArtifact writing
```

生成器必须支持：

- 任意数量模块实例；
- 多个相同 instruction family；
- 多个相同完整模块组合；
- 独立唯一 C symbol；
- 确定性 seed 派生；
- 统一内存 allocator、madvise、prefault；
- 统一 warmup、ready signal、正式执行和完成日志；
- 单模块、模块库、线性组合、拟合验证完全相同的代码路径。

## 9. 构建与运行

### 9.1 Build

Build workflow 负责：

```text
BenchmarkSpec -> GeneratedProgram -> SourceArtifact -> BinaryArtifact
```

编译器命令由 `ToolchainProfile` 和 `BuildRequest` 决定。生成器不知道 gcc、clang、target 或 sysroot。

### 9.2 Local perf

Local runner 在本机启动 binary，等待结构化 ready 日志，使用 perf event groups 采集，向 benchmark 发送开始信号，收集完整 stdout/stderr，再交给统一 parser。

### 9.3 HDC

HDC runner 通过 `HdcTransport` 创建远程目录、上传 binary 和 runner script、设置权限、执行、下载日志。HDC adapter 负责设备选择与命令失败，业务 workflow 不拼接 shell 命令。

### 9.4 离线包

离线模式不是伪装成同步 runner，而是明确分成：

1. `prepare_offline`：使用明确的 HDC target profile 生成全部 source、binary、manifest、settings snapshot 和目标机 runner，但此阶段不连接设备；
2. 目标机执行：只消费 bundle，不需要 Python package；
3. `import_offline`：校验 manifest 与 log checksum，解析日志并生成结果。

## 10. Application Facade

第一版唯一稳定公共入口：

```python
create_application(settings) -> Application
```

`Application` 公开：

- `build`；
- `run`；
- `run_library`；
- `prepare_offline_library`；
- `import_offline_library`；
- `fit`；
- `validate`；
- `run_linearity`；
- `analyze_library`；
- `load_candidate_library`；
- `load_fit_result`。

调用者只创建 request dataclass 并调用 Facade。调用者不得自行创建 emitter、compiler、runner、parser、solver 或 reporter。

未来 CLI、服务接口或 notebook 只能是 Facade 的适配层。

## 11. 拟合与验证

拟合核心只处理结构化 `CandidateLibrary`、`FitTarget` 和 `FitConfig`。文件加载、报告写入和真机运行由 workflow 完成。

数学链路保持：

```text
candidate validation
  -> invalid removal
  -> conservative Pareto pruning
  -> cosine shape clustering
  -> raw target construction
  -> weighted system
  -> OMP candidate selection
  -> weighted NNLS
  -> integer repeat solve
  -> local refine/compress
  -> evaluation and ranking
```

拟合结果 JSON 的每个选中项保存 `case_id`、连续系数和整数 repeat。加载 JSON 时必须对 `case_id` 执行严格反解，得到当前候选的 template、Instructions、可选 Data 与 Inline Fusion 配置；再以整数 repeat 构造 `ModuleInstance`。因此回放链路固定为：

```text
fit result.json
  -> strict JSON decoder
  -> domain.case.decode_case_id(case_id)
  -> ModuleBlueprint
  -> ModuleInstance(repeat_count=integer_repeat)
  + ValidationRequest.defaults(memory/execution/seed)
  -> BenchmarkSpec
  -> unified codegen
```

Validation 通过该链路构造组合 benchmark 并进行真机回放，禁止独立 codegen。拟合结果 JSON 必须自包含：反解不得连接候选 CSV、不得使用 `source_row` 定位旧记录，也不得依赖某个进程里已构造的 suite。JSON decoder 还要重新编码并校验 `encode(decode(case_id)) == case_id`，从而拒绝含默认值歧义、未知字段或非规范顺序的描述符。

## 12. 线性实验与分析

Linearity workflow 为每组组合构造：

- 每个单模块 benchmark；
- 按指定顺序组合的 benchmark；
- 可选的重排 benchmark；
- 重复采样请求。

Expected metrics 由单模块 raw count 相加得到，derived metric 必须在相加后重新计算，不能直接相加。

Analysis workflow 只消费新的 candidate library schema，完成 cluster、coverage、residual 和 family summary，不写回或修改候选库。

## 13. 配置与结果

人类维护配置统一使用 TOML；机器产物统一使用带 `schema_version` 的 JSON；表格交换和人工检查使用 CSV；Markdown 和 PNG 仅作为报告视图。实验 suite 由 `benchcomposer.suites.definitions` 声明参数集合，由 `suites.expansion` 按声明顺序惰性展开。展开规模是本次输入参数的计算结果，不是架构常量；不得把任何一次展开数量写成领域约束。

规则：

- 项目、工具链、目标机和指标 TOML 由 `config.loader` 一次性加载为不可变 `AppSettings`；
- 拟合 TOML 由 `fitting.config` 加载为不可变 `FittingSettings`，不混入运行环境 Settings；
- workflow 不读取配置文件；
- JSON 是结果事实来源；
- CSV 必须可由 JSON 重新生成；
- Markdown/PNG 必须可由 JSON 重新生成；
- 新系统不读取旧 CSV、旧 JSON 或旧 label 格式；
- 新系统定义自己的版本化、规范化、可逆 `case_id`；
- candidate library JSON 必须保存每个被测 case 的结构化参数事实，fit result JSON 必须保存可独立反解的 `case_id`；
- `case_id` 的解码只有 `CaseCodec` 一个实现，fitting、validation、offline 和工具层不得各写一套正则。

## 14. 报告与可视化

产生测量或分析结果的 run、library/offline-import、fit、validation、linearity、analysis workflow 先返回结构化 result，再由 reporting 层生成：

- JSON 完整结果；
- CSV 指标表；
- Markdown 摘要和表格；
- PNG 静态图。

Build 只生成 source/binary/build metadata；offline-prepare 只生成自描述 bundle/manifest，它们不伪造指标 CSV、Markdown 或 PNG。offline-import 按 library 报告格式输出。

第一版图表：

- fitting：target、continuous prediction、integer prediction、measured validation 的分组柱状图与相对误差图；
- linearity：expected、observed、relative error 的分组图；
- analysis：family coverage heatmap、cluster size、target residual 图。

图表生成失败不得改变数学或运行结果；report workflow 应记录 report failure 并保留 JSON/CSV。

## 15. 错误与可观测性

错误按阶段分类：配置、spec validation、codegen、source write、compile、transport、run、protocol、metric、fit、report。异常必须包含 workflow id、benchmark id、stage、相关 artifact 和原始 cause。

不允许捕获异常后写空 row 冒充成功。批量 workflow 使用逐项状态，允许部分失败，但最终 summary 必须明确成功和失败数量。

## 16. 一次性整体替换策略

本次实现允许在开发分支中临时参考旧代码，但最终合入状态必须完成原子切换：

1. 先在新 `benchcomposer` package 中完成全部目标能力；
2. 使用固定数学 fixture、生成 fixture、日志 fixture 和 fake adapter 验证；
3. 使用 Local/HDC/离线集成测试验证三种运行方式；
4. 将所有正式调用改为 `Application` Facade；
5. 删除旧源代码目录和旧入口；
6. 删除旧配置和旧运行脚本；
7. 更新根 README，只描述新架构和 Python API；
8. 最终执行 import、测试、架构依赖和无旧引用检查。

不存在“旧入口先转发新入口”的过渡实现，也不存在长期双轨期。

## 17. 测试策略

必须包含：

- domain validation 单元测试；
- instruction/data/fusion 纯函数测试；
- 每个能力组合的 golden C 测试；
- AArch64 编译 smoke test；
- 日志协议和 perf parser fixture；
- Local/HDC adapter 命令测试；
- offline bundle 完整性和导入测试；
- workflow fake 集成测试；
- fitting 数学回归测试；
- validation 与统一 codegen 集成测试；
- reporting JSON/CSV/Markdown/PNG 测试；
- 包依赖方向测试；
- 旧目录、旧 import、旧入口和 `sys.path` 修改的禁止性测试。

## 18. 完成标准

- [ ] 只有 `benchcomposer` 一个正式 Python package；
- [ ] 当前七类能力全部由四种 Instructions、PointerChain Data 和内联融合表达；
- [ ] Data 不可独立执行，所有 data access 都位于 instruction kernel 内；
- [ ] 单模块、重复同类模块、拟合组合使用同一生成器；
- [ ] 只有 `create_application` 一个 composition root；
- [ ] Local、HDC、offline 三种方式共享 parser 和 metric calculator；
- [ ] 拟合数学 fixture 与重构前结果在规定容差内一致；
- [ ] validation 不包含独立 codegen；
- [ ] JSON 是所有结果的事实来源，CSV/Markdown/PNG 可重建；
- [ ] 拟合结果 JSON 可仅凭 case_id 与 repeat 反解当前模块组合，并与显式 Validation defaults 重建 BenchmarkSpec；
- [ ] suite 数量由本次参数集合计算，不存在固定 case 总数契约；
- [ ] 无旧配置、旧 CLI、旧 label decoder 或运行时兼容代码；新 `CaseCodec` 是唯一反解入口；
- [ ] 无 `sys.path` 修改、包名 fallback 和无意义薄转发；
- [ ] 所有函数级接口、调用位置、失败语义与文件格式符合技术文档；
- [ ] 全量自动化测试通过后一次性删除旧主链路。
