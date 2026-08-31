# BenchComposer 重构概览

> 历史概览：本文保留第一轮重构的背景。Data、fusion 和构建入口的现行设计见 `DATA_ARCHITECTURE.md` 与 `BENCHMARK_CONFIG.md`；拟合现行设计见 `FITTING_ALGORITHM.md`。本文后文出现的旧类型和 OMP/NNLS 主流程不再可用。

> 本文用于快速说明项目原来的代码架构、主要问题和重构后的整体设计。它是面向开发者的架构概览，不是接口规范；具体类型、函数参数、JSON 格式和算法约束，以文末两份详细文档为准。

## 1. 当前代码架构

当前代码按历史功能分散在 `Generator`、`module_runs`、`Compose`、`analysis` 和 `tools` 中，没有形成统一的领域模型和主流程。

### 1.1 核心代码生成

`Generator` 负责模块参数、指令片段、内存初始化和 C 源码生成。配置通常先以嵌套字典、扁平字典或 `argparse.Namespace` 存在，再由 `pipeline.py`、modules manager 和各模块实现逐层解释。模块生成函数大多直接返回字符串，公共头文件、日志代码、内存代码和执行循环在流程中拼接。

`Generator/benchmark.py` 不只负责 benchmark，还同时处理编译命令、Local/HDC 运行、日志解析、指标计算和结果写入，已经跨越代码生成、基础设施和业务流程多个层次。

### 1.2 模块库与批量运行

`module_runs` 维护 case 参数集合、label 规则、case 查找、批量生成、离线运行和结果分析。case 定义、运行配置和文件组织耦合在一起，其他流程需要通过 label、case index 或结果文件再次寻找参数。

### 1.3 拟合、验证与分析

`Compose` 从候选 CSV 读取真机指标，执行候选清洗、OMP、NNLS、整数 repeat 求解和结果排序。拟合验证通过 `combo_codegen.py` 生成组合 benchmark，形成了独立于普通生成流程的第二套 C 生成器。

`analysis` 负责候选空间、相似度和降维分析；`tools` 则承载按 label 生成、组合可加性实验、随机拟合和诊断等入口。工具脚本往往需要自行创建配置、生成器、编译器和 runner，主流程不统一。

## 2. 当前架构的主要问题

- 配置在字典、Namespace 和临时对象之间反复转换，字段来源和默认值不清晰。
- 对象没有唯一构建入口，多个工具重复创建 manager、compiler、runner 和 parser。
- 存在大量只转发参数的薄入口，但真正的业务调用链仍然分散。
- 普通 benchmark 与拟合组合分别维护 C 生成逻辑，公共代码和执行语义容易漂移。
- 生成、编译、上传、运行、解析、计算和报告混在同一个文件或函数中，难以单独测试。
- 旧字段、新实现和中间兼容接口同时存在，继续局部修改会进一步固化混乱。
- 固定 case 集合、label 解析、CSV 行号回查相互依赖，拟合结果不能独立表达当前模块配置。
- 原有按模块名存储的方式难以表达多个同类模块实例，组合生成时存在覆盖风险。

## 3. 重构后的代码结构与模块生成

重构后使用 Python 3.11，并将正式代码统一放入新的 `benchcomposer` Python package，一次性替换旧主链路。顶层目录表示架构分层，而 Instructions、Data、Fusion 等是 `codegen` 层内部组件，二者不能混为同一级模块。

### 3.1 顶层代码分层

```text
benchcomposer/
├── domain/          # 描述要生成什么：Benchmark、Module、Instructions、Data
├── codegen/         # 根据领域对象生成 GNU C11/AArch64 程序
├── application/     # Build、Run、Library、Fit、Validation 等流程编排
├── infrastructure/  # 编译、Local/HDC、日志解析、文件系统
├── fitting/         # 候选清洗和拟合数学算法
├── suites/          # 本次模块参数集合与动态展开
└── reporting/       # JSON、CSV、Markdown、PNG
```

各层之间的关系为：

```text
Caller -> Application Facade -> Workflow
                              ├── Domain request/spec
                              ├── Build/Execution Service
                              │   ├── Codegen
                              │   └── Infrastructure
                              └── Reporting
```

`domain` 只定义程序行为，不生成 C 代码。`codegen` 只负责生成程序。`application` 调度完整业务流程。`infrastructure` 才接触 clang、subprocess、perf、HDC 和文件系统。

### 3.2 领域对象：BenchmarkSpec

旧代码用含义不明确的扁平字典传递参数：

```python
params = {"size": 4096, "bp": 2, "pages": 32, "ldr": 1}
```

重构后使用不可变类型明确字段归属。`BenchmarkSpec` 描述一个完整 benchmark，`ModuleInstance` 描述其中一个有序模块：

```python
@dataclass(frozen=True, slots=True)
class ModuleInstance:
    instance_id: str
    template_id: str
    instruction: InstructionSpec
    repeat_count: int = 1
    data: PointerChainSpec | None = None
    fusion: InlineFusionSpec | None = None


@dataclass(frozen=True, slots=True)
class BenchmarkSpec:
    benchmark_id: str
    modules: tuple[ModuleInstance, ...]
    memory: MemorySpec = MemorySpec()
    execution: ExecutionSpec = ExecutionSpec()
    seed: int = 1337
```

例如，一个带 PointerChain load 的 HotLoop 表达为：

```python
benchmark = BenchmarkSpec(
    benchmark_id="hot_pointer_test",
    modules=(
        ModuleInstance(
            instance_id="m0",
            template_id="hot",
            instruction=HotLoopSpec(size_bytes=4096, branch_pairs_per_unit=2),
            data=PointerChainSpec(
                page_count=32,
                nodes_per_page=512,
                order=PointerOrder.NODE_STRIDE,
                node_stride=4,
            ),
            fusion=InlineFusionSpec(loads_per_unit=1),
            repeat_count=100,
        ),
    ),
    execution=ExecutionSpec(default_iterations=10_000, warmup_iterations=100),
    seed=1337,
)
```

每个 Module 必须有 Instructions。`data` 和 `fusion` 要么同时为空，要么同时存在；Data 只能通过 Fusion 插入 instruction kernel，不能形成纯 Data 模块。`modules` 的 tuple 顺序就是执行顺序，因此同一个 benchmark 可以包含多个同类模块，只需使用不同 `instance_id`。

编译器路径、HDC 地址、perf 事件、CPU core 和输出目录不属于 BenchmarkSpec，它们分别属于 ToolchainProfile、TargetProfile、MetricProfile 和 RunOptions。

### 3.3 `codegen` 内部组件

| `codegen` 组件 | 对应原有职责 | 主要职责 |
|---|---|---|
| `instructions` | 模块汇编字符串 | 生成 HotLoop、BlockChain、ITLB、DataAccessLoop 的 InstructionPlan |
| `data` | Data 参数和初始化片段 | 生成 PointerChain offset、存储和 DataPlan |
| `fusion` | `Module_Mix` | 将 Data load 插入 Instructions 的合法 slot |
| `memory` | `Pre` | 生成内存布局、申请、初始化、prefault 和释放片段 |
| `execution` | `Gen_Loop` | 生成模块顺序、repeat、warmup 和正式执行循环 |
| `runtime` | `public_c` | 统一头文件、信号处理、日志协议和 main |
| `program`、`writer` | `Generate_c` | 组装片段、渲染源码并写入 `program.c` |

代码生成器的核心接口保持很小：

```python
class CProgramBuilder:
    def build(self, spec: BenchmarkSpec) -> GeneratedProgram: ...


def write_source_artifact(
    program: GeneratedProgram,
    output_dir: Path,
) -> SourceArtifact: ...
```

它只接收经过验证的 BenchmarkSpec，输出内存中的 GeneratedProgram；源码落盘由 writer 完成，编译和运行不属于 codegen。固定流程为：

```text
BenchmarkSpec
  -> InstructionPlan + optional DataPlan
  -> Inline Fusion
  -> Memory / Module / Execution / Runtime fragments
  -> CProgramBuilder.build()
  -> GeneratedProgram
  -> write_source_artifact()
  -> program.c + program.metadata.json
```

## 4. 重构后的主流程

### 4.1 Application Facade

`Application` 是第一版唯一公共业务入口。它不是一个实现所有功能的巨型 MainWorkflow，而是持有已经装配好的独立 workflow，并把 request 分发给对应流程：

```python
class Application:
    def build(self, request: BuildRequest) -> BuildResult: ...
    def run(self, request: RunRequest) -> BenchmarkRunResult: ...
    def run_library(self, request: LibraryRunRequest) -> LibraryRunResult: ...
    def fit(self, request: FitRequest) -> FitResult: ...
    def validate(self, request: ValidationRequest) -> ValidationResult: ...
    def run_linearity(self, request: LinearityRequest) -> LinearityResult: ...
```

调用者只加载配置、创建 Application、构造 request：

```python
settings = load_settings(config_dir)
app = create_application(settings)

result = app.run(
    RunRequest(
        benchmark=benchmark,
        toolchain_profile_id="ohos_clang",
        target_profile_id="ohos_device",
        metric_profile_id="arm_events",
        output_dir=output_dir,
        options=RunOptions(iterations=10_000, rounds=3, cpu_core=4),
    )
)
```

第一版不提供 CLI。未来 CLI、服务或 notebook 只能构造相同 request 并调用 Application，不能复制业务逻辑。

### 4.2 Workflow 职责

- **Build/Run**：生成源码、写文件、编译，选择 Local/HDC runner，解析日志并生成运行报告。
- **Library**：按本次 SuiteDefinition 动态展开 case，批量构建、运行并形成 CandidateLibrary，不设固定 case 总数。
- **Offline**：生成自描述 bundle；目标机运行后再导入日志，并复用同一 parser 和指标计算。
- **Fitting**：只执行候选清洗、OMP、NNLS、整数 repeat 和结果排序，不隐式运行真机。
- **Validation**：从拟合结果反解模块组合，再调用统一 Build/Run 链路真机回放。
- **Linearity/Analysis**：执行组合可加性、重排、聚类、覆盖度和残差分析。

单次运行的内部调用链固定为：

```text
Application.run(request)                         # 对外统一入口：查找 profile、校验请求
  -> BenchmarkRunWorkflow.run()                  # 创建 workflow_id，管理本次运行和报告边界
     -> ExecutionService.run()                   # 编排“构建 -> 运行 -> 解析 -> 指标计算”
        -> BuildService.build()                  # 负责生成源码并编译可执行文件
           -> CProgramBuilder.build()            # BenchmarkSpec -> GeneratedProgram
           -> write_source_artifact()            # 写 program.c 和 program.metadata.json
           -> Compiler.compile()                 # 调用 clang，返回 BinaryArtifact
        -> LocalPerfRunner.run()                  # 本机 AArch64 + perf 运行
           或 HdcPerfRunner.run()                # 上传设备并通过 HDC/hiperf 运行
        -> RunLogParser.parse()                   # 解析统一日志协议和原始 counter
        -> aggregate/calculate_derived_metrics()  # 聚合 rounds，计算 MPKI、miss rate 等指标
        -> BenchmarkRunResult                     # 得到结构化运行结果，尚未生成报告
     -> ReportService.render_run()                # 输出 result.json、metrics.csv、report.md
  -> BenchmarkRunResult                          # Application 返回给调用者的最终结果
```

### 4.3 拟合结果反解与验证

拟合结果 JSON 保存每个选中候选的可逆 `case_id` 和 `integer_repeat`。Validation 不通过 CSV 行号寻找旧 case，而是直接从 JSON 恢复当前模块配置：

```python
fit_result = app.load_fit_result(fit_result_json)

validation = app.validate(
    ValidationRequest(
        fit_result=fit_result,
        solution_rank=0,
        defaults=validation_defaults,
        toolchain_profile_id="ohos_clang",
        target_profile_id="ohos_device",
        metric_profile_id="arm_events",
        output_dir=output_dir,
        options=RunOptions(rounds=3, cpu_core=4),
    )
)
```

内部流程为：

```text
CandidateLibrary
  -> cleaning / OMP / NNLS / integer repeat
  -> fit result.json(case_id + integer_repeat)
  -> decode_case_id()
  -> ModuleBlueprint
  -> ModuleInstance(repeat_count=integer_repeat)
  + Validation defaults(memory / execution / seed)
  -> BenchmarkSpec
  -> unified Build/Run Workflow
  -> predicted 与 measured 指标比较
```

`case_id` 包含 template、Instructions、可选 Data 和 Fusion 参数，因此不依赖固定 case 全集、候选 CSV 或 `source_row`。长 case_id 不直接用于目录和 C symbol；系统使用其哈希生成短 artifact key。

## 5. 拟合与公共组件

拟合层保留现有数学语义，包括候选清洗、Pareto 裁剪、相似度聚类、OMP 稀疏选择、加权 NNLS、整数 repeat 求解、局部细化和结果排序。重构只改变输入输出模型、依赖方向和调用方式，不借机修改数学公式。

原来散落在工具脚本中的能力分别进入 Library、Validation、Linearity 和 Analysis workflow。公共基础设施统一提供：

- 编译器和子进程执行；
- Local perf、HDC 直连和 Offline bundle；
- 结构化日志协议、perf/hiperf 解析和指标计算；
- TOML 配置加载，以及工具链、目标机、事件组和 HDC 地址管理；
- JSON/CSV 原子写入、Markdown 报告和 Matplotlib PNG 可视化。

Workflow 只依赖这些能力的抽象接口，具体文件系统、HDC 命令、subprocess 和绘图实现只在基础设施层出现。

## 6. 重构完成后的效果

重构完成后，项目只有一套领域模型、一套 C 生成器、一个 composition root 和一组稳定 Python API。单模块、批量模块、重复同类模块、拟合组合和线性实验共享同一条生成链路；Local、HDC 和 Offline 共享日志解析与指标计算；JSON 成为机器结果的事实来源，CSV、Markdown 和 PNG 都由结构化结果生成。

本次采用彻底替换方式，不保留旧入口转发、旧 label decoder、旧配置兼容或长期双轨代码。实现完成并通过数学回归、代码生成、runner、离线包和架构依赖测试后，再一次性删除旧主链路。

详细设计参见：

- [BenchComposer 全量重构方案](./REFACTORING_ARCHITECTURE.md)
- [BenchComposer 全量重构技术实现规范](./REFACTORING_TECHNICAL_SPEC.md)
