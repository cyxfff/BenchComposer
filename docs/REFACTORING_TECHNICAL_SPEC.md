# BenchComposer 全量重构技术实现规范

> 历史设计基线：本文记录第一轮重构的强制规范。2026-08-04 的 Data/fusion/配置入口重构已经覆盖本文中的 `PointerChainSpec`、`PointerOrder`、`InlineFusionSpec`、`loads_per_unit` 和 `bc1` 约定；2026-08-31 的 MILP 迁移又覆盖了 OMP、NNLS 和局部整数化章节。当前契约以 `BENCHMARK_CONFIG.md`、`DATA_ARCHITECTURE.md`、`FITTING_ALGORITHM.md`、测试和代码为准。

> 文档性质：可直接交付实现 AI 的强制技术规范  
> 上位方案：`REFACTORING_ARCHITECTURE.md`  
> 规范关键词：`必须`、`禁止`、`只能` 表示不可自行改变；`建议` 才表示允许实现者选择  
> 目标状态：一次性替换全部旧主链路，最终仓库不存在兼容层

## 1. 实施总则

实现者必须遵守：

1. 最低 Python 版本为 3.11，代码不得兼容 Python 3.9/3.10。
2. 所有新 Python 代码位于 `benchcomposer/`，测试位于 `tests/`。
3. 不得修改拟合数学定义；数学回归要求见第 19.5 节。
4. 不得创建 `legacy`、`compat`、旧字段 alias 或旧入口转发器。
5. 不得在任何模块中修改 `sys.path`。
6. 不得通过 `if __package__` 切换 import；一律使用正式 package import。
7. 不得添加第一版 CLI；公开调用只通过 `benchcomposer.api`。
8. 不得保留第二套 combo codegen。
9. 不得存在纯 Data 可执行模块；Data 只能内联进 Instructions。
10. 所有公共 request、result、spec 和 artifact 使用 `@dataclass(frozen=True, slots=True)`。
11. 所有 host 路径在进入 workflow 时转换为绝对 `Path`；artifact/result 内禁止保存相对 cwd 语义，唯一例外是自包含 offline bundle manifest 中受校验的 bundle-relative path。
12. 所有机器 JSON 必须带整数 `schema_version`，第一版固定为 `1`。
13. JSON 是结果事实来源，CSV、Markdown、PNG 都从 result object/JSON 渲染。
14. 文件写入必须先写同目录临时文件，再使用 `Path.replace()` 原子替换。
15. 实现过程中可以读取旧代码以搬运算法和模块意图，但最终提交必须删除第 20 节列出的旧源代码。
16. 禁止增加只转发相同参数/返回值的一行薄入口；允许的转发边界仅有 public Facade 到 workflow、Protocol adapter 到外部进程/文件系统，以及 `create_application -> bootstrap.build_application`。
17. registry、service、runner、store、reporter 和 workflow 对象只能在 bootstrap 构造；domain dataclass 由拥有该语义的 builder/parser/decoder/workflow 直接构造，禁止再增加通用 manager、context、namespace 或 service-locator 对象袋。
18. 所有 dataclass 的 Mapping 字段在构造边界都必须复制为 `MappingProxyType(dict(value))`，所有序列转 tuple；`frozen=True` 不能作为嵌套对象已不可变的假设。

## 2. 运行环境与依赖

根目录新增 `pyproject.toml`，必须包含：

```toml
[build-system]
requires = ["setuptools>=70", "wheel"]
build-backend = "setuptools.build_meta"

[project]
name = "benchcomposer"
version = "0.1.0"
requires-python = ">=3.11"
dependencies = [
  "numpy>=1.26",
  "scipy>=1.11",
  "matplotlib>=3.8",
]

[project.optional-dependencies]
dev = [
  "pytest>=8.0",
  "pytest-cov>=5.0",
  "ruff>=0.5",
  "mypy>=1.10",
]

[tool.pytest.ini_options]
testpaths = ["tests"]
addopts = "-ra"
```

约束：

- NumPy、SciPy、Matplotlib 是正式依赖，不做可选 import。
- TOML 只用标准库 `tomllib` 读取。
- 子进程只用标准库 `subprocess`。
- 不引入 Pydantic；配置解析为 dataclass 后调用显式 validator。
- 生成的 benchmark 是 GNU C11、AArch64 专用源码；Local runner 指本地 AArch64 Linux，不承诺 x86 执行。
- host 单元测试不执行 AArch64 asm；编译测试使用配置的交叉工具链。

## 3. Package 和依赖规则

最终 package 结构以方案文档第 6 节为准。每个目录必须有 `__init__.py`。

架构测试必须扫描 AST import，并执行以下断言：

| 包 | 允许依赖 |
|---|---|
| `domain` | Python 标准库 |
| `config` | `domain`、标准库 |
| `codegen` | `domain`、标准库 |
| `fitting` | `domain`、NumPy、SciPy、标准库 |
| `application` | `domain`、`config`、`codegen`、`fitting`、`suites`、抽象 ports、标准库 |
| `infrastructure` | `domain`、`config`、`application.ports`、标准库 |
| `reporting` | `domain`、`config`、`fitting`、`application.ports`、Matplotlib、标准库 |
| `suites` | `domain`、标准库 |
| `api/bootstrap` | 所有装配所需包 |

`application.workflows` 不得 import `infrastructure` 的具体类；具体实现只能在 `bootstrap.py` 构建并注入。

## 4. 公共枚举

文件：`benchcomposer/domain/enums.py`

必须定义以下 `str, Enum`：

```python
class InstructionFamily(str, Enum):
    HOT_LOOP = "hot_loop"
    BLOCK_CHAIN = "block_chain"
    ITLB_WALK = "itlb_walk"
    DATA_ACCESS_LOOP = "data_access_loop"


class BlockLayout(str, Enum):
    LINEAR = "linear"
    IN_PAGE_SHUFFLE = "in_page_shuffle"
    PAGE_SHUFFLE = "page_shuffle"
    FULL_SHUFFLE = "full_shuffle"


class ItlbMode(str, Enum):
    CHAIN = "chain"
    FOR_CALL = "for_call"


class PointerOrder(str, Enum):
    LINEAR = "linear"
    NODE_STRIDE = "node_stride"
    PAGE_STRIDE = "page_stride"
    LINE_SHUFFLE = "line_shuffle"
    RANDOM = "random"


class MemoryAllocator(str, Enum):
    POSIX = "posix"
    ARENA = "arena"


class MemoryAdvice(str, Enum):
    DEFAULT = "default"
    RANDOM = "random"
    SEQUENTIAL = "sequential"
    HUGEPAGE = "hugepage"
    NO_HUGEPAGE = "nohugepage"


class TargetKind(str, Enum):
    LOCAL = "local"
    HDC = "hdc"


class CollectorKind(str, Enum):
    PERF = "perf"
    HIPERF = "hiperf"


class IntegerSolverKind(str, Enum):
    AUTO = "auto"
    MILP = "milp"
    LOCAL = "local"


class ItemStatus(str, Enum):
    SUCCESS = "success"
    FAILED = "failed"
```

禁止为 fusion 定义 `before/after/none` mode。无 Data 时 `fusion=None`；有 Data 时 fusion 的含义固定为 inline。

## 5. Module 与 Benchmark 领域模型

文件：`benchcomposer/domain/module.py`

除 `case_id` 外，所有用户提供的稳定 ID（benchmark、instance、template、suite、combination、target、profile）统一匹配 `^[a-z][a-z0-9_]{0,63}$`。内部 `workflow_id/build_id/run_id/bundle_id` 不使用该规则，分别按第 12/18 节生成。普通 ID 进入路径或 C symbol 前不再做第二次“清洗”；validation 失败即拒绝，避免不同原值碰撞到同一名称。`case_id` 是第 5.5 节定义的长可逆描述符，绝对禁止直接用于路径或 C symbol。

### 5.1 Instruction specs

```python
@dataclass(frozen=True, slots=True)
class HotLoopSpec:
    size_bytes: int
    branch_pairs_per_unit: int = 3


@dataclass(frozen=True, slots=True)
class BlockChainSpec:
    block_count: int
    block_align_bytes: int = 64
    direct_run_length: int = 1
    branch_pairs_per_block: int = 0
    layout: BlockLayout = BlockLayout.LINEAR


@dataclass(frozen=True, slots=True)
class ItlbWalkSpec:
    function_count: int
    cache_lines_per_page: int = 1
    mode: ItlbMode = ItlbMode.CHAIN
    direct_run_length: int = 0


@dataclass(frozen=True, slots=True)
class DataAccessLoopSpec:
    iteration_count: int
```

类型别名：

```python
InstructionSpec = HotLoopSpec | BlockChainSpec | ItlbWalkSpec | DataAccessLoopSpec
```

固定规则：

- 一个 instruction unit 固定为 64 字节、16 个 AArch64 4-byte instruction slot。
- `HotLoopSpec.size_bytes` 必须 `>=64` 且是 64 的倍数。
- `branch_pairs_per_unit` 必须在 `[0, 7]`；instruction-only 允许没有 injectable slot，有 Data 时由 fusion validation 进一步要求足够 slot。
- `BlockChainSpec.block_count >= 1`。
- `block_align_bytes >= 64`，是 64 的倍数；page layout 时还必须整除 4096。
- block 固定 16 slots，不再公开旧 `block_slots`。
- `direct_run_length` 必须在 `[1, block_count]`。
- `branch_pairs_per_block >= 0`，且不得占用 control tail；有 Data 时由 fusion validation 要求剩余 slot 足够。
- `ItlbWalkSpec.function_count >= 1`。
- `cache_lines_per_page` 在 `[1, 64]`。
- `CHAIN` 模式下 `direct_run_length` 在 `[0, function_count]`；`FOR_CALL` 模式必须为 `0`。
- `DataAccessLoopSpec.iteration_count >= 1`；它是单个 64B load-loop body 的运行次数，不是静态复制出的代码 unit 数。

### 5.2 Data spec

```python
@dataclass(frozen=True, slots=True)
class PointerChainSpec:
    page_count: int
    nodes_per_page: int
    order: PointerOrder = PointerOrder.LINEAR
    node_stride: int = 1
    page_stride: int = 1
```

规则：

- `page_count >= 1`；
- `nodes_per_page` 在 `[1, 512]`；
- 每个 node 固定 8 bytes；page 固定 4096 bytes；
- `node_stride >= 1`、`page_stride >= 1`；
- `NODE_STRIDE` 只使用 `node_stride`；
- `PAGE_STRIDE` 只使用 `page_stride`；
- 其他 order 要求两个 stride 都等于 1，避免无效配置；
- pool bytes 固定推导为 `page_count * 4096`；
- node count 固定推导为 `page_count * nodes_per_page`；
- 不提供 `pool_nodes`、`lines_per_page` 或旧 mode alias。

第一版 `DataSpec` 直接定义为 `PointerChainSpec`，未来新增 data family 时再扩充 union。

### 5.3 Inline fusion

```python
@dataclass(frozen=True, slots=True)
class InlineFusionSpec:
    loads_per_unit: int
```

规则：

- `loads_per_unit >= 1`；
- 每个 instruction unit 都插入恰好 `loads_per_unit` 条 pointer-chain load；
- 任一 unit 的 injectable slot 少于该数时，整个 spec validation 失败；
- 不支持不同 unit 使用不同 load 数；
- `DataAccessLoopSpec` 也使用相同 fusion；每次 loop iteration 执行 `loads_per_unit` 个内联 load，因此一次 module invocation 的总 load 数精确为 `iteration_count * loads_per_unit`。旧 `access_count` 映射为 `iteration_count=access_count, loads_per_unit=1`，不再存在独立 data burst。

### 5.4 Module instance

```python
@dataclass(frozen=True, slots=True)
class ModuleInstance:
    instance_id: str
    template_id: str
    instruction: InstructionSpec
    repeat_count: int = 1
    data: PointerChainSpec | None = None
    fusion: InlineFusionSpec | None = None
```

规则：

- `instance_id` 匹配公共 ID 正则；
- `template_id` 使用同一正则；它不参与 symbol 生成和执行，只作为 suite、拟合 cleaning family 和报告分组键；
- `repeat_count >= 1`；
- `data is None` 时 `fusion` 必须为 `None`；
- `data is not None` 时 `fusion` 必须存在；
- Data 的随机种子不在 module 中单独提供，由 benchmark seed 和 instance id 派生；
- 同一 benchmark 可出现任意多个相同 family，依靠唯一 `instance_id` 区分。

当前七类标准实验意图使用以下 template_id：`hot`、`cold_chain`、`fetch_chain`、`itlb`、`data_pressure`、`branch_pressure`、`fetch_pressure`；调用者可在某次 SuiteDefinition 中选择任意非空子集并提供自己的参数集合。Fitting 的 Pareto 和 cosine cleaning 必须按 template_id 分组，禁止仅按 InstructionFamily 分组。

### 5.5 ModuleBlueprint 与可逆 CaseCodec

文件：`benchcomposer/domain/case.py`

`case_id` 描述一个可复用候选的行为形状，不包含某次组合中的实例名和运行次数。必须先定义：

```python
@dataclass(frozen=True, slots=True)
class ModuleBlueprint:
    template_id: str
    instruction: InstructionSpec
    data: PointerChainSpec | None = None
    fusion: InlineFusionSpec | None = None


def validate_blueprint(blueprint: ModuleBlueprint) -> None: ...

def blueprint_from_module(module: ModuleInstance) -> ModuleBlueprint: ...

def instantiate_blueprint(
    blueprint: ModuleBlueprint,
    *,
    instance_id: str,
    repeat_count: int,
) -> ModuleInstance: ...
```

`ModuleBlueprint` 的 template/instruction/data/fusion validation 与 `ModuleInstance` 完全相同，由 `validate_blueprint()` 实现；`validate_module()` 必须复用它，禁止复制规则。`blueprint_from_module()` 有意丢弃 `instance_id/repeat_count`；模块库候选要求输入 module 的 `repeat_count == 1`，否则不能转 CandidateRecord。`instantiate_blueprint()` 只填入调用者给出的两项并调用 `validate_module()`。

同文件必须实现唯一 case 编解码入口：

```python
CASE_SCHEMA_VERSION = 1

def encode_case_id(blueprint: ModuleBlueprint) -> str: ...
def decode_case_id(case_id: str) -> ModuleBlueprint: ...
def instantiate_case(
    case_id: str,
    *,
    instance_id: str,
    repeat_count: int,
) -> ModuleInstance: ...
def case_artifact_key(case_id: str) -> str: ...
```

第一版 case_id 是 ASCII、分号分隔的规范字符串，前缀固定为 `bc1`。每段都是 `key=value`；不做 URL decode，不允许空值、空白、控制字符、重复 key 或额外 key。字段顺序也是 schema 的一部分：

```text
bc1;
template=<template_id>;
instruction=<instruction-family>;
<该 instruction family 的全部字段>;
data=<none|pointer_chain>;
<有 data 时 PointerChainSpec 的全部字段>;
fusion=<none|inline>;
<inline 时 loads_per_unit>
```

拼接后的字符串没有换行；上面分行只为阅读。各 instruction 的字段顺序固定：

| discriminator | 后续字段顺序 |
|---|---|
| `hot_loop` | `size_bytes`、`branch_pairs_per_unit` |
| `block_chain` | `block_count`、`block_align_bytes`、`direct_run_length`、`branch_pairs_per_block`、`layout` |
| `itlb_walk` | `function_count`、`cache_lines_per_page`、`mode`、`direct_run_length` |
| `data_access_loop` | `iteration_count` |

有 Data 时后续顺序固定为 `page_count`、`nodes_per_page`、`order`、`node_stride`、`page_stride`、`fusion=inline`、`loads_per_unit`。无 Data 时结尾必须精确为 `data=none;fusion=none`。即使 stride 对某个 order 不生效，也必须按 domain 已验证的规范值 `1` 显式编码，禁止省略默认值。

示例：

```text
bc1;template=hot;instruction=hot_loop;size_bytes=4096;branch_pairs_per_unit=2;data=pointer_chain;page_count=32;nodes_per_page=512;order=node_stride;node_stride=4;page_stride=1;fusion=inline;loads_per_unit=1
```

整数只接受规范十进制：`0` 或不带前导零的正整数；Enum 只接受 `.value`；template_id 使用公共 ID 正则。case_id 最大 512 ASCII bytes。`encode_case_id()` 先调用 `validate_blueprint()`，非法对象抛 SpecValidationError。`decode_case_id()` 按前缀和精确字段序列选择 union、构造 `ModuleBlueprint`、执行 domain validation，然后必须检查 `encode_case_id(decoded) == input`；输入任一条件不满足抛 `CaseDecodeError`，错误包含 segment index/field，不做猜测或默认值补齐。`instantiate_case()` 只能依次调用 `decode_case_id()` 和 `instantiate_blueprint()`，不得维护第二套映射。

`case_artifact_key()` 固定返回 `case_` 加 `sha256(case_id.encode("ascii")).hexdigest()[:24]`。Library、Offline、build artifact 路径和 C 标识只使用该 key；JSON/CSV/日志同时保存原始 case_id，保证可以反解。

禁止事项：不得用 case 数组下标编码参数；不得由 `source_csv/source_row` 回查配置；不得在 validation、fitting、offline 或工具入口中再写正则 parser；不得接受旧 label 作为新 case_id。

### 5.6 Benchmark spec

文件：`benchcomposer/domain/benchmark.py`

```python
@dataclass(frozen=True, slots=True)
class MemorySpec:
    allocator: MemoryAllocator = MemoryAllocator.POSIX
    advice: MemoryAdvice = MemoryAdvice.DEFAULT
    arena_gap_bytes: int = 0
    arena_hint_address: int | None = None
    prefault: bool = False


@dataclass(frozen=True, slots=True)
class ExecutionSpec:
    default_iterations: int = 10_000
    warmup_iterations: int = 0


@dataclass(frozen=True, slots=True)
class BenchmarkSpec:
    benchmark_id: str
    modules: tuple[ModuleInstance, ...]
    memory: MemorySpec = MemorySpec()
    execution: ExecutionSpec = ExecutionSpec()
    seed: int = 1337
```

规则：

- `benchmark_id` 与 `instance_id` 使用相同正则；
- `modules` 不为空；
- tuple 顺序就是执行顺序，禁止添加 `pos/order`；
- 所有 `instance_id` 唯一；
- `default_iterations >= 1`、`warmup_iterations >= 0`；
- `seed` 在 `[0, 2**32-1]`；
- `arena_gap_bytes >= 0` 且是 64 的倍数；
- `arena_hint_address` 若存在，必须大于 0 且 4096 对齐；
- allocator 为 POSIX 时 `arena_gap_bytes` 必须为 0、`arena_hint_address` 必须为 `None`。

### 5.7 Validation 函数

```python
def validate_module(module: ModuleInstance) -> None
def validate_benchmark(spec: BenchmarkSpec) -> None
```

位置：`benchcomposer/domain/module.py`、`benchmark.py`。  
调用位置：`CProgramBuilder.build()` 的第一步，以及所有 JSON decoder 构造对象之后。  
成功返回 `None`；失败抛 `SpecValidationError`，错误包含字段路径，例如 `modules[2].fusion.loads_per_unit`。

## 6. 配置模型与加载

### 6.1 Settings dataclasses

文件：`benchcomposer/config/models.py`

```python
@dataclass(frozen=True, slots=True)
class ToolchainProfile:
    profile_id: str
    compiler: str
    target: str | None
    sysroot: Path | None
    optimization_level: int
    cflags: tuple[str, ...]
    ldflags: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class LocalTargetProfile:
    profile_id: str
    kind: TargetKind
    workdir: Path
    perf_command: str
    taskset_command: str
    collector_start_grace_seconds: float
    timeout_seconds: float


@dataclass(frozen=True, slots=True)
class HdcTargetProfile:
    profile_id: str
    kind: TargetKind
    remote_workdir: str
    hdc_path: Path
    hdc_target: str | None
    collector_kind: CollectorKind
    collector_command: str
    taskset_command: str
    checksum_command: str
    timeout_command: str
    collector_start_grace_seconds: float
    timeout_seconds: float


TargetProfile = LocalTargetProfile | HdcTargetProfile


@dataclass(frozen=True, slots=True)
class MetricProfile:
    profile_id: str
    canonical_events: tuple[str, ...]
    event_groups: tuple[tuple[str, ...], ...]
    event_aliases: Mapping[str, str]
    normalize_to_event: str


@dataclass(frozen=True, slots=True)
class AppSettings:
    project_root: Path
    artifact_root: Path
    matplotlib_style: str
    toolchains: Mapping[str, ToolchainProfile]
    targets: Mapping[str, TargetProfile]
    metrics: Mapping[str, MetricProfile]
```

`Mapping` 实际保存为 `types.MappingProxyType(dict_value)`，避免运行中修改。

### 6.2 Loader

文件：`benchcomposer/config/loader.py`

```python
def load_settings(config_dir: Path) -> AppSettings
```

调用位置：用户代码在 `create_application` 之前显式调用。`create_application` 不自行猜测配置目录。

处理顺序固定：

1. `config_dir.resolve(strict=True)`；
2. 读取 `project.toml`、`toolchains.toml`、`targets.toml`、`metrics.toml`；
3. 检查每个文件顶层 `schema_version == 1`；
4. `project.toml` 的 `project_root` 相对于 `config_dir` 解析，其余相对路径相对于解析后的 `project_root` 解析；
5. 构造 dataclass；
6. 调用 `validate_settings(settings)`；
7. 返回不可变 settings。

```python
def validate_settings(settings: AppSettings) -> None
```

禁止：环境变量自动覆盖、当前工作目录 fallback、CLI override 和可变全局 active profile。

`artifact_root` 必须是绝对目录。Facade validation 对每个 request.output_dir 调用 `resolve(strict=False)`，要求它位于 artifact_root 内；不满足直接 ConfigError。workflow 只创建所需子目录，不删除整个 output_dir。原子写临时文件始终放在目标文件同目录，保证 `Path.replace()` 不跨文件系统，因此不配置全局 temporary_root。

### 6.3 TOML 最小 schema

`config/project.toml`：

```toml
schema_version = 1
project_root = ".."

[paths]
artifact_root = "artifacts"

[reports]
matplotlib_style = "default"
```

对第 18.2 节列出的 reporting workflow，JSON/CSV/Markdown/PNG 是第一版固定输出集合，不提供关闭开关；run 不生成没有意义的 PNG。Build 与 offline-prepare 只写 build metadata/bundle manifest，不进入 ReportService。JSON 失败使 workflow 失败，其他格式失败按 ReportFailure 返回。

`toolchains.toml` 每个 `[toolchains.<id>]` 必须给出 compiler、optimization_level、cflags、ldflags；target/sysroot 可空。

`targets.toml`：LOCAL 必须给出本地绝对/相对 workdir、perf_command、taskset_command 和 collector_start_grace_seconds，禁止出现 HDC 字段；HDC 必须给出 hdc_path、remote_workdir、collector_kind、collector_command、taskset_command、checksum_command、timeout_command、collector_start_grace_seconds，hdc_target 可空。loader 根据 kind 构造 union 的对应 dataclass。LOCAL 的 kind 必须为 LOCAL，HDC 的 kind 必须为 HDC。grace 必须在 `[0.01, 5.0]` 秒内，它是 collector 启动后发送 SIGUSR1 前的受控等待，不得在代码中硬编码 sleep 常数。checksum_command 第一版填 `sha256sum`；timeout_command 第一版填 `timeout`，均由目标机脚本使用。

host 侧 `compiler`、LOCAL perf/taskset 可以是 PATH 中的可执行名或绝对路径；包含 `/` 时 loader 转绝对路径并验证 executable，不包含 `/` 时用 `shutil.which` 验证。`hdc_path` 必须解析为存在且 executable 的 host 绝对路径。HDC 的 collector/taskset/checksum/timeout 在目标机执行，host 不用 shutil.which；它们只能是匹配 `^[A-Za-z0-9_./-]+$` 的命令名或 POSIX 绝对路径，禁止空格和 shell 元字符。`sysroot`、workdir 等路径按 project root 解析。

remote_workdir 必须是以 `/` 开头、无 NUL/换行、按 `PurePosixPath` normalize 后不含 `..` 的绝对路径；hdc_target 必须是无空白控制字符的单行 selector。HdcTransport 仍对每个动态 remote argument 做一次且仅一次 shlex.quote。

`metrics.toml`：`event_groups` 保存传给 collector 的原始 event 字符串；`event_aliases` 的方向固定为 `collector_event -> canonical_event`；`canonical_events` 是第 14.4 节固定全集的非空无重复子序列。每个 group event 必须在 aliases 中，alias 后所有非 reference canonical event 必须恰好覆盖一次；`normalize_to_event` 保存 canonical event 名，必须在 canonical_events 中，且每组必须恰有一个 event alias 到它。额外 alias、未使用 canonical event、同组重复 event 都是 ConfigError。

三个文件的结构示例（值是 schema 示例，不是要求使用该绝对路径）：

```toml
# toolchains.toml
schema_version = 1

[toolchains.ohos_clang]
compiler = "/opt/ohos/llvm/bin/clang"
target = "aarch64-linux-ohos"
sysroot = "/opt/ohos/sysroot"
optimization_level = 0
cflags = ["-fno-omit-frame-pointer"]
ldflags = []
```

```toml
# targets.toml
schema_version = 1

[targets.local_aarch64]
kind = "local"
workdir = "artifacts/local_work"
perf_command = "perf"
taskset_command = "taskset"
collector_start_grace_seconds = 0.2
timeout_seconds = 120.0

[targets.ohos_device]
kind = "hdc"
remote_workdir = "/data/local/tmp/benchcomposer"
hdc_path = "/opt/hdc"
hdc_target = "127.0.0.1:8710"
collector_kind = "hiperf"
collector_command = "hiperf"
taskset_command = "taskset"
checksum_command = "sha256sum"
timeout_command = "timeout"
collector_start_grace_seconds = 0.2
timeout_seconds = 120.0
```

```toml
# metrics.toml
schema_version = 1

[metrics.arm_frontend]
canonical_events = ["instructions:u", "cpu-cycles:u", "l1i_cache:u", "l1i_cache_refill:u"]
event_groups = [
  ["instructions:u", "cpu-cycles:u", "l1i_cache:u"],
  ["instructions:u", "l1i_cache_refill:u"],
]
normalize_to_event = "instructions:u"

[metrics.arm_frontend.event_aliases]
"instructions:u" = "instructions:u"
"cpu-cycles:u" = "cpu-cycles:u"
"l1i_cache:u" = "l1i_cache:u"
"l1i_cache_refill:u" = "l1i_cache_refill:u"
```

optional TOML 字段通过省略表示 None，不使用字符串 `""`、`"none"`。unknown key 一律 ConfigError。正式配置必须把现有 DevEco clang/sysroot、HDC selector 和事件组迁入这些字段，不能在 Python 中保留 profile 常量。

`config/fitting.toml` 不属于 `AppSettings`，由第 17.1 节的 `benchcomposer.fitting.config.load_fitting_settings()` 单独读取。第一版不存在 `suites.toml`；调用者使用第 16.1 节的强类型 sweep 对象声明本次要测的参数集合。workflow 不打开 suite 文件，也不存在进程级默认 suite 或固定 case 总数。

## 7. Codegen 中间模型

文件：`benchcomposer/codegen/fragments.py`

### 7.1 Assembly slots

```python
class SlotKind(str, Enum):
    FIXED = "fixed"
    INJECTABLE = "injectable"
    CONTROL = "control"


@dataclass(frozen=True, slots=True)
class AsmSlot:
    kind: SlotKind
    asm: str | None


@dataclass(frozen=True, slots=True)
class InstructionUnitPlan:
    unit_id: str
    slots: tuple[AsmSlot, ...]
```

规则：

- 每个 unit 恰好 16 个最终 instruction slots；
- `INJECTABLE` 初始 `asm=None`；
- 未融合 Data 的 injectable slot 在渲染时变成 `nop`；
- `FIXED` 和 `CONTROL` 必须有一条恰好一个 AArch64 指令的 asm；label 不计 slot，作为 kernel control metadata 单独保存。

### 7.2 Kernel 与 instruction plan

```python
@dataclass(frozen=True, slots=True)
class KernelPlan:
    symbol: str
    alignment: int
    units: tuple[InstructionUnitPlan, ...]
    labels_before_slot: Mapping[int, tuple[str, ...]]


@dataclass(frozen=True, slots=True)
class InstructionPlan:
    instance_id: str
    family: InstructionFamily
    entry_symbol: str
    epilogue_symbol: str
    kernels: tuple[KernelPlan, ...]
    table_symbols: tuple[str, ...]
    init_statements: tuple[str, ...]
```

`labels_before_slot` 的 key 是 kernel 展平后的 0-based slot index。label 只用于 branch target，不占 4 bytes。

### 7.3 Data plan

```python
@dataclass(frozen=True, slots=True)
class DataPlan:
    instance_id: str
    pool_symbol: str
    cursor_symbol: str
    offsets_symbol: str
    pool_bytes: int
    offsets: tuple[int, ...]
    declarations: tuple[str, ...]
    init_function: str
    access_instruction: str
```

`access_instruction` 第一版固定为 `ldr x11, [x11]`。Data plan 不产生可单独调用的 burst runner。

### 7.4 C fragments 与 program

```python
@dataclass(frozen=True, slots=True)
class CFragment:
    includes: frozenset[str] = frozenset()
    macros: tuple[str, ...] = ()
    declarations: tuple[str, ...] = ()
    definitions: tuple[str, ...] = ()
    init_statements: tuple[str, ...] = ()
    cleanup_statements: tuple[str, ...] = ()


@dataclass(frozen=True, slots=True)
class GeneratedProgram:
    benchmark_id: str
    source: str
    metadata: Mapping[str, object]
```

`GeneratedProgram.source` 是 ASCII 文本。metadata 必须 JSON serializable。

`CFragment` 不直接嵌套其他 fragment。`definitions` 可以包含完整函数定义；唯一 `main` 定义只能来自 runtime fragment。

## 8. Instruction、Data 与 Fusion 函数

### 8.1 Instruction builders

文件和签名：

```python
# codegen/instructions/hot_loop.py
def build_hot_loop_plan(instance_id: str, spec: HotLoopSpec) -> InstructionPlan

# codegen/instructions/block_chain.py
def build_block_chain_plan(
    instance_id: str,
    spec: BlockChainSpec,
    *,
    seed: int,
) -> InstructionPlan

# codegen/instructions/itlb_walk.py
def build_itlb_walk_plan(
    instance_id: str,
    spec: ItlbWalkSpec,
    *,
    seed: int,
) -> InstructionPlan

# codegen/instructions/data_access_loop.py
def build_data_access_loop_plan(
    instance_id: str,
    spec: DataAccessLoopSpec,
) -> InstructionPlan
```

调用位置：只能由 `ModuleRegistry.build_instruction_plan()` 调用。

每个 builder：

- 输入已经通过 domain validation 的 spec；
- 不读取文件、全局配置或随机全局状态；
- 所有随机顺序使用局部 `random.Random(seed)`；
- 输出未融合的 `InstructionPlan`；
- 不知道 memory allocator、编译器、runner 或日志。

Block layout 算法固定：

```python
def compute_block_physical_order(
    block_count: int,
    block_align_bytes: int,
    layout: BlockLayout,
    *,
    seed: int,
) -> tuple[int, ...]
```

- LINEAR：`0..block_count-1`；
- IN_PAGE_SHUFFLE：page 顺序不变，每页 block 使用 bit-reversal order；
- PAGE_SHUFFLE：page 使用局部 RNG shuffle，每页内部保持线性；
- FULL_SHUFFLE：全部 block 使用局部 RNG shuffle；
- page 中 block 数为 `4096 // block_align_bytes`；最后不足一页只保留有效 id。

物理 order 决定函数定义顺序；逻辑执行链仍是 block id `0 -> 1 -> ...`。IN_PAGE_SHUFFLE 与 PAGE_SHUFFLE 禁止复用同一实现。

Block control tail 固定：最后 block 使用 `b <module_epilogue>`；普通 direct block 使用 `b <next_symbol>`；间接边界使用最少 movz/movk 把 next id 放入 x0，再用 `adrp/add` 取 table base、`ldr x16, [x17, x0, lsl #3]` 和 `br x16`。builder 必须先计算 tail 实际指令数，再分配 branch pair/injectable slots。

`direct_run_length=D` 的精确定义：逻辑 block id 按 0..N-1 分成长度 D 的连续 segment；segment 内边用 direct `b`，segment 尾到下一 segment 首用 table indirect branch，最后一个 block 到 epilogue。D=N 时没有 table dispatch edge，但 table_symbols 仍为空而非生成未使用 table。

ITLB 物理函数 order 使用局部 RNG shuffle。CHAIN execution order 使用当前约束算法：首元素随机选取，后续优先选择物理 rank 距离至少 4 的剩余函数；无候选时降为至少 2；仍无时从全部剩余中选。FOR_CALL execution order固定按 function id 递增。每个函数 `aligned(4096)`；CHAIN 以 branch/indirect br 连接，FOR_CALL 由 module entry 依次 `bl` 每个函数。

ITLB CHAIN 的 direct_run_length=0 表示每条 edge 都用 table indirect branch；大于 0 时对已计算的 execution order 按相同 segment 规则连接。最后函数始终到 epilogue。FOR_CALL 禁止 table 和 chain edge。

`ModuleRegistry`：

```python
class ModuleRegistry:
    def build_instruction_plan(
        self,
        instance_id: str,
        spec: InstructionSpec,
        *,
        seed: int,
    ) -> InstructionPlan: ...


def create_default_registry() -> ModuleRegistry
```

registry 在 bootstrap 中创建一次；不得在 workflow 或 validation 中再次构建 manager。

### 8.2 Pointer offsets

文件：`benchcomposer/codegen/data/pointer_chain.py`

```python
def build_pointer_offsets(spec: PointerChainSpec, *, seed: int) -> tuple[int, ...]
```

算法：

1. page p 中 node i 的 pool offset 为 `p*4096 + floor(i * 512 / nodes_per_page) * 8`；
2. LINEAR：page 从小到大，每页 node 从小到大；
3. LINE_SHUFFLE：每页独立使用同一个局部 RNG 连续 shuffle node order；
4. NODE_STRIDE：先构造 LINEAR 全序列，再使用与总 node count 互质的 normalized stride 形成环；
5. PAGE_STRIDE：使用与 page count 互质的 normalized page stride形成 page 环，对每个 node offset 遍历全部 page；
6. RANDOM：局部 RNG 原地 shuffle LINEAR 全序列；
7. 结果必须包含每个 node 恰好一次。

stride normalization：从 `stride % count` 开始，0 改为 1，递增并回绕，直到与 count 的 gcd 为 1。

```python
def build_pointer_chain_plan(
    instance_id: str,
    spec: PointerChainSpec,
    *,
    seed: int,
) -> DataPlan
```

调用位置：`CProgramBuilder._build_module()`；输入 Data spec，输出 storage、offsets、init 和单条 load 指令。

`DataPlan` 必须生成 `static uint8_t *<pool_symbol>`、`static uintptr_t <cursor_symbol>` 和 `static const size_t <offsets_symbol>[]`。memory fragment 只负责令 pool_symbol 指向已分配 region；`init_function` 在分配之后按 offsets 顺序写：第 i 个 node 保存 `pool + offsets[(i+1) % count]` 的 uintptr_t，并把 cursor 初始化为 `pool + offsets[0]`。node address 必须 8-byte 对齐且落在 pool 内；空 offsets 不可能通过 domain validation。该 init 就是原 Pre 职责的唯一实现，禁止在 main/workflow 再生成初始化 C 字符串。

### 8.3 Seed 派生

文件：`benchcomposer/codegen/symbols.py`

```python
def derive_instance_seed(benchmark_seed: int, instance_id: str, namespace: str) -> int
```

算法固定：计算 `sha256(f"{benchmark_seed}:{instance_id}:{namespace}".encode("ascii"))`，取前 4 bytes 按 big-endian 转为无符号 32-bit int。禁止使用 Python `hash()`。

namespace 固定值：`instruction-layout`、`data-layout`、`linearity-order`。

### 8.4 Fusion

文件：`benchcomposer/codegen/fusion.py`

```python
def select_injection_positions(slot_count: int, load_count: int) -> tuple[int, ...]
```

输入是某 unit 中 `INJECTABLE` slot 的数量 N 和 load 数 K。要求 `1 <= K <= N`。返回 injectable 列表内部的 0-based 位置：

```python
positions = tuple(((i + 1) * N) // (K + 1) for i in range(K))
```

必须断言位置唯一且严格递增。

```python
def fuse_inline_data(
    instruction: InstructionPlan,
    data: DataPlan,
    fusion: InlineFusionSpec,
) -> InstructionPlan
```

处理每个 `InstructionUnitPlan`：

1. 收集 injectable slots；
2. 调用 `select_injection_positions`；
3. 将选中 slot 替换为 `AsmSlot(FIXED, data.access_instruction)`；
4. 其他 injectable slot 保持，最终 renderer 变成 `nop`；
5. 返回新的不可变 InstructionPlan。

无 Data 时禁止调用此函数。

### 8.5 Module renderer

文件：`benchcomposer/codegen/program.py`

```python
def emit_module_fragment(
    instruction: InstructionPlan,
    data: DataPlan | None,
) -> CFragment
```

调用位置：`CProgramBuilder.build()` 在 fusion 完成之后。函数负责把 plan 渲染为唯一 module entry、kernel、table、data storage 和 data init definition；有 Data 时把 `init_<instance_id>_data();` 放入 init_statements，无 Data 时不生成 data global/init。该函数不生成 memory allocation和 main。

## 9. AArch64 生成约定

### 9.1 寄存器契约

所有 instruction builder 必须遵守：

| 寄存器 | 用途 |
|---|---|
| `x0` | dispatch index、函数临时参数 |
| `x9`、`x10` | instruction payload accumulator |
| `x11` | pointer-chain cursor，所有内联 load 固定使用 |
| `x12` | DataAccessLoop iteration counter；其他 family 仅可作易失临时寄存器 |
| `x16`、`x17` | indirect target/table 临时寄存器 |
| `x19` | 当前模块 cursor global 地址，callee-saved |
| `x30` | link register |

禁止 instruction payload 使用 x11、x19。间接 dispatch 禁止调用可能破坏 x11 的 C helper。

### 9.2 模块 entry/epilogue

每个 `ModuleInstance` 生成唯一 `run_<instance_id>_once` assembly entry：

- entry 保存 x19/x30；
- 有 Data 时将 cursor global 地址放入 x19，将 cursor 值载入 x11；
- 初始化 x9/x10；
- 跳入 instruction kernel；
- 所有 kernel 最终跳到唯一 module epilogue；
- epilogue 有 Data 时把 x11 写回 cursor global；
- 恢复 x19/x30 并 `ret`。

BlockChain 和 ITLB 的 indirect dispatch 必须直接通过生成的 table 加载地址后使用 `br`，不得跳入 C dispatcher。

### 9.3 Instruction unit

- HotLoop 每 64B 为一个 unit；前两 slots 固定为 `add x9, x9, #1`、`eor x10, x10, x9`，branch pairs 占两 slots，其余 injectable。
- BlockChain 每 block 为一个 64B unit；branch pairs 与 control tail 为固定 slots，其余 injectable。
- ITLB 每函数每 64B cache line 为一个 unit；第一 line 包含 payload，最后 line 包含 control tail，其他 slots injectable。
- DataAccessLoop 只有一个 64B loop-body unit：entry 把 `iteration_count` 放入 x12；body 的 payload/injectable slots 后固定使用 `subs x12, x12, #1; b.ne <body>`，退出到 module epilogue。x12 因此是该 family 的局部 loop counter，其他 family 不得依赖其值。

每个 unit 渲染后必须通过 metadata 记录 16 条实际指令；golden test 必须检查。

## 10. Memory、Execution 与 Runtime

### 10.1 Memory planner

文件：`benchcomposer/codegen/memory.py`

```python
@dataclass(frozen=True, slots=True)
class MemoryRegionPlan:
    instance_id: str
    symbol: str
    size_bytes: int
    alignment: int
    arena_offset: int | None


@dataclass(frozen=True, slots=True)
class MemoryLayoutPlan:
    allocator: MemoryAllocator
    regions: tuple[MemoryRegionPlan, ...]
    arena_size_bytes: int
```

```python
def build_memory_layout(
    spec: MemorySpec,
    data_plans: tuple[DataPlan, ...],
) -> MemoryLayoutPlan

def emit_memory_fragment(
    spec: MemorySpec,
    layout: MemoryLayoutPlan,
    data_plans: tuple[DataPlan, ...],
) -> CFragment
```

POSIX：每区 `posix_memalign(4096, size)`。  
ARENA：一个 anonymous mmap，region 依次按 4096 对齐，region 后加 gap；arena 总大小向上对齐 4096。  
advice 对每个实际 region 调用；prefault 每 4096 bytes 写一次 volatile byte。  
任意分配失败输出 protocol error record 并返回 exit code 2。

### 10.2 Execution

文件：`benchcomposer/codegen/execution.py`

```python
def emit_execution_fragment(spec: BenchmarkSpec) -> CFragment
```

必须生成：

- warmup loop；
- 按 `spec.modules` 顺序调用；
- 每个 module 每 outer iteration 调用 `repeat_count` 次；
- 正式 outer loop；
- `completed_iterations` 计数；
- abort signal 检查。

Execution fragment 只定义 `run_all_modules_once()` 和与 repeat 相关的 helper，不定义 main。`run_all_modules_once()` 按 tuple 顺序调用每个 entry，并在函数内部展开/循环 repeat_count。

C binary 接受：

```text
argv[1] = iterations，可省略，省略使用 ExecutionSpec.default_iterations
argv[2] = warmup_iterations，可省略，省略使用 ExecutionSpec.warmup_iterations
```

非法或 0 iterations 使用默认值；非法 warmup 使用默认值。

### 10.3 Runtime 和日志协议

文件：`benchcomposer/codegen/runtime.py`

```python
def emit_runtime_fragment(
    spec: BenchmarkSpec,
    memory_layout: MemoryLayoutPlan,
    *,
    init_statements: tuple[str, ...],
    cleanup_statements: tuple[str, ...],
) -> CFragment
```

保留 SIGUSR1 start、SIGTERM/SIGINT abort 语义。benchmark 完成初始化与 warmup 后输出 ready，等待 SIGUSR1，再开始计时。

signal handler 只能设置 `volatile sig_atomic_t start_requested/abort_requested`，禁止在 handler 内 printf、malloc 或 cleanup。main 在线程中先阻塞相关 signals、检查 flags，再在 `while (!start_requested && !abort_requested)` 中调用 `sigsuspend` 临时恢复 mask，避免 check/sleep race；禁止 busy-spin 占满被测 CPU。

Runtime fragment 是唯一 main 生成者。main 固定顺序：注册 signal -> 解析 argv -> 执行所有 init_statements -> 输出 memory records -> warmup -> ready/wait -> 收到 SIGUSR1 后输出 started -> 计时 outer loop调用 `run_all_modules_once` -> completed -> cleanup_statements 逆序执行 -> return。任一 init 失败跳到统一 cleanup 并返回 2。

机器日志每行格式固定：

```text
BCLOG <compact-json>
```

JSON 无空格、UTF-8/ASCII key、`schema_version=1`。记录类型：

```json
{"schema_version":1,"type":"ready","benchmark_id":"...","pid":123}
{"schema_version":1,"type":"memory_region","benchmark_id":"...","instance_id":"...","address":1234,"size_bytes":4096}
{"schema_version":1,"type":"started","benchmark_id":"...","requested_iterations":100,"warmup_iterations":1}
{"schema_version":1,"type":"completed","benchmark_id":"...","completed_iterations":100,"bench_seconds":0.123}
{"schema_version":1,"type":"error","benchmark_id":"...","stage":"memory","message":"..."}
```

address 使用十进制无符号整数，避免 JSON hex。所有机器日志只能由 runtime emitter 生成；module emitter 不得自行 `printf`。

每条 BCLOG 固定用 `fprintf(stderr, ...)` 后立即 `fflush(stderr)`；不得写 stdout，确保 Local runner 能在进程未退出时可靠观察 ready。JSON string value 必须由生成器做 C/JSON 双层 escaping，benchmark/instance ID 已受 ASCII 正则约束。

## 11. CProgramBuilder、Renderer 与 Writer

### 11.1 Builder

文件：`benchcomposer/codegen/program.py`

```python
class CProgramBuilder:
    def __init__(self, registry: ModuleRegistry) -> None: ...

    def build(self, spec: BenchmarkSpec) -> GeneratedProgram: ...
```

唯一调用者：`BuildService.generate_source()`。

执行顺序固定：

1. `validate_benchmark(spec)`；
2. 为每个 module 派生 instruction/data seed；
3. registry 构建 InstructionPlan；
4. 有 Data 时构建 DataPlan 并 inline fusion；
5. 构建全局 memory layout；
6. 调用 `emit_module_fragment` 生成 module fragments；
7. 生成 memory fragment 和 execution fragment；
8. 按 `memory -> modules(tuple order) -> execution` 收集 init_statements，按相同顺序收集 cleanup_statements；
9. 将收集结果传入 `emit_runtime_fragment`；
10. fragment 顺序固定为 `memory -> modules -> execution -> runtime`；
11. `render_c_source(...)`；
12. 返回 GeneratedProgram。

```python
def render_c_source(
    *,
    benchmark_id: str,
    fragments: tuple[CFragment, ...],
) -> str
```

include 去重并按字典序；其他序列保持 fragment 顺序。输出末尾恰好一个换行。

renderer 输出段落固定为 includes、macros、declarations、definitions。`init_statements`/`cleanup_statements` 不直接输出在顶层，它们已经由 runtime fragment 写入 main。若最终 fragments 中仍有未消费的 init/cleanup，CProgramBuilder 必须抛 CodegenError。

### 11.2 Writer

文件：`benchcomposer/codegen/writer.py`

```python
def write_source_artifact(
    program: GeneratedProgram,
    output_dir: Path,
) -> SourceArtifact
```

写入：

```text
<output_dir>/program.c
<output_dir>/program.metadata.json
```

source 使用 ASCII 严格编码；metadata 使用 UTF-8 JSON。SHA-256 对实际文件 bytes 计算。

program.metadata 固定包含 schema_version=1、benchmark（按 domain/serialization 的 BenchmarkSpec primitive mapping 完整编码，不放 dataclass 对象）、codegen_version=`1`、每 instance 的 instruction/data derived seed、family、entry/epilogue/table symbols、每 kernel unit/slot primitive metadata、MemoryLayoutPlan primitive mapping。writer 计算源码 sha 后在写出的 metadata 顶层增加 source_sha256；GeneratedProgram.metadata 本身不保存该字段，避免计算前伪值。metadata 不保存 Python repr、对象地址或生成时间，保证同 spec 字节稳定。

## 12. Artifacts、Requests 与 Results

文件：`benchcomposer/domain/artifacts.py`、`requests.py`、`results.py`。BuildRequest、RunOptions、RunRequest 和不依赖 workflow 类型的共享 BenchmarkDefaults 位于 domain/requests.py；依赖 SuiteDefinition 或 fitting 类型的 workflow request 放在各自 `application/workflows/*.py`，禁止为了“集中 request”制造 domain 反向依赖。

### 12.1 Artifacts

```python
@dataclass(frozen=True, slots=True)
class SourceArtifact:
    benchmark_id: str
    source_path: Path
    metadata_path: Path
    sha256: str


@dataclass(frozen=True, slots=True)
class BinaryArtifact:
    benchmark_id: str
    binary_path: Path
    sha256: str
    source: SourceArtifact
    toolchain_profile_id: str
    compile_command: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class RawRunArtifact:
    run_id: str
    benchmark_id: str
    run_dir: Path
    combined_log_path: Path
    exit_code: int
    duration_seconds: float | None


@dataclass(frozen=True, slots=True)
class OfflineBundleArtifact:
    bundle_id: str
    bundle_dir: Path
    manifest_path: Path
    manifest_sha256: str
```

Direct Local/HDC runner 填 wall-clock duration；offline reader 无可靠 host wall-clock 时填 None。该字段只用于诊断，不参与指标或拟合。

### 12.2 Build/Run requests

```python
@dataclass(frozen=True, slots=True)
class BuildRequest:
    benchmark: BenchmarkSpec
    toolchain_profile_id: str
    output_dir: Path
    force_rebuild: bool = False


@dataclass(frozen=True, slots=True)
class RunOptions:
    iterations: int | None = None
    warmup_iterations: int | None = None
    rounds: int = 1
    cpu_core: int = 0
    timeout_seconds: float | None = None


@dataclass(frozen=True, slots=True)
class RunRequest:
    benchmark: BenchmarkSpec
    toolchain_profile_id: str
    target_profile_id: str
    metric_profile_id: str
    output_dir: Path
    options: RunOptions = RunOptions()
    force_rebuild: bool = False
```

`RunRequest` 不嵌套 `BuildRequest`，避免调用者为同一次 run 维护两套 output dir。`ExecutionService` 必须从它构造内部 `BuildRequest`。Validation：iterations/warmup 非 None 时分别满足 `>=1`/`>=0`；rounds `>=1`；cpu_core `>=0`；output dir 进入 workflow 时 resolve。公共 request 禁止使用隐式相对输出目录默认值。

### 12.3 通用错误与报告结果

```python
@dataclass(frozen=True, slots=True)
class ErrorInfo:
    error_type: str
    stage: str
    message: str
    benchmark_id: str | None = None
    cause_type: str | None = None


@dataclass(frozen=True, slots=True)
class ReportFailure:
    format: str
    message: str


@dataclass(frozen=True, slots=True)
class ReportArtifacts:
    json_path: Path
    auxiliary_json_paths: tuple[Path, ...] = ()
    csv_paths: tuple[Path, ...] = ()
    markdown_path: Path | None = None
    png_paths: tuple[Path, ...] = ()
    failures: tuple[ReportFailure, ...] = ()
```

`ErrorInfo` 用于批量 item 的可序列化失败记录；单 benchmark 的不可恢复错误仍抛第 18.4 节定义的异常。`ReportArtifacts.json_path` 必须存在；auxiliary JSON 也属于强制事实文件，写失败时 workflow 失败；CSV/Markdown/PNG 允许失败并记录。

### 12.4 Build 与 Metric results

```python
@dataclass(frozen=True, slots=True)
class MetricVector:
    values: Mapping[str, int | float | None]


@dataclass(frozen=True, slots=True)
class BuildResult:
    schema_version: int
    build_id: str
    benchmark: BenchmarkSpec
    binary: BinaryArtifact

    @property
    def source(self) -> SourceArtifact:
        return self.binary.source


@dataclass(frozen=True, slots=True)
class RuntimeSummary:
    requested_iterations: int
    warmup_iterations: int
    completed_iterations: int
    rounds: int
    groups_per_round: int
    median_bench_seconds: float


@dataclass(frozen=True, slots=True)
class BenchmarkRunResult:
    schema_version: int
    workflow_id: str
    run_id: str
    benchmark: BenchmarkSpec
    binary: BinaryArtifact
    raw_run: RawRunArtifact
    raw_counts: MetricVector
    derived_metrics: MetricVector
    runtime: RuntimeSummary
    reports: ReportArtifacts | None = None
```

`schema_version` 构造时固定传 `1`。`build_id`/`run_id` 是 UUID4 的字符串规范形式；workflow_id 按第 18.3 节生成。`RuntimeSummary.requested_iterations` 是 RunOptions override 后实际传给 binary 的值；median_bench_seconds 对各 ParsedRound 第一 group 的 bench_seconds 取 median。`reports=None` 是 workflow 内部尚未渲染的中间状态；Facade 返回前必须通过 `dataclasses.replace` 填入 ReportArtifacts。

### 12.5 Library、Offline、Linearity、Validation 与 Analysis results

```python
@dataclass(frozen=True, slots=True)
class LibraryItemResult:
    case_id: str
    artifact_key: str
    status: ItemStatus
    run: BenchmarkRunResult | None
    error: ErrorInfo | None


@dataclass(frozen=True, slots=True)
class LibraryRunResult:
    schema_version: int
    workflow_id: str
    suite_id: str
    items: tuple[LibraryItemResult, ...]
    candidate_library: CandidateLibrary
    reports: ReportArtifacts | None = None


@dataclass(frozen=True, slots=True)
class OfflinePrepareResult:
    schema_version: int
    workflow_id: str
    bundle: OfflineBundleArtifact
    case_count: int


@dataclass(frozen=True, slots=True)
class LinearityMetricComparison:
    metric: str
    expected: float | None
    observed: float | None
    relative_error: float | None


@dataclass(frozen=True, slots=True)
class LinearityCombinedResult:
    module_order: tuple[int, ...]
    run: BenchmarkRunResult
    comparisons: tuple[LinearityMetricComparison, ...]


@dataclass(frozen=True, slots=True)
class LinearityCaseResult:
    combination_id: str
    single_runs: tuple[BenchmarkRunResult, ...]
    combined_results: tuple[LinearityCombinedResult, ...]


@dataclass(frozen=True, slots=True)
class LinearityResult:
    schema_version: int
    workflow_id: str
    cases: tuple[LinearityCaseResult, ...]
    reports: ReportArtifacts | None = None


@dataclass(frozen=True, slots=True)
class ValidationMetricComparison:
    metric: str
    target: float
    predicted: float | None
    measured: float | None
    measured_relative_error: float | None


@dataclass(frozen=True, slots=True)
class ValidationResult:
    schema_version: int
    workflow_id: str
    solution_rank: int
    benchmark_run: BenchmarkRunResult
    comparisons: tuple[ValidationMetricComparison, ...]
    reports: ReportArtifacts | None = None


@dataclass(frozen=True, slots=True)
class ClusterSummary:
    cluster_id: int
    template_id: str
    candidate_ids: tuple[str, ...]
    representative_id: str


@dataclass(frozen=True, slots=True)
class FamilyMetricSummary:
    template_id: str
    metric: str
    candidate_count: int
    minimum_per_instruction: float
    median_per_instruction: float
    maximum_per_instruction: float


@dataclass(frozen=True, slots=True)
class DimensionCoverage:
    metric: str
    minimum_per_instruction: float
    median_per_instruction: float
    maximum_per_instruction: float
    target_per_instruction: float | None
    target_in_range: bool | None


@dataclass(frozen=True, slots=True)
class TargetResidual:
    metric: str
    target_per_instruction: float
    nearest_candidate_id: str
    nearest_per_instruction: float
    absolute_residual: float
    relative_residual: float | None


@dataclass(frozen=True, slots=True)
class AnalysisResult:
    schema_version: int
    workflow_id: str
    clusters: tuple[ClusterSummary, ...]
    family_summary: tuple[FamilyMetricSummary, ...]
    dimension_coverage: tuple[DimensionCoverage, ...]
    target_residuals: tuple[TargetResidual, ...]
    reports: ReportArtifacts | None = None
```

前向引用 `CandidateLibrary`、`FitResult` 等通过 `from __future__ import annotations` 处理。所有 `results.py` 文件必须启用该 import。

## 13. Application Ports 与基础设施

workflow 只依赖下列 reporting port，不得 import `benchcomposer.reporting`。具体 `ReportService` 由 bootstrap 注入：

```python
class ReportWriter(Protocol):
    def render_run(self, result: BenchmarkRunResult, output_dir: Path) -> ReportArtifacts: ...
    def render_library(self, result: LibraryRunResult, output_dir: Path) -> ReportArtifacts: ...
    def render_fit(self, result: FitResult, output_dir: Path) -> ReportArtifacts: ...
    def render_validation(self, result: ValidationResult, output_dir: Path) -> ReportArtifacts: ...
    def render_linearity(self, result: LinearityResult, output_dir: Path) -> ReportArtifacts: ...
    def render_analysis(self, result: AnalysisResult, output_dir: Path) -> ReportArtifacts: ...


class JsonDocumentStore(Protocol):
    def write(self, value: object, path: Path) -> Path: ...
    def read(self, path: Path) -> Mapping[str, object]: ...


class CsvTableStore(Protocol):
    def write_rows(
        self,
        headers: tuple[str, ...],
        rows: tuple[Mapping[str, object], ...],
        path: Path,
    ) -> Path: ...


@dataclass(frozen=True, slots=True)
class OfflinePackCase:
    case_id: str
    artifact_key: str
    benchmark: BenchmarkSpec
    binary: BinaryArtifact
    cpu_core: int


@dataclass(frozen=True, slots=True)
class OfflineImportedCase:
    case_id: str
    artifact_key: str
    benchmark: BenchmarkSpec
    binary: BinaryArtifact
    raw_run: RawRunArtifact | None
    error: ErrorInfo | None


@dataclass(frozen=True, slots=True)
class OfflineBundleReadResult:
    suite_id: str
    metrics: MetricProfile
    options: RunOptions
    cases: tuple[OfflineImportedCase, ...]


class OfflineBundlePackager(Protocol):
    def package(
        self,
        *,
        bundle_id: str,
        suite_id: str,
        cases: tuple[OfflinePackCase, ...],
        metrics: MetricProfile,
        target: HdcTargetProfile,
        options: RunOptions,
        output_dir: Path,
    ) -> OfflineBundleArtifact: ...


class OfflineBundleReader(Protocol):
    def read(self, bundle_dir: Path) -> OfflineBundleReadResult: ...
```

### 13.1 Process

文件：`application/ports.py`

```python
@dataclass(frozen=True, slots=True)
class ProcessRequest:
    argv: tuple[str, ...]
    cwd: Path | None = None
    env: Mapping[str, str] | None = None
    timeout_seconds: float | None = None


@dataclass(frozen=True, slots=True)
class ProcessResult:
    return_code: int
    stdout: str
    stderr: str
    duration_seconds: float


class ProcessExecutor(Protocol):
    def execute(self, request: ProcessRequest) -> ProcessResult: ...
```

实现：`infrastructure/process.py::SubprocessExecutor`。禁止 `shell=True`。

### 13.2 Compiler

```python
class Compiler(Protocol):
    def compile(
        self,
        source: SourceArtifact,
        profile: ToolchainProfile,
        output_dir: Path,
    ) -> BinaryArtifact: ...
```

实现：`infrastructure/compiler.py::CCompiler`。命令固定顺序：`compiler`；target 非 None 时 `--target=<target>`；sysroot 非 None 时 `--sysroot=<absolute-posix-path>`；`-std=gnu11`；`-O<n>`；cflags；`-o`、binary absolute path、source absolute path；ldflags。profile 的 target 字段只保存 target triple，不保存 `--target=` 前缀。失败抛 `CompileError`，异常保存完整 argv/stdout/stderr。

### 13.3 Runner

```python
class BenchmarkRunner(Protocol):
    def run(
        self,
        binary: BinaryArtifact,
        target: TargetProfile,
        metrics: MetricProfile,
        options: RunOptions,
        output_dir: Path,
    ) -> RawRunArtifact: ...
```

实现：

- `LocalPerfRunner`：只接受 LOCAL target；
- `HdcPerfRunner`：只接受 HDC target，并依赖 HdcTransport。

### 13.4 HDC transport

```python
class HdcTransport(Protocol):
    def ensure_dir(self, remote_dir: str) -> None: ...
    def send(self, local_path: Path, remote_path: str) -> None: ...
    def fetch(self, remote_path: str, local_path: Path) -> None: ...
    def chmod_executable(self, remote_path: str) -> None: ...
    def execute(self, remote_argv: tuple[str, ...], *, cwd: str) -> ProcessResult: ...
```

所有 HDC 命令通过 argv list 构造。`hdc_target` 存在时每次命令添加 `-t <target>`。remote shell 参数由 adapter 单点 `shlex.quote`，workflow 不处理引号。

### 13.5 LocalPerfRunner 执行顺序

对每个 round、每个 event group 都启动一个全新的 benchmark 进程，禁止在同一进程上重复多个 perf group。固定流程：

1. 创建 `<output_dir>/round_<RR>/group_<GG>/`；
2. 创建 target.workdir，并以它作为 cwd，使用 `subprocess.Popen` 启动 `[taskset_command, "-c", str(cpu_core), str(binary), str(iterations), str(warmup)]`，stdout/stderr 分别由两个 daemon reader thread 持续读入线程安全 queue，禁止主线程只读一个 pipe 造成另一个 pipe 塞满；
3. 在 target timeout 内读取到 `BCLOG ready`；提前退出或 protocol error 立即失败；
4. 启动 `[perf_command, "stat", "-e", comma_events, "-p", pid]`，perf stderr 单独采集；
5. 在 `collector_start_grace_seconds` 内每 10ms 检查 collector 是否提前退出；若提前退出则失败，grace 完成后向 benchmark PID 发送 SIGUSR1；
6. 等待 benchmark completed/exit；
7. benchmark timeout 时先 SIGTERM，2 秒未退出再 SIGKILL；
8. 等待 perf 退出；
9. 写 group framing、benchmark stdout/stderr 和 perf stderr；
10. 任一 group 失败则整个单 benchmark run 抛 RunError，不用缺失 group 拼接部分成功结果。

CPU 绑定通过 taskset argv list 完成，不使用 shell 或 `preexec_fn`。Local target 非 Linux 时 validation 直接失败。

iterations/warmup 的实际值优先取 `RunOptions` 的非 None 值，否则取 `BenchmarkSpec.execution`。runner 在 ready 之前启动 timeout 计时；总 timeout 优先取 `RunOptions.timeout_seconds`，否则取 target profile。reader thread 在进程退出后必须 join，并把未消费 queue 全部排空后再写 combined log。

### 13.6 HdcPerfRunner 执行顺序

HDC 直连使用与 offline bundle 相同的目标机 `run_case.sh` 模板：

1. remote dir 为 `<remote_workdir>/<run_id>`；
2. ensure dir；
3. 上传 binary、run_case.sh 和单 case manifest.tsv；
4. chmod binary/script；
5. 在 remote dir 执行 script；
6. script 按 round/group 启动 binary，等待 ready，启动 perf/hiperf attach，发送 SIGUSR1；
7. script 把全部 framing、BCLOG 和 collector 输出写到 `combined.log`；
8. HDC runner 下载 combined.log 到 RawRunArtifact.run_dir；
9. remote exit 非 0、下载失败或缺少 completed record 均抛 RunError；
10. 默认保留 remote dir用于排障，不在成功后自动删除。

`collector_kind=PERF` 和 `HIPERF` 的命令差异集中在目标脚本生成函数，不在 workflow 分支。

```python
def render_target_run_script(profile: HdcTargetProfile) -> str
```

返回 POSIX sh 文本；只由 HDC runner 和 FilesystemOfflineBundlePackager 调用，确保两种模式使用相同的 collector command、taskset、checksum、timeout、grace 和 framing。renderer 只把 loader 已验证的可执行名/数值写入脚本，动态 case 值一律来自 manifest.tsv 并在 shell 中双引号引用。

collector argv 固定：PERF 为 `<collector_command> stat -e <comma_events> -p <pid>`；HIPERF 为 `<collector_command> stat -e <comma_events> -p <pid>`。两者第一版 argv 相同、输出 grammar 可不同；parser 按第 14.2 节自动识别，workflow 禁止判断 kind。

脚本的 `run_group` 固定实现：启动 `taskset -c <core> <binary> <iterations> <warmup>` 并保存真实 PID；另起 watchdog（sleep timeout、TERM、再 sleep 2、KILL）；每 0.01s 用 `grep -q '"type":"ready"'` 检查 benchmark stderr，同时用 `kill -0` 检查提前退出；ready 后启动 collector，等待 profile grace 且确认 collector 未退出，向 benchmark PID `kill -USR1`；wait benchmark 和 collector，终止 watchdog；最后按第 13.7 节稳定顺序组装 stream。不得用 `timeout command` 包住 benchmark，因为那会让 attach/signal 指向 wrapper PID；timeout_command 只用于限制 collector/helper 命令。

### 13.7 Combined log framing

每个 group 前后写：

```text
BCPERF {"schema_version":1,"type":"group_start","round":1,"group":1,"events":["..."]}
...benchmark BCLOG and collector output...
BCPERF {"schema_version":1,"type":"group_end","round":1,"group":1,"benchmark_exit":0,"collector_exit":0}
```

round/group 从 1 开始。Parser 只以 BCPERF JSON 分组，不以易冲突的自然语言 marker split。group_start/group_end 不匹配、重复或次序错误时抛 LogProtocolError。

每个 group 内的写入顺序固定为：`group_start`、完整 benchmark stdout、完整 benchmark stderr、完整 collector stdout、完整 collector stderr、`group_end`。各 stream 在采集期间独立 drain，进程结束后才按该顺序串行落盘，因此 combined log 不依赖操作系统 pipe 的偶然交错顺序。非 `BCLOG`/`BCPERF` 行允许存在；protocol parser 忽略它们，perf parser 只从中匹配 expected event。

### 13.8 Parser

```python
class RunLogParser(Protocol):
    def parse(
        self,
        raw_run: RawRunArtifact,
        metrics: MetricProfile,
    ) -> ParsedRun: ...
```

parser 中间类型定义在 `benchcomposer/domain/results.py`，字段不可留给实现者自行设计：

```python
ProtocolScalar = str | int | float | bool | None


@dataclass(frozen=True, slots=True)
class ProtocolRecord:
    schema_version: int
    record_type: str
    benchmark_id: str
    line_number: int
    fields: Mapping[str, ProtocolScalar]


@dataclass(frozen=True, slots=True)
class ParsedEventGroup:
    round_index: int
    group_index: int
    expected_events: tuple[str, ...]
    raw_counts: Mapping[str, int | None]
    runtime_records: tuple[ProtocolRecord, ...]
    benchmark_exit_code: int
    collector_exit_code: int


@dataclass(frozen=True, slots=True)
class ParsedRound:
    round_index: int
    groups: tuple[ParsedEventGroup, ...]
    normalized_raw_counts: Mapping[str, int | None]
    completed_iterations: int
    bench_seconds: float


@dataclass(frozen=True, slots=True)
class ParsedRun:
    run_id: str
    benchmark_id: str
    rounds: tuple[ParsedRound, ...]
```

`RunLogParser.parse()` 完成 BCPERF 分组、BCLOG validation、perf group 解析、alias canonicalization 和同一 round 内 reference normalization；它不做跨 round median，也不计算 derived metrics。任一 group 不完整时直接抛异常，因此 ParsedRun 不含模糊的 `errors` 字段。

每 group 必须恰好包含 ready、started 和 completed 各一条，顺序严格递增，允许 memory_region 多条但只能出现在 ready 之前；出现 error record、benchmark/collector 非零、benchmark_id 不一致均失败。同一 round 的所有 group 必须具有相同 requested/warmup/completed iterations；同一次 ParsedRun 的所有 round 也必须相同，否则抛 `LogProtocolError`。`bench_seconds` 取该 round 第一 group 的 completed 值，仅用于诊断，不参与 event normalization。

## 14. Perf、协议与指标

### 14.1 Protocol parser

```python
def parse_protocol_records(text: str) -> tuple[ProtocolRecord, ...]
```

只解析以 `BCLOG ` 开头的行。`type` 从 JSON 移入 `ProtocolRecord.record_type`，其余 key（包含 schema_version/type/benchmark_id 之外）进入 fields。JSON 解析失败、schema_version 非 1、缺少 type/benchmark_id、value 不是 JSON scalar 时抛 `LogProtocolError`。非 BCLOG 行原样留给 perf parser。

### 14.2 Perf parser

```python
def parse_perf_stat_group(
    text: str,
    expected_events: tuple[str, ...],
) -> Mapping[str, int | None]


def canonicalize_events(
    raw: Mapping[str, int | None],
    profile: MetricProfile,
) -> Mapping[str, int | None]


def normalize_event_group(
    group: Mapping[str, int | None],
    *,
    reference_event: str,
    reference_value: int,
) -> Mapping[str, int | None]
```

`parse_perf_stat_group()` 对每一行依次尝试 `value event`、`value;;event`、`event value` 三种固定 grammar；只有 event 精确匹配 expected event/alias 时才接受。千位逗号/空格先移除，`<not counted>`、`<not supported>`、`not counted`、`not supported` 映射为 None。一个 expected event 出现两次、出现非整数/负数或完全缺行均抛 `MetricError`；明确 not-counted 行不算缺行。

多 event group：每 round 的第一组 reference count 为基准，其他组每个非 None count 按 `Decimal(count)*Decimal(reference_value)/Decimal(current_reference)` 缩放，再用 `quantize(Decimal("1"), ROUND_HALF_UP)` 转 int并合并。reference 缺失、None 或 0 直接抛 `MetricError`。同一 canonical event 除 reference 外只能由一个 group 提供；重复冲突时失败，禁止选择最后一个值。

### 14.3 Round aggregation

```python
def aggregate_rounds(
    rounds: tuple[Mapping[str, int | None], ...],
    canonical_events: tuple[str, ...],
) -> Mapping[str, int | None]
```

每 event 忽略 None 后排序；无值为 None；奇数取中值；偶数直接用 `Decimal(a+b)/Decimal(2)` 后 `quantize(Decimal("1"), rounding=ROUND_HALF_UP)`，禁止先转 float 或依赖 Python bankers rounding。

### 14.4 Derived metrics

文件：`benchcomposer/domain/metrics.py`

```python
def calculate_derived_metrics(
    raw_counts: Mapping[str, int | None],
) -> Mapping[str, float | None]
```

第一版 canonical raw event 顺序固定如下；`MetricProfile.canonical_events` 可以取它的非空子序列，但不得引入未注册事件：

```python
CANONICAL_RAW_EVENTS = (
    "cpu-cycles:u", "instructions:u", "br_retired:u", "br_mis_pred:u",
    "l1i_cache:u", "l1i_cache_refill:u", "l1i_tlb:u", "l1i_tlb_refill:u",
    "l2i_cache:u", "l2i_cache_refill:u", "l2i_tlb:u", "l2i_tlb_refill:u",
    "l1d_cache:u", "l1d_cache_refill:u", "l1d_tlb:u", "l1d_tlb_refill:u",
    "l2d_cache:u", "l2d_cache_refill:u", "l2d_tlb:u", "l2d_tlb_refill:u",
    "ll_cache:u", "ll_cache_miss:u",
)
```

derived 输出顺序固定为：

```python
DERIVED_METRIC_ORDER = (
    "ipc",
    "br_miss_rate",
    "l1i_miss_rate", "l1i_tlb_miss_rate", "l2i_miss_rate", "l2i_tlb_miss_rate",
    "l1d_miss_rate", "l1d_tlb_miss_rate", "l2d_miss_rate", "l2d_tlb_miss_rate",
    "ll_miss_rate",
    "br_retired_mpki", "br_mis_pred_mpki",
    "l1i_cache_mpki", "l1i_cache_refill_mpki", "l1i_tlb_mpki", "l1i_tlb_refill_mpki",
    "l2i_cache_mpki", "l2i_cache_refill_mpki", "l2i_tlb_mpki", "l2i_tlb_refill_mpki",
    "l1d_cache_mpki", "l1d_cache_refill_mpki", "l1d_tlb_mpki", "l1d_tlb_refill_mpki",
    "l2d_cache_mpki", "l2d_cache_refill_mpki", "l2d_tlb_mpki", "l2d_tlb_refill_mpki",
    "ll_cache_mpki", "ll_cache_miss_mpki",
)
```

公式固定：`ipc=instructions/cpu-cycles`；`br_miss_rate=br_mis_pred/br_retired`；每个 cache/TLB miss rate 为对应 refill/access；`ll_miss_rate=ll_cache_miss/ll_cache`；任一 `<event>_mpki=<event>:u/instructions:u*1000`。分子或分母缺失、分母 0 返回 None，不抛异常。旧代码中仅供目标反推的 access proxy 不属于运行结果 derived schema，具体规则在第 17.1 节单独定义。

## 15. Build、Execution 与 Facade 调用链

### 15.1 BuildService

文件：`application/build.py`

```python
class BuildService:
    def __init__(
        self,
        program_builder: CProgramBuilder,
        compiler: Compiler,
    ) -> None: ...

    def generate_source(self, request: BuildRequest) -> SourceArtifact: ...
    def build(self, request: BuildRequest, profile: ToolchainProfile) -> BuildResult: ...
```

`generate_source()` 调用 `CProgramBuilder.build()`，然后调用 `write_source_artifact(program, request.output_dir / "source")`。`build()` 再调用 compiler，把 binary 和 `build.json` 写入 `request.output_dir / "build"`，最后构造 `BuildResult`。缓存命中条件：source sha、完整 compile command、binary 文件实算 sha 与 `build.json` 全部一致；`force_rebuild=True` 跳过缓存。缓存损坏视为 miss 并覆盖对应 build artifact，不读取旧 schema。

### 15.2 ExecutionService

```python
class ExecutionService:
    def __init__(
        self,
        build_service: BuildService,
        local_runner: BenchmarkRunner,
        hdc_runner: BenchmarkRunner,
        parser: RunLogParser,
    ) -> None: ...

    def run(
        self,
        request: RunRequest,
        *,
        workflow_id: str,
        toolchain: ToolchainProfile,
        target: TargetProfile,
        metrics: MetricProfile,
    ) -> BenchmarkRunResult: ...

    def assemble_result(
        self,
        *,
        benchmark: BenchmarkSpec,
        binary: BinaryArtifact,
        raw_run: RawRunArtifact,
        metrics: MetricProfile,
        workflow_id: str,
        requested_iterations: int,
        warmup_iterations: int,
    ) -> BenchmarkRunResult: ...
```

固定调用链：先把 `workflow_root=request.output_dir.resolve()`，再构造 `BuildRequest(benchmark=request.benchmark, toolchain_profile_id=request.toolchain_profile_id, output_dir=workflow_root / "benchmarks" / request.benchmark.benchmark_id, force_rebuild=request.force_rebuild)` -> `BuildService.build()` -> 选择 runner -> raw run -> parse -> aggregate -> derived -> 构造 `BenchmarkRunResult(reports=None)`。runner 收到的 output_dir 固定为 `workflow_root / "runs"`，并自行创建 `<run_id>` 子目录。ExecutionService 不写 request/result JSON、不渲染报告；它使用 `BuildResult.binary` 交给 runner。

`run()` 在 runner 返回后只调用 `assemble_result()`；后者固定完成 parse、`aggregate_rounds(tuple(round.normalized_raw_counts ...))`、derived、RuntimeSummary 和 result 构造，并把显式 workflow_id 写入结果。Offline import 也只能复用该方法，禁止复制第二套 parser/aggregation 逻辑。

文件：`benchcomposer/application/workflows/run.py`

```python
class BenchmarkRunWorkflow:
    def __init__(
        self,
        execution: ExecutionService,
        reports: ReportWriter,
    ) -> None: ...

    def run(
        self,
        request: RunRequest,
        *,
        toolchain: ToolchainProfile,
        target: TargetProfile,
        metrics: MetricProfile,
    ) -> BenchmarkRunResult: ...
```

`BenchmarkRunWorkflow.run()` 先按第 18.3 节生成 workflow_id，令 `workflow_root=request.output_dir.resolve()/workflow_id`，再用 `dataclasses.replace(request, output_dir=workflow_root)` 调用 `ExecutionService.run(..., workflow_id=workflow_id)`；成功后调用 `reports.render_run(result, workflow_root / "results")`，再用 `dataclasses.replace(result, reports=artifacts)` 返回。只有该 workflow 负责单次运行报告。

### 15.3 Public Facade

文件：`benchcomposer/api.py`

```python
def create_application(settings: AppSettings) -> Application

# benchcomposer/bootstrap.py
def build_application(settings: AppSettings) -> Application


class Application:
    def __init__(
        self,
        *,
        settings: AppSettings,
        build_service: BuildService,
        run_workflow: BenchmarkRunWorkflow,
        library_workflow: ModuleLibraryWorkflow,
        offline_prepare: OfflineBundleService,
        offline_import: OfflineImportWorkflow,
        fitting_workflow: FittingWorkflow,
        validation_workflow: ValidationWorkflow,
        linearity_workflow: LinearityWorkflow,
        analysis_workflow: AnalysisWorkflow,
        json_store: JsonDocumentStore,
    ) -> None: ...

    def build(self, request: BuildRequest) -> BuildResult: ...
    def run(self, request: RunRequest) -> BenchmarkRunResult: ...
    def run_library(self, request: LibraryRunRequest) -> LibraryRunResult: ...
    def prepare_offline_library(self, request: OfflinePrepareRequest) -> OfflinePrepareResult: ...
    def import_offline_library(self, request: OfflineImportRequest) -> LibraryRunResult: ...
    def fit(self, request: FitRequest) -> FitResult: ...
    def validate(self, request: ValidationRequest) -> ValidationResult: ...
    def run_linearity(self, request: LinearityRequest) -> LinearityResult: ...
    def analyze_library(self, request: AnalysisRequest) -> AnalysisResult: ...
    def load_candidate_library(self, path: Path) -> CandidateLibrary: ...
    def load_fit_result(self, path: Path) -> FitResult: ...
```

`create_application` 只能调用 `bootstrap.build_application(settings)`；bootstrap 创建 registry、builder、compiler、runner、parser、solver、stores、reporters 和 workflows 一次。`Application.run()` 必须调用 `BenchmarkRunWorkflow`，不能直接调用 ExecutionService。

Facade 每个 workflow 方法只做 profile id 查找、request validation、调用对应 workflow。两个 load 方法只调用 JSON decoder 并执行 schema/domain validation，不构建 workflow，也不得兼容旧 JSON。

## 16. Library、Offline、Linearity 与 Analysis

### 16.1 Suite models

文件：`benchcomposer/suites/definitions.py`、`benchcomposer/suites/expansion.py`

```python
@dataclass(frozen=True, slots=True)
class DataAttachment:
    data: PointerChainSpec
    fusion: InlineFusionSpec


@dataclass(frozen=True, slots=True)
class ModuleSweep:
    template_id: str
    instructions: tuple[InstructionSpec, ...]
    attachments: tuple[DataAttachment, ...] = ()


@dataclass(frozen=True, slots=True)
class SuiteDefinition:
    suite_id: str
    sweeps: tuple[ModuleSweep, ...]


@dataclass(frozen=True, slots=True)
class BenchmarkDefaults:
    memory: MemorySpec
    execution: ExecutionSpec
    seed: int


@dataclass(frozen=True, slots=True)
class BenchmarkCase:
    case_id: str
    artifact_key: str
    benchmark: BenchmarkSpec
    tags: tuple[str, ...] = ()
```

`BenchmarkDefaults` 定义在 `benchcomposer/domain/requests.py`，Library、Offline、Linearity 和 Validation 共用，不得在各 workflow 重复声明。

Suite 是“本次要运行的参数集合”，不是预先构造的数千个 BenchmarkSpec。每个 `ModuleSweep` 的 `instructions` 按 tuple 顺序处理：`attachments` 为空时，每个 instruction 产生一个 instruction-only case；非空时，对每个 instruction 按 attachments 顺序做笛卡尔积。`DataAttachment` 保证 Data 与 Fusion 成对出现，因此不存在纯 Data case。

必须实现以下纯函数：

```python
def validate_suite(suite: SuiteDefinition) -> None: ...

def count_suite_cases(suite: SuiteDefinition) -> int: ...

def iter_suite_cases(
    suite: SuiteDefinition,
    *,
    defaults: BenchmarkDefaults,
) -> Iterator[BenchmarkCase]: ...
```

`count_suite_cases()` 精确返回 `sum(len(s.instructions) * max(1, len(s.attachments)) for s in suite.sweeps)`，只用于进度和资源估算；不得对结果断言某个仓库级常数。`iter_suite_cases()` 必须惰性 yield，不能先创建全量 BenchmarkSpec tuple。固定展开顺序为 `sweeps -> instructions -> attachments`；instruction-only sweep 的隐式单项 attachment 只在算法中表示，不构造 `DataAttachment(None, None)`。

每次展开执行：

1. 从 sweep template_id、当前 instruction 和可选 attachment 构造 `ModuleBlueprint`；
2. `case_id = encode_case_id(blueprint)`；
3. `artifact_key = case_artifact_key(case_id)`；
4. 通过 `instantiate_blueprint(blueprint, instance_id="m0", repeat_count=1)` 构造唯一 module；
5. benchmark_id 固定为 `bench_` 加 `sha256(case_id.encode("ascii")).hexdigest()[:24]`；
6. 使用 `defaults.memory/execution/seed` 构造并验证 BenchmarkSpec；
7. yield BenchmarkCase。

Suite validation：suite_id 合法，sweeps 非空；每个 instructions 非空；同一 sweep 内 instruction 不得重复，attachment 不得重复；所有 spec 均通过 domain validation；惰性展开得到的 case_id/artifact_key/benchmark_id 各自唯一。不同 sweep 可以使用相同 template_id，以表达不规则参数子空间，但如果产生相同 case_id 必须报 `SuiteValidationError`，不得静默去重。

第一版不提供 `create_default_*` 或隐藏参数常量。调用者直接用 `ModuleSweep`/`DataAttachment` 构造 SuiteDefinition；项目 README 中分别给出七类实验意图的 Python 构造示例，但示例不是运行时默认值。未来 CLI 只能把外部输入解析成同一 SuiteDefinition，再调用 Facade。case 总数随输入参数变化。旧 `MODULE_LIBRARY_SUITE`、数组 index 型 label 和按 label 查固定全集的 `case_lookup` 全部删除。

### 16.2 Library request

文件：`benchcomposer/application/workflows/library.py`

```python
@dataclass(frozen=True, slots=True)
class LibraryRunRequest:
    suite: SuiteDefinition
    defaults: BenchmarkDefaults
    toolchain_profile_id: str
    target_profile_id: str
    metric_profile_id: str
    output_dir: Path
    options: RunOptions
    jobs: int = 1
    cpu_cores: tuple[int, ...] = (0,)
    continue_on_error: bool = True
```

Library workflow 为每 case 创建独立 artifact dir；并发 worker 不共享可变 knobs。cpu core 按 case index round-robin。结果顺序最终按 suite 原始 case 顺序，不按完成顺序。

Validation：`validate_suite()` 成功；defaults 通过 Memory/Execution/seed validation；惰性展开的 case_id、artifact_key、benchmark_id 各自唯一，且每个 case 的 `encode_case_id(blueprint_from_module(benchmark.modules[0])) == case_id`；jobs `>=1` 且 `<=len(cpu_cores)`；cpu_cores 非空、每项非负且无重复。jobs=1 仍按同一 worker 函数运行。BuildService、runner、parser 必须无 per-run 可变实例字段，所有状态放局部变量，才能被线程池并发调用。

Library/Offline 的 `options.cpu_core` 被明确忽略，每个子 RunRequest 都用 round-robin 得到的 core 通过 `dataclasses.replace(options, cpu_core=assigned_core)` 覆盖；单 RunRequest 才直接使用 options.cpu_core。

文件：`benchcomposer/application/workflows/library.py`

```python
class ModuleLibraryWorkflow:
    def __init__(
        self,
        execution: ExecutionService,
        reports: ReportWriter,
    ) -> None: ...

    def run(
        self,
        request: LibraryRunRequest,
        *,
        toolchain: ToolchainProfile,
        target: TargetProfile,
        metrics: MetricProfile,
    ) -> LibraryRunResult: ...
```

`run()` 先创建第 18.3 节 library workflow_root，再调用 `iter_suite_cases(request.suite, defaults=request.defaults)`；每个 case 的 RunRequest.output_dir 固定为 `<workflow_root>/cases/<artifact_key>`，调用 ExecutionService 时传同一个 library workflow_id；BuildRequest 只能由 ExecutionService 内部构造。workflow 把成功的单模块 case 转成 CandidateRecord，失败转换成 LibraryItemResult。`continue_on_error=False` 时首个失败立即抛 WorkflowError；为 True 时继续并在最终 result 中记录。并发实现允许维持最多 `jobs` 个 future，但不得把整个 suite 先物化；返回 items 按展开 index 排序。

### 16.3 Candidate library

下列类型定义在 `benchcomposer/domain/results.py`，不是 `suites` 或 `fitting` 私有类型；Library、Fitting 和 Analysis 共享它们。

```python
@dataclass(frozen=True, slots=True)
class CandidateRecord:
    candidate_id: str
    module: ModuleInstance
    benchmark_id: str
    observed_raw_counts: MetricVector
    completed_iterations: int


@dataclass(frozen=True, slots=True)
class CandidateLibrary:
    schema_version: int
    suite_id: str
    canonical_events: tuple[str, ...]
    candidates: tuple[CandidateRecord, ...]
```

规则：

- 单候选 benchmark 必须只有一个 ModuleInstance，否则不得进入拟合库；
- `observed_raw_counts` 是聚合 rounds 后、尚未除以 completed iterations 的真机计数；
- `completed_iterations >= 1`；
- fusion load 数只从 `module.fusion` 推导，CandidateRecord 禁止冗余保存同一事实；
- derived metrics 也不重复保存，使用时一律由 observed_raw_counts 调用 calculate_derived_metrics；
- `candidate_id` 精确等于 `encode_case_id(blueprint_from_module(module))`，也就是 suite case_id；它是可逆描述符而非公共短 ID，必须唯一；
- decoder 读取 candidate library JSON 时必须同时解码 candidate_id，并逐字段校验解码得到的 blueprint 与 JSON 中结构化 module 的 blueprint 完全相等；不一致视为损坏，禁止任选一方覆盖另一方；
- CandidateLibrary 可以为空以表示全 suite 失败，但 `solve_fit` 必须拒绝空库。

### 16.4 Offline

两个 request 定义在 `benchcomposer/application/workflows/offline.py`。

```python
@dataclass(frozen=True, slots=True)
class OfflinePrepareRequest:
    suite: SuiteDefinition
    defaults: BenchmarkDefaults
    toolchain_profile_id: str
    target_profile_id: str
    metric_profile_id: str
    output_dir: Path
    options: RunOptions
    cpu_cores: tuple[int, ...]
    jobs: int = 1


@dataclass(frozen=True, slots=True)
class OfflineImportRequest:
    bundle_dir: Path
    output_dir: Path
```

Offline prepare 的 jobs/cpu_cores 使用与 LibraryRunRequest 相同的非空、唯一、范围和 jobs<=core count validation；jobs 只控制 host 生成/编译并发，target run.sh 的 worker 数固定等于 cpu_cores 数。

`target_profile_id` 必须解析为 HdcTargetProfile；prepare 不连接设备，只复用其 collector/taskset/checksum/grace/timeout 参数生成目标机脚本。`prepare_offline_library` 写：manifest.json、manifest.tsv、run.sh、settings.snapshot.json、bin/、src/、logs/。manifest JSON 是事实来源；TSV 只供 shell runner 消费，列固定为 artifact_key、case_id、binary、log、checksum_file、iterations、warmup、rounds、cpu_core、timeout_seconds。shell 的目录/文件定位只使用 artifact_key；case_id 仅透传到日志元数据。timeout 使用 RunOptions override，否则 target profile 值。

manifest.json 顶层固定字段：schema_version=1、bundle_id、suite_id、metric_profile（完整 MetricProfile）、run_options、target_script_profile（仅 collector_kind/collector_command/taskset_command/checksum_command/timeout_command/collector_start_grace_seconds/timeout_seconds）、cases。每个 case 固定字段：artifact_key、case_id、benchmark（完整 BenchmarkSpec）、toolchain_profile_id、compile_command、binary_relpath、binary_sha256、source_relpath、source_sha256、metadata_relpath、log_relpath、checksum_relpath、cpu_core。reader 必须验证 artifact_key 哈希、case_id 反解结果和 benchmark 唯一 module 一致。所有 relpath 必须是 bundle_dir 内无 `..` 的 POSIX 相对路径；reader resolve 后再次检查仍位于 bundle_dir。未知/缺失字段拒绝整个 manifest。

Importer 必须校验 manifest schema、binary checksum、case 唯一性和每个预期 log。缺失 log 产生 FAILED item，不终止其他 case。

`run.sh` 只使用 POSIX sh 加 profile 中三个可执行名。每个 case 调用与 HDC direct 相同的 `run_case` 函数，完整 combined log 先写 `<log>.tmp`，成功/失败都 mv 为 `<log>`，随后执行 `<checksum_command> <log> > <checksum_file>.tmp` 再 mv。checksum 文件必须是标准 `<64位小写hex><两个空格><log basename>\n`；reader 自己重算 SHA-256 并与其比较。checksum 缺失/格式错/不一致只使对应 case FAILED。run.sh 最终在任一 case 失败时返回 1，但继续执行剩余 case；import 不以 run.sh 总 exit 判断单 case状态。

文件：`benchcomposer/application/workflows/offline.py`

```python
class OfflineBundleService:
    def __init__(
        self,
        build_service: BuildService,
        packager: OfflineBundlePackager,
    ) -> None: ...

    def prepare(
        self,
        request: OfflinePrepareRequest,
        *,
        toolchain: ToolchainProfile,
        target: HdcTargetProfile,
        metrics: MetricProfile,
    ) -> OfflinePrepareResult: ...


class OfflineImportWorkflow:
    def __init__(
        self,
        reader: OfflineBundleReader,
        execution: ExecutionService,
        reports: ReportWriter,
    ) -> None: ...

    def run(
        self,
        request: OfflineImportRequest,
    ) -> LibraryRunResult: ...
```

`OfflineBundleService.prepare()` 先创建第 18.3 节 workflow_root，惰性展开 suite，并在 `<workflow_root>/builds/<artifact_key>` 按展开顺序为每个 case 调用 BuildService；任一 build 失败则整个 prepare 失败，不生成不完整 bundle。cpu core 按 case index 对 `cpu_cores` round-robin，随后把 OfflinePackCase tuple、metrics 和 target 交给 packager，output_dir 固定为 `<workflow_root>/bundle`。packager 的实现是 `infrastructure/offline/bundle.py::FilesystemOfflineBundlePackager`。

`OfflineImportWorkflow.run()` 调用 `infrastructure/offline/importer.py::FilesystemOfflineBundleReader` 校验/读取 bundle。每个成功 raw case 调用 `ExecutionService.assemble_result()`；reader 产生的 ErrorInfo 直接变为 FAILED item；成功单模块 case 转 CandidateRecord。完成后调用 `reports.render_library` 并填入 reports。

Facade 的 `prepare_offline_library` 只调用 `OfflineBundleService.prepare()`；`import_offline_library` 只调用 `OfflineImportWorkflow.run()`。具体 filesystem reader/packager 只在 bootstrap 出现。

### 16.5 Linearity

CombinationCase、LinearityRequest 定义在 `benchcomposer/application/workflows/linearity.py`；BenchmarkDefaults 复用 `benchcomposer.domain.requests`。

```python
@dataclass(frozen=True, slots=True)
class CombinationCase:
    combination_id: str
    modules: tuple[ModuleInstance, ...]
    reorderings: tuple[tuple[int, ...], ...] = ()


@dataclass(frozen=True, slots=True)
class LinearityRequest:
    cases: tuple[CombinationCase, ...]
    defaults: BenchmarkDefaults
    toolchain_profile_id: str
    target_profile_id: str
    metric_profile_id: str
    output_dir: Path
    options: RunOptions
```

计算规则：所有 single/combined run 必须具有相同 `RuntimeSummary.completed_iterations`，否则该 case 失败；逐 canonical event 将单模块 raw counts 相加得到 expected raw，任一 single 值为 None 则 expected 为 None；再调用 `calculate_derived_metrics(expected_raw)`；每个 combined order 分别比较 raw 与 derived metric，relative error 为 `(observed-expected)/expected`，expected 为 0 或任一值为 None 时返回 None。

reorderings 中每个 tuple 必须是 `range(len(modules))` 的完整排列，不得包含原始顺序或彼此重复；空 reorderings 表示只运行原始顺序。`combined_results` 顺序固定为原始顺序 `tuple(range(len(modules)))`，然后按 request 中 reorderings 顺序。每个 combined result 自带其 comparisons，禁止把多种 order 共用一组 observed 值。

CombinationCase.modules 至少 2 个且 instance_id 全局唯一。workflow 构造 benchmark_id 时统一使用 `lin_` 加 `sha256(f"{combination_id}:{role}:{order}".encode("ascii")).hexdigest()[:20]`；single 的 role=`single`、order 为单个原始 index，combined 的 role=`combined`、order 为逗号连接的完整排列。所有 benchmark 使用 request.defaults 的 memory/execution/seed，module 内容不改写。

文件：`benchcomposer/application/workflows/linearity.py`

```python
class LinearityWorkflow:
    def __init__(self, execution: ExecutionService, reports: ReportWriter) -> None: ...

    def run(
        self,
        request: LinearityRequest,
        *,
        toolchain: ToolchainProfile,
        target: TargetProfile,
        metrics: MetricProfile,
    ) -> LinearityResult: ...
```

Linearity 第一版是 fail-fast：任一 single/combined build、run 或 comparison 失败即抛 WorkflowError，不返回部分 LinearityResult。批量容错只属于 ModuleLibrary/Offline import。

### 16.6 Analysis

AnalysisRequest 定义在 `benchcomposer/application/workflows/analysis.py`。

```python
@dataclass(frozen=True, slots=True)
class AnalysisRequest:
    library: CandidateLibrary
    target: FitTarget | None
    fit_config: FitConfig | None
    output_dir: Path
    cosine_threshold: float = 0.995
```

`target` 与 `fit_config` 必须同时为 None 或同时非 None。Analysis 不得改写 CandidateLibrary。纯计算规则固定：

1. analysis dimensions 是 `library.canonical_events` 中除 `instructions:u` 外、且所有 candidate 都有非 None 值的 event，保持原顺序；为空时失败；
2. 每 candidate/event 的 `per_instruction = observed_raw_count / observed_instructions`，其中 observed instructions 必须大于 0；
3. cosine cluster 只在相同 template_id 内进行：以 pairwise cosine `>=threshold` 建无向图，取 connected components；全零向量只与完全相同的全零向量相连；
4. component 顺序按其中最小 candidate 原始 index；cluster_id 从 0 递增；representative 是到 component 内其他点 cosine distance 总和最小者，tie 取原始 index 最小；
5. FamilyMetricSummary 对每 template/metric 取 candidate_count、min、`statistics.median`、max；family 顺序按 candidates 首次出现，metric 顺序按 dimensions；
6. DimensionCoverage 对全 library 取同样统计；有 target 时先调用 `build_target_raw_counts(target, fit_config)`，再除以 target instructions 得 target_per_instruction，并判断闭区间 `[min,max]`；target vector 不含的 dimension 写 None；
7. TargetResidual 只为 target raw vector 中除 instructions 外的 metric生成，查找 per-instruction 绝对差最小 candidate，tie 取原始 index；relative=`absolute/abs(target)`，target=0 时 None。

文件：`benchcomposer/application/workflows/analysis.py`

```python
class AnalysisWorkflow:
    def __init__(self, reports: ReportWriter) -> None: ...

    def run(self, request: AnalysisRequest) -> AnalysisResult: ...
```

## 17. Fitting 数学核心

### 17.1 类型

FitTarget 定义在 `fitting/target.py`；FitConfig、CandidateCleaningConfig、SearchConfig、FittingSettings 定义在 `fitting/config.py`；其余本节数学/result dataclass 定义在 `fitting/models.py`。FitRequest、ValidationRequest 分别定义在 `application/workflows/fitting.py`、`validation.py`。

```python
@dataclass(frozen=True, slots=True)
class FitTarget:
    target_id: str
    total_instructions: int
    metrics: Mapping[str, float]


@dataclass(frozen=True, slots=True)
class CandidateCleaningConfig:
    enabled: bool
    pareto_enabled: bool
    pareto_max_checks_per_family: int
    cluster_enabled: bool
    cosine_similarity_threshold: float
    min_keep_per_family: int


@dataclass(frozen=True, slots=True)
class SearchConfig:
    max_templates: int
    omp_steps: int
    max_nnls_iterations: int
    tolerance: float
    top_k: int
    sparsity_lambda: float
    integer_solver: IntegerSolverKind
    integer_time_limit_seconds: float
    integer_refine_steps: int
    integer_compress_steps: int
    integer_compress_box_slack: float
    integer_compress_mean_slack: float
    secondary_metric_weight: float


@dataclass(frozen=True, slots=True)
class FitConfig:
    raw_vector_metrics: tuple[str, ...] | None
    primary_metrics: tuple[str, ...] | None
    secondary_metrics: tuple[str, ...] | None
    primary_count_mpki_threshold: float
    count_scale_mpki_threshold: float
    metric_weights: Mapping[str, float]
    cleaning: CandidateCleaningConfig
    search: SearchConfig


@dataclass(frozen=True, slots=True)
class MetricPartition:
    primary: tuple[str, ...]
    secondary: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class FitCandidate:
    candidate_id: str
    module: ModuleInstance
    unit_instructions: float
    unit_counts: Mapping[str, float]
    per_instruction: Mapping[str, float]
    repeat_scaled: Mapping[str, bool]

    @property
    def family_key(self) -> str:
        return self.module.template_id

    @property
    def fusion_loads_per_unit(self) -> int:
        return 0 if self.module.fusion is None else self.module.fusion.loads_per_unit


@dataclass(frozen=True, slots=True)
class CleaningStats:
    input_count: int
    valid_count: int
    output_count: int
    dominated_removed: int
    clustered_removed: int
    by_family_before: Mapping[str, int]
    by_family_after: Mapping[str, int]


@dataclass(frozen=True, slots=True)
class CleaningResult:
    candidates: tuple[FitCandidate, ...]
    original_indices: tuple[int, ...]
    stats: CleaningStats


@dataclass(frozen=True, slots=True)
class WeightedSystem:
    matrix: np.ndarray
    target: np.ndarray
    weights: np.ndarray
    denominators: np.ndarray


@dataclass(frozen=True, slots=True)
class FitSolution:
    candidate_indices: tuple[int, ...]
    candidates: tuple[FitCandidate, ...]
    coefficients: tuple[float, ...]
    raw_prediction: Mapping[str, float]
    raw_relative_errors: Mapping[str, float]
    raw_box_violations: Mapping[str, float]
    target_metric_prediction: Mapping[str, float | None]
    feasible: bool
    max_box_violation: float
    mean_relative_error: float
    objective: float
    integer_repeats: tuple[int, ...]
    integer_prediction: Mapping[str, float]
    integer_relative_errors: Mapping[str, float]
    integer_box_violations: Mapping[str, float]
    integer_target_metric_prediction: Mapping[str, float | None]
    integer_feasible: bool
    integer_max_box_violation: float


@dataclass(frozen=True, slots=True)
class FitComputationResult:
    target_raw: Mapping[str, float]
    partition: MetricPartition
    cleaning: CleaningStats
    solutions: tuple[FitSolution, ...]


@dataclass(frozen=True, slots=True)
class FitResult:
    schema_version: int
    workflow_id: str
    target: FitTarget
    config: FitConfig
    computation: FitComputationResult
    reports: ReportArtifacts | None = None
```

FitSolution.candidate_indices 必须是原始 CandidateLibrary.candidates 的 0-based index，不是 cleaning 后的局部 index；candidates/coefficients/integer_repeats 三个 tuple 等长且逐项对应。solve_fit 使用 CleaningResult.original_indices 在构造 solution 时完成映射，便于报告和 validation 稳定定位原候选。

`FitTarget.metrics` 是用户目标表达，不限于 raw count：允许 canonical raw event、`*_mpki`、下列 miss rate 以及内部 access proxy；禁止 `ipc`，因为当前 solver 是 raw-count solver。`total_instructions >= 1`；metric value 必须 finite 且 `>=0`；target_id 使用公共 ID 正则。

固定 alias：`branch_miss_mpki`、`br_miss_mpki` -> `br_mis_pred_mpki`；`branch_miss_rate`、`br_mis_pred_rate` -> `br_miss_rate`。alias canonicalize 后重复 key 直接失败，不覆盖。

固定 miss-rate 映射：

```python
MISS_RATE_SPECS = {
    "br_miss_rate": ("br_mis_pred:u", "br_retired:u"),
    "l1i_miss_rate": ("l1i_cache_refill:u", "l1i_cache:u"),
    "l2i_miss_rate": ("l2i_cache_refill:u", "l2i_cache:u"),
    "l1i_tlb_miss_rate": ("l1i_tlb_refill:u", "l1i_tlb:u"),
    "l2i_tlb_miss_rate": ("l2i_tlb_refill:u", "l2i_tlb:u"),
    "l1d_miss_rate": ("l1d_cache_refill:u", "l1d_cache:u"),
    "l2d_miss_rate": ("l2d_cache_refill:u", "l2d_cache:u"),
    "l1d_tlb_miss_rate": ("l1d_tlb_refill:u", "l1d_tlb:u"),
    "l2d_tlb_miss_rate": ("l2d_tlb_refill:u", "l2d_tlb:u"),
    "ll_miss_rate": ("ll_cache_miss:u", "ll_cache:u"),
}

ACCESS_PROXY_SPECS = {
    "l2i_cache_access_proxy_mpki": ("l2i_cache:u", "l2i_cache_refill_mpki", "l2i_miss_rate"),
    "l2i_tlb_access_proxy_mpki": ("l2i_tlb:u", "l2i_tlb_refill_mpki", "l2i_tlb_miss_rate"),
    "l2d_cache_access_proxy_mpki": ("l2d_cache:u", "l2d_cache_refill_mpki", "l2d_miss_rate"),
    "l2d_tlb_access_proxy_mpki": ("l2d_tlb:u", "l2d_tlb_refill_mpki", "l2d_tlb_miss_rate"),
}
```

access proxy 只参与 target evaluation：当 target 同时给出对应 refill MPKI 与 miss rate、但未显式给 proxy 时，按 `refill_mpki / miss_rate` 补出；rate 为 0 时 proxy 为 None。它不加入 `CANONICAL_RAW_EVENTS` 或运行结果 `DERIVED_METRIC_ORDER`。

拟合 auto/all 的默认 raw 顺序固定为 `CANONICAL_RAW_EVENTS` 去掉 `cpu-cycles:u` 后把 `instructions:u` 移到首位；这与当前 raw solver 一致。显式 raw_vector_metrics 才允许加入 cpu-cycles。

文件：`benchcomposer/fitting/config.py`

```python
@dataclass(frozen=True, slots=True)
class FittingSettings:
    config: FitConfig
    targets: Mapping[str, FitTarget]


def load_fitting_settings(path: Path) -> FittingSettings
```

loader 只读一个明确 path，要求 `schema_version=1`，读取本节下方 config 字段以及 `[targets.<target_id>] total_instructions`、`[targets.<target_id>.metrics]`。它 canonicalize alias、构造 MappingProxyType、执行全部 fitting validation 后返回；禁止读取 AppSettings、环境变量或旧 JSON。调用者通过 `settings.targets[id]` 构造 FitRequest；Application 不隐式选择 active target。

`config/fitting.toml` 必须显式给出以下第一版值，solver 内不得再维护默认字典：

```toml
schema_version = 1
primary_count_mpki_threshold = 1.0
count_scale_mpki_threshold = 0.5
raw_vector_metrics = "auto"
primary_metrics = "auto"
secondary_metrics = "auto"

[cleaning]
enabled = true
pareto_enabled = true
pareto_max_checks_per_family = 20000
cluster_enabled = true
cosine_similarity_threshold = 0.995
min_keep_per_family = 8

[search]
max_templates = 100
omp_steps = 100
max_nnls_iterations = 80000
tolerance = 0.01
top_k = 50
sparsity_lambda = 0.0
integer_solver = "auto"
integer_time_limit_seconds = 30.0
integer_refine_steps = 64
integer_compress_steps = 64
integer_compress_box_slack = 0.0001
integer_compress_mean_slack = 0.0001
secondary_metric_weight = 0.05

[metric_weights]

[targets.example_target]
total_instructions = 1000000

[targets.example_target.metrics]
"instructions:u" = 1000000
"br_mis_pred_mpki" = 2.5
```

上面的 `example_target` 只展示 schema，正式仓库配置不得保留它。实现时必须把旧 `fit_config.json` 的 `targets` 中两个真实 target 按 key/value 原样转入 TOML：`fit_total_instructions -> total_instructions`、`target -> metrics`；旧顶层重复的 active target/target 块不迁移，且不再存在 active_target。TOML 的 `"auto"` 由 loader 转成 `None`；显式数组转 tuple；空 `[metric_weights]` 转为空 MappingProxyType。

Config validation：primary/count-scale 两个 MPKI threshold `>=0`；metric weight finite 且 `>0`；cleaning max checks/min keep `>=0`、cosine threshold 在 `[0,1]`；max_templates/omp_steps/max_nnls_iterations/top_k `>=1`；tolerance 在 `(0,1)`；sparsity_lambda `>=0`；integer time limit `>0`；refine/compress steps `>=0`；两个 slack `>=0`；secondary_metric_weight `>0`。metric tuple 中 key 必须属于 CANONICAL_RAW_EVENTS、无重复；primary/secondary 不得重叠。旧 stable_low_mpki_threshold 从未参与数学计算，不进入新配置。

### 17.2 纯数学函数

函数必须保持现有公式，仅改变为 typed input/output：

```python
def build_target_raw_counts(target: FitTarget, config: FitConfig) -> Mapping[str, float]

def prepare_fit_candidates(
    library: CandidateLibrary,
    target_raw: Mapping[str, float],
    config: FitConfig,
) -> tuple[FitCandidate, ...]

def resolve_metric_partition(
    metrics: tuple[str, ...],
    target_raw: Mapping[str, float],
    config: FitConfig,
) -> MetricPartition

def effective_repeat_amount(
    candidate: FitCandidate,
    metric: str,
    amount: float,
) -> float

def clean_candidates(
    candidates: tuple[FitCandidate, ...],
    target_raw: Mapping[str, float],
    partition: MetricPartition,
    config: CandidateCleaningConfig,
) -> CleaningResult

def build_weighted_system(
    candidates: tuple[FitCandidate, ...],
    metrics: tuple[str, ...],
    target_raw: Mapping[str, float],
    partition: MetricPartition,
    config: FitConfig,
) -> WeightedSystem

def weighted_nnls(
    matrix: np.ndarray,
    target: np.ndarray,
    *,
    max_iterations: int,
    warm_start: np.ndarray | None = None,
) -> np.ndarray

def orthogonal_matching_pursuit(
    candidates: tuple[FitCandidate, ...],
    target: FitTarget,
    target_raw: Mapping[str, float],
    partition: MetricPartition,
    config: FitConfig,
) -> tuple[FitSolution, ...]

def solve_integer_repeats(
    candidates: tuple[FitCandidate, ...],
    coefficients: np.ndarray,
    target: FitTarget,
    target_raw: Mapping[str, float],
    metrics: tuple[str, ...],
    config: FitConfig,
) -> np.ndarray

def build_fit_solution(
    candidate_indices: tuple[int, ...],
    candidates: tuple[FitCandidate, ...],
    coefficients: np.ndarray,
    integer_repeats: np.ndarray,
    target: FitTarget,
    target_raw: Mapping[str, float],
    partition: MetricPartition,
    config: FitConfig,
) -> FitSolution

def solve_fit(
    library: CandidateLibrary,
    target: FitTarget,
    config: FitConfig,
) -> FitComputationResult
```

调用链固定：`FittingWorkflow.run -> solve_fit -> target raw -> prepare candidates -> partition -> clean -> OMP/NNLS -> integer -> build solution -> sort -> top_k`。

`build_target_raw_counts()` 的算法固定：

1. 先 canonicalize `target.metrics`；若显式给 `instructions:u`，它必须与 `float(total_instructions)` 以 `rel_tol=1e-12, abs_tol=0.0` 一致，否则抛 FitError；未给则使用 total_instructions；
2. 按 `CANONICAL_RAW_EVENTS` 顺序复制显式 raw value；
3. 对允许的 `<name>_mpki`，计算对应 `<name>:u = mpki * instructions / 1000`；若 raw 已显式存在，只做相同容差的一致性检查，不覆盖；
4. 对 MISS_RATE_SPECS 反复迭代：给定 denominator 时补 `numerator=denominator*rate`；给定 numerator 且 `rate>0` 时补 `denominator=numerator/rate`；两者都存在时检查比例一致；rate 必须在 `[0,1]`；rate=0 且 numerator 非 0 为冲突；
5. `raw_vector_metrics=None` 表示从上一节拟合默认 raw 顺序中选择已成功得到的 key；TOML `"all"` 在 loader 中直接展开为完整拟合默认 raw tuple；显式 tuple保持用户顺序但必须包含 instructions、不得重复；
6. 最终 vector 任一 metric 无法推导则抛 FitError，不用 0 填充。

target 的 derived/access-proxy metrics 仅用于 solution evaluation 和报告，不直接进入 weighted raw matrix。对同一底层 raw counter 给出多种表达时必须一致，禁止依赖 TOML key 顺序决定覆盖结果。

`prepare_fit_candidates` 必须把 CandidateRecord 的每个 observed raw count 除以 completed_iterations 得 unit_counts；`unit_instructions=unit_counts["instructions:u"]` 且必须大于 0；`per_instruction[metric]=unit_counts[metric]/unit_instructions`。根据 target 与 `count_scale_mpki_threshold` 生成 repeat_scaled：instructions 永远 True，其他 metric 的 target MPKI `>=threshold` 为 True，否则 False。

为保持当前清洗语义，candidate 的 instructions 为 None/非 finite/`<=0` 时丢弃该 candidate；其他 canonical raw event 为 None 时先按 `0.0` 处理，随后由 invalid/pareto cleaning 处理，不使整个 library 失败。若最终无候选则 FitError。

D-side metric 集合固定为 `l1d_cache:u/l1d_cache_refill:u/l1d_tlb:u/l1d_tlb_refill:u/l2d_cache:u/l2d_cache_refill:u/l2d_tlb:u/l2d_tlb_refill:u/ll_cache:u/ll_cache_miss:u`。`effective_repeat_amount(candidate, metric, amount)` 的返回值精确为：repeat_scaled=False 时 `1.0`；否则为 `float(amount)`，再在 metric 属于该 D-side 集合且 `fusion_loads_per_unit>0` 时乘该 load 数。load 数只由 `FitCandidate.module.fusion` property 得到。case_id 反解只发生在 JSON/domain 边界；数学函数接收的必须已经是结构化 module，禁止在矩阵计算中解析字符串。

`build_weighted_system` 对 metric m 使用 `denominator=max(abs(target_raw[m]),1.0)`；显式 metric_weights 优先，否则 primary=1.0、secondary=`secondary_metric_weight`、未分区=0.25；非 instructions 且 target MPKI 小于 count_scale threshold 时权重再乘 0.25。`y[m]=target_raw[m]/denominator*weight`，`A[m,c]=effective_repeat_amount(c,m,1.0)*c.unit_counts[m]/denominator*weight`。这些公式不得移入 reporter 或 runner。

solution evaluation 对每 metric 固定：`rel=(prediction-target)/max(abs(target),1)`；允许区间为 `[(1-tolerance)*target,(1+tolerance)*target]`；box violation 是超出区间的绝对量除 `max(abs(target),1)`；mean_relative_error 是所有 rel 平方均值开方；feasible 当 max_box_violation `<=1e-12`。objective 固定为 `primary_box*1000 + primary_mean + secondary_metric_weight*(secondary_box*100 + secondary_mean)`。最终 solution sort key 固定为 `(0 if feasible else 1, objective, max_box_violation, mean_relative_error, active_continuous_candidate_count)`，稳定排序后截 top_k。

OMP 固定从 weighted y 作为 residual 开始，column norm 下限 `1e-12`；每步计算 `(A.T @ residual)/norm - sparsity_lambda`，已选列置 `-inf`，取 `np.argmax`（tie 自然取最小 index），best 非 finite 或 `<=0` 停止。步数上限为 `min(omp_steps,max_templates,candidate_count)`。加入列后对 selected 子矩阵做 NNLS，丢弃 coefficient `<=0` 的 inactive 列；对 active subset 立即执行 integer solve 和 build_fit_solution，把该步结果加入 results，按 solution sort key 保留 top_k；weighted residual 使用本步 selected 全系数更新。若本步 continuous solution feasible，结束 OMP。

`weighted_nnls` 不替换为 SciPy nnls：初值为合法 warm_start 的非负截断，否则全零；`gram=A.T@A`、`rhs=A.T@y`、步长为 `1/max(||gram||_2,1e-12)`（非 finite/过小时 denominator=1）；每步 projected gradient `max(x-step*(gram@x-rhs),0)`，变化 norm `<=1e-9*max(1,||x||)` 停止；最终 `<1e-10` 置零。若 active 列数量在 `(0,n)`，对 active 子矩阵以当前 active x 为 warm start、`max(1,max_iterations//2)` 递归精炼，再映射回完整向量。

cleaning 只在相同 template_id bucket 内比较。Pareto 先用每 column 的 absolute-sum（下限 1e-12）归一化 shape，target 同法归一化，按到 target shape 的 L2 distance 用稳定 argsort；依次最多比较 max_checks 对，若 i distance<=j distance 且 `shape_i <= shape_j+1e-9` 每维成立，移除 j。Cosine 阶段按单列最优非负缩放后的 `||alpha*column-target|| + 0.25*sum(max(alpha*column-target,0))`、再按原 index 排序；先无条件保留 min_keep 个有效列，之后与任一已保留代表 cosine>=threshold 则移除，否则成为新代表。最终候选按原始 index 顺序返回。

integer 初值使用 `np.rint(coefficients).astype(int)`，所有 continuous coefficient>0 的位置至少为 1。AUTO/MILP 都先尝试 SciPy MILP：raw matrix A、lower=`max((1-tol)*target,0)`、upper=`(1+tol)*target`、integrality 全 1、bounds lower 全 0、bounds upper=`max(ceil(coeff*4+16),1)`、objective `sum(A/denominator,axis=0)*1e-6`、time_limit 取 config；MILP 无解/超时也按当前语义回退 rounding，而不是使 fit 失败；LOCAL 直接 rounding。随后 local refine 每步按 candidate index、delta=-1/+1 枚举且不允许全零，接受严格更小的 `(feasible flag,max_box_violation,mean_relative_error,active_count)`；compress 按 src/dst index 枚举合并，只有 active count 减少且 box/mean 增量分别不超过 config slack 才接受。两阶段最多执行各自 steps 次。

本节写出的排序、scaling、权重、cleaning、violation、feasible、integer 公式是规范事实来源，并用旧输入/期望 fixture 锁定；实现不得因旧函数命名或代码组织不同而改变这些公式。

### 17.3 Fit/Validation requests

```python
@dataclass(frozen=True, slots=True)
class FitRequest:
    library: CandidateLibrary
    target: FitTarget
    config: FitConfig
    output_dir: Path


@dataclass(frozen=True, slots=True)
class ValidationRequest:
    fit_result: FitResult
    solution_rank: int
    defaults: BenchmarkDefaults
    toolchain_profile_id: str
    target_profile_id: str
    metric_profile_id: str
    output_dir: Path
    options: RunOptions
```

Fit 与 Validation 是两个显式 Facade 调用。`Application.fit()` 永远只做数学拟合与拟合报告；调用者取得 FitResult 后，使用 `Application.validate(ValidationRequest(...))` 做真机验证。禁止在 FitRequest 中增加隐式 `validate_best` 开关。

`solution_rank` 是 0-based，必须在 solutions 范围内。Validation 选择该 solution，先对每个 `candidate.candidate_id` 调用 `decode_case_id()`，并要求结果等于 `blueprint_from_module(candidate.module)`；跳过 integer_repeat=0 的 candidate；其余项调用 `instantiate_blueprint(decoded, instance_id=..., repeat_count=integer_repeat)`，其中 instance_id 固定为 `v{position}_{sha256(candidate_id.encode("ascii")).hexdigest()[:12]}`，保持 solution candidate 顺序。至少必须剩一个非零 candidate。benchmark_id 固定为 `validation_` 加 `sha256(f"{fit_result.workflow_id}:{solution_rank}".encode("utf-8")).hexdigest()[:16]`，并调用内部 ExecutionService，不经 Application 递归调用。无论 FitResult 来自刚完成的 `fit()` 还是 `load_fit_result(path)`，都走同一检查和构造路径。

ValidationMetricComparison 按 `target.metrics` canonicalize 后的顺序创建。`predicted` 使用选中 solution 的 `integer_target_metric_prediction`，`measured` 优先从真机 raw/derived metrics 取；access proxy 用第 17.1 节公式从 measured derived 计算。`measured_relative_error=(measured-target)/target`，target=0 或 measured=None 时为 None。

文件：`benchcomposer/application/workflows/fitting.py`、`validation.py`

```python
def build_validation_benchmark(
    fit_result: FitResult,
    *,
    solution_rank: int,
    defaults: BenchmarkDefaults,
) -> BenchmarkSpec: ...


class FittingWorkflow:
    def __init__(self, reports: ReportWriter) -> None: ...

    def run(self, request: FitRequest) -> FitResult: ...


class ValidationWorkflow:
    def __init__(self, execution: ExecutionService, reports: ReportWriter) -> None: ...

    def run(
        self,
        request: ValidationRequest,
        *,
        toolchain: ToolchainProfile,
        target_profile: TargetProfile,
        metrics: MetricProfile,
    ) -> ValidationResult: ...
```

`ValidationWorkflow.run()` 在任何编译/运行动作前调用 `build_validation_benchmark()`；该函数完成上一段的 solution 选择、case_id 反解、integer repeat 应用和 BenchmarkSpec validation，只返回 BenchmarkSpec，不做 I/O。随后 workflow 将返回值交给内部 ExecutionService。禁止 workflow 自己再次拼 module 参数。

## 18. Reporting 与文件 schema

### 18.1 Store 接口

```python
JsonScalar = str | int | float | bool | None
JsonValue = JsonScalar | list["JsonValue"] | dict[str, "JsonValue"]


def to_json_value(value: object) -> JsonValue: ...


class AtomicJsonStore:
    def write(self, value: object, path: Path) -> Path: ...
    def read(self, path: Path) -> Mapping[str, object]: ...


class AtomicCsvStore:
    def write_rows(
        self,
        headers: tuple[str, ...],
        rows: tuple[Mapping[str, object], ...],
        path: Path,
    ) -> Path: ...
```

位置：`benchcomposer/infrastructure/storage/json_store.py`、`csv_store.py`；分别实现 `JsonDocumentStore` 与 `CsvTableStore`。Application 的 load 方法注入并依赖 JsonDocumentStore，不得在 Facade 方法内部临时 new store。

CSV 使用 UTF-8、newline=""、固定 header；None 写空字符串；float 使用 `repr`，不截断为四位小数，避免丢失数学结果。

`to_json_value` 必须递归处理 dataclass、Enum、Path、tuple/list、Mapping、NumPy scalar/array；Mapping key 必须已经是 str，否则 SerializationError；Path 写绝对 POSIX 字符串（offline manifest 的 relative path 由 packager 自己构造 primitive string，不经 Path 自动转换）；NaN/Infinity 禁止写入并抛 SerializationError。JSON 使用 `ensure_ascii=False, indent=2, sort_keys=True, allow_nan=False`。

```python
def encode_candidate_library(library: CandidateLibrary) -> Mapping[str, object]
def decode_candidate_library(payload: Mapping[str, object]) -> CandidateLibrary
def encode_fit_result(result: FitResult) -> Mapping[str, object]
def decode_fit_result(payload: Mapping[str, object]) -> FitResult
def encode_benchmark_spec(spec: BenchmarkSpec) -> Mapping[str, object]
def decode_benchmark_spec(payload: Mapping[str, object]) -> BenchmarkSpec
```

candidate/benchmark encode/decode 位于 `domain/serialization.py`，只依赖 domain；fit result encode/decode 位于 `fitting/serialization.py`。decoder 只接受 schema_version 1、拒绝未知/缺失必需字段、构造 dataclass 后调用 validator。BenchmarkSpec encoding 必须包含显式 union discriminator `instruction.family`，不得通过字段集合猜 family。Facade 的两个 load 方法分别调用注入的 JsonDocumentStore.read 和对应 decoder。

Candidate library JSON 顶层字段固定为 `schema_version=1`、`document_type="candidate_library"`、`suite_id`、`canonical_events`、`candidates`。每个 candidate 固定包含 `candidate_id`、完整结构化 `module`、`benchmark_id`、`observed_raw_counts`、`completed_iterations`。`decode_candidate_library()` 对每项必须执行：

```python
decoded = decode_case_id(candidate_id)
stored = blueprint_from_module(decoded_module)
if decoded != stored:
    raise SerializationError("candidate_id and module describe different configurations")
```

该冗余是有意的：candidate library JSON 保存测量时的完整结构化事实，同时用可逆 ID 做一致性校验。

Fit result JSON 顶层字段固定为 `schema_version=1`、`document_type="fit_result"`、`workflow_id`、`target`、`config`、`computation`、`reports`。`computation` 保存 `target_raw/partition/cleaning/solutions`。每个 solution 保存 FitSolution 的所有预测、误差和可行性字段，但 `candidate_indices/candidates/coefficients/integer_repeats` 四个并行 tuple 在 JSON 中必须规范化成一个 `selected_candidates` 数组，数组项字段精确为：

```text
source_index
case_id
coefficient
integer_repeat
unit_instructions
unit_counts
per_instruction
repeat_scaled
```

`case_id` 等于内存对象的 `FitCandidate.candidate_id`。Fit result JSON **不保存 ModuleInstance**，也不保存 `source_csv`、`source_row` 或 suite index；当前模块配置必须由 case_id 反解。numeric candidate fields 保留下来只是为了让 FitResult 的报告和数学结果可完整重建，不承担模块配置来源。

这取代旧结果中的 `repeat_plan_integer`：旧实现需要用 `module/case/source_csv/source_row` 回查 candidate CSV 或固定 case index，新实现的 `selected_candidates[].case_id` 自身包含完整行为参数，`integer_repeat` 给出该配置在当前拟合组合中的运行次数。两者共同定义“当前配置”。不实现旧 JSON 字段兼容分支。

`decode_fit_result()` 对每个 selected item 的处理顺序固定：

1. 严格校验字段集合、类型、finite 数值、`source_index >= 0`、`integer_repeat >= 0`；
2. `blueprint = decode_case_id(case_id)`；
3. `module = instantiate_blueprint(blueprint, instance_id="m0", repeat_count=1)`；
4. 用 JSON 中的 unit fields 和该 module 构造 `FitCandidate(candidate_id=case_id, ...)`；
5. 从 selected item 顺序重建 `candidate_indices/candidates/coefficients/integer_repeats`；
6. 检查四个 tuple 等长、source_index 无重复、metric key 与 computation vector 一致；
7. 构造 FitSolution/FitResult 并执行 fitting validator；
8. 要求每个 case 满足 `encode_case_id(blueprint_from_module(candidate.module)) == case_id`。

因此从磁盘恢复并真机验证的标准调用链是：

```python
settings = load_settings(config_dir)
app = create_application(settings)
fit_result = app.load_fit_result(fit_result_json)
validation = app.validate(
    ValidationRequest(
        fit_result=fit_result,
        solution_rank=0,
        defaults=defaults,
        toolchain_profile_id="...",
        target_profile_id="...",
        metric_profile_id="...",
        output_dir=output_dir,
        options=options,
    )
)
```

`ReportService.render_fit()` 写 result.json 时必须调用 `encode_fit_result()`，不能对 FitResult 直接使用通用 dataclass dump，否则会把 module 复制进 JSON 并绕开反解契约。读取时也不得依据 `module/case/source_csv/source_row` 做 join 或 fallback。

`Application.load_candidate_library()` 的 path 必须指向 reporter 生成的 `candidate_library.json`，不能传 library `result.json` 或 CSV；`load_fit_result()` 必须指向 fit `result.json`。两者不根据文件名猜类型，而以严格 schema 字段验证。

### 18.2 Reporter

```python
class ReportService:
    def __init__(
        self,
        matplotlib_style: str,
        json_store: JsonDocumentStore,
        csv_store: CsvTableStore,
    ) -> None: ...

    def render_run(self, result: BenchmarkRunResult, output_dir: Path) -> ReportArtifacts: ...
    def render_library(self, result: LibraryRunResult, output_dir: Path) -> ReportArtifacts: ...
    def render_fit(self, result: FitResult, output_dir: Path) -> ReportArtifacts: ...
    def render_validation(self, result: ValidationResult, output_dir: Path) -> ReportArtifacts: ...
    def render_linearity(self, result: LinearityResult, output_dir: Path) -> ReportArtifacts: ...
    def render_analysis(self, result: AnalysisResult, output_dir: Path) -> ReportArtifacts: ...
```

每个方法先原子写一次 `reports=None` 的 JSON 基线和该 workflow 的 auxiliary JSON，再 CSV、Markdown、PNG；收集成功路径/ReportFailure 后构造 ReportArtifacts，把它 `dataclasses.replace` 进 result，并原子重写最终 JSON。任一次主/auxiliary JSON 写失败都使 workflow 失败；CSV/Markdown/PNG 失败转换为 ReportFailure。方法返回的 ReportArtifacts 必须与最终 JSON 中 reports 字段完全一致，workflow 再把同一对象 replace 进返回 result。

Matplotlib 必须设置非交互 backend `Agg`，每张图 `fig.savefig(..., dpi=160, bbox_inches="tight")` 后 `plt.close(fig)`。

固定文件名与表结构：

| Workflow | 主 JSON / auxiliary JSON | CSV | Markdown | PNG |
|---|---|---|---|---|
| run | `result.json` | `metrics.csv` | `report.md` | 无 |
| library | `result.json` / `candidate_library.json` | `candidates.csv` | `report.md` | `plots/library_metric_coverage.png` |
| fit | `result.json` | `fit_solutions.csv`、`fit_metrics.csv`、`fit_contributions.csv` | `report.md` | `plots/fit_predictions.png`、`plots/fit_relative_error.png` |
| validation | `result.json` | `validation_metrics.csv` | `report.md` | `plots/validation_comparison.png`、`plots/validation_relative_error.png` |
| linearity | `result.json` | `linearity_metrics.csv` | `report.md` | `plots/linearity_<combination_id>.png` |
| analysis | `result.json` | `clusters.csv`、`family_summary.csv`、`dimension_coverage.csv`；有 target 时另写 `target_residual.csv` | `report.md` | `plots/family_coverage.png`、`plots/cluster_sizes.png`；有 target 时另写 `plots/target_residual.png` |

`candidates.csv` 固定前缀列：candidate_id、template_id、benchmark_id、completed_iterations、fusion_loads_per_unit，最后一列值现场从 module.fusion 推导；随后按 MetricProfile canonical_events 顺序放 raw counts，再由 raw counts 现场计算 derived metric 固定顺序。完整 ModuleInstance 只在 JSON，禁止重新展平成几十个 CSV 参数列。

`fit_solutions.csv` 每 solution 一行；`fit_metrics.csv` 每 solution/metric 一行；`fit_contributions.csv` 每 solution/candidate 一行。Validation/linearity CSV 均采用一 metric 一行的长表，禁止动态生成 target_metric 列对。

图表所有 metric 先按 target/expected 绝对值归一化；值为 0 的 metric 在相对误差图中标记 N/A，不绘制无穷值。图片标题、轴名、legend 使用英文稳定字符串，避免测试受 locale 影响。

### 18.3 Artifact layout

除 `Application.build()` 外，所有 workflow request 的 output_dir 都表示父目录；workflow 必须先创建唯一 child。固定布局：

```text
<request.output_dir>/<workflow_id>/
├── benchmarks/<benchmark_id>/
│   ├── source/program.c
│   ├── source/program.metadata.json
│   ├── build/program
│   └── build/build.json
├── runs/<run_id>/
│   ├── combined.log
│   └── run.json
└── results/
    ├── result.json
    ├── <第18.2节固定名称>.csv
    ├── report.md
    └── plots/*.png
```

`run_id` 目录由 runner 创建；library/linearity/validation 内每次 ExecutionService 调用仍遵守同一子布局。不存在同时写 `result.csv` 与 workflow 专用 CSV 的 alias 文件。

`workflow_id` 固定由 `<business_id>_<UTC YYYYMMDDTHHMMSSffffffZ>_<uuid4.hex前8位>` 组成。business_id：run=benchmark_id、library/offline prepare=suite_id、offline import=bundle_id、fit=target_id、validation=`validation`、linearity=`linearity`、analysis=`analysis`。所有内部 build/run/bundle 同时记录完整 UUID4 id。workflow 创建 child 时若极端碰撞已存在，重新生成 UUID 后缀，不覆盖旧 workflow。`Application.build()` 不创建 workflow child，它把 BuildRequest.output_dir 视为唯一 benchmark build root，以支持明确的 build cache。

### 18.4 Exception types

文件：`benchcomposer/domain/errors.py`

```python
@dataclass(frozen=True, slots=True)
class ErrorContext:
    stage: str
    workflow_id: str | None = None
    benchmark_id: str | None = None
    artifact_path: Path | None = None


class BenchComposerError(RuntimeError):
    def __init__(
        self,
        message: str,
        *,
        context: ErrorContext,
        cause: BaseException | None = None,
    ) -> None: ...


class ConfigError(BenchComposerError): ...
class SpecValidationError(BenchComposerError): ...
class CaseDecodeError(BenchComposerError): ...
class CodegenError(BenchComposerError): ...
class SourceWriteError(BenchComposerError): ...
class CompileError(BenchComposerError): ...
class TransportError(BenchComposerError): ...
class RunError(BenchComposerError): ...
class LogProtocolError(BenchComposerError): ...
class MetricError(BenchComposerError): ...
class FitError(BenchComposerError): ...
class SerializationError(BenchComposerError): ...
class ReportError(BenchComposerError): ...
class WorkflowError(BenchComposerError): ...
```

规则：

- 每一层只包装本层可解释的异常，保留 `cause` 并使用 `raise ... from cause`；
- domain validation 使用精确字段路径作为 message；
- CompileError 额外公开 argv/stdout/stderr 属性；
- Process timeout 在 runner 中转换为 RunError，在 HDC command 中转换为 TransportError；
- 单 benchmark build/run/fit 主流程失败时直接抛异常；
- Library/Offline import 的逐 case 异常转换为 ErrorInfo，是否继续由 continue_on_error 规则决定；
- ReportError 仅 JSON 失败时向外抛；CSV/Markdown/PNG 失败转换为 ReportFailure。

## 19. 测试与验收断言

### 19.1 Domain

- 每个边界值成功/失败；
- Data 无 fusion、fusion 无 Data 必须失败；
- 重复 instance id 失败；
- 两个同 family 不同 id 成功；
- order 只取 tuple 顺序；
- 四种 Instruction family 分别覆盖 instruction-only 与允许的 Data/Fusion 组合，逐项断言 `decode_case_id(encode_case_id(blueprint)) == blueprint`；
- case decoder 拒绝旧 label、未知/重复/乱序字段、前导零整数、默认字段缺失、无效 Enum、非 ASCII 和超长输入；
- `encode_case_id(decode_case_id(case_id)) == case_id`，artifact_key 与 benchmark_id hash 稳定；
- suite count 等于输入 sweep 的动态乘积，增加或删除任一 instruction/attachment 后结果随之变化，不断言固定总数；
- 惰性展开顺序、ID 唯一和重复 blueprint 报错；

### 19.2 Codegen

- 四个 instruction family golden source；
- instruction-only injectable slots 全为 nop；
- pointer data 每 unit load 数准确；
- load 只出现在 kernel 内，main/runner 外无 burst；
- injection position 公式固定；
- 同 seed 输出完全一致，不同 seed 只改变允许随机的布局；
- 重复同类实例 symbol 不冲突；
- 每个 unit 恰好 16 个实际指令；
- AArch64 compile 成功；
- `nm/objdump` 可找到所有 instance entry。

### 19.3 Runners

- Local runner ready/start/completed 顺序；
- timeout 杀进程并产生 RunError；
- HDC argv 包含/不包含 target 的两种情况；
- HDC 上传、chmod、execute、fetch 顺序；
- 不使用 shell=True；
- offline manifest checksum、缺失 log、损坏 binary、部分失败。
- target script signal 指向 benchmark PID 而非 timeout wrapper；

### 19.4 Metrics

- perf not counted/not supported -> None；
- event alias；
- 多组 reference normalization；
- even-round median 使用 ROUND_HALF_UP；
- derived metric 与旧公式 fixture 一致；
- expected raw 先相加再 derived。

### 19.5 Fitting 数学回归

从旧实现提取至少五组小型 deterministic fixture：

1. weighted NNLS；
2. dominated pruning；
3. cosine clustering；
4. OMP candidate 顺序与 continuous coefficient；
5. integer repeat、evaluation 和 result sort。

另外必须覆盖 JSON 反解链路：

- candidate library JSON 中 candidate_id 与结构化 module 不一致时拒绝；
- fit result JSON 的每种 case 只靠 case_id 反解 ModuleBlueprint，不访问 candidate CSV、suite 或 source_row；
- fit result encode/decode 后每个 solution 的 candidate、coefficient、integer repeat、prediction 和 error 完全一致；
- 从磁盘 `load_fit_result()` 后执行 Validation，生成的 BenchmarkSpec 与内存 FitResult 直接 Validation 完全一致。

容差：

- 整数结果、候选顺序、feasible flag 完全相等；
- float 使用 `np.testing.assert_allclose(rtol=1e-9, atol=1e-12)`；
- SciPy MILP 若平台产生等价多解，比较 objective、预测向量和约束，不强制同一等价 repeat vector；
- 不允许通过放宽 tolerance 掩盖算法变化。

### 19.6 Reporting

- JSON schema_version；
- CSV 可由 JSON 重建并保留数值精度；
- Markdown 包含 workflow id、失败摘要和指标表；
- PNG 存在、尺寸非零且 Matplotlib figure 全部关闭；
- plot 失败不删除 JSON/CSV。
- final result.json 的 reports 与返回对象一致，library auxiliary candidate_library.json 可严格 decode；

### 19.7 Final repository

必须执行：

```text
python3.11 -m pytest
python3.11 -m compileall benchcomposer
python3.11 -c "from benchcomposer.api import create_application"
```

并用 `rg` 扫描 `benchcomposer/`、`tests/`、`config/`、`pyproject.toml` 和根 `README.md` 中的 `*.py/*.toml/README.md` 正式运行/测试文件，断言不存在：

- `from generator`、`import generator`；
- `from fit`、`import fit`；
- `Generator/`、`Compose/` 引用；重构文档和 Paper/experiments 历史材料不在该扫描范围；
- `sys.path.insert`；
- `generate_combo_source`；
- `flatten_cfg`、`namespace_from_flat_cfg`；
- 旧 CLI no-op alias；
- `legacy`、`compat` package。

## 20. 一次性删除与切换清单

新系统测试全部通过后，在同一个最终变更中：

1. 删除旧 `Generator/` 全部源代码和 runners；
2. 删除旧 `module_runs/` 全部 Python 与 runner；
3. 删除旧 `Compose/`，确认数学代码已迁入 `benchcomposer/fitting`；
4. 删除旧 `analysis/`，确认能力已迁入 AnalysisWorkflow；
5. 删除旧 `tools/` 入口与 diagnostics；有价值的实验定义迁入 suites/tests，不保留旧脚本包装；
6. 删除根目录旧 `__init__.py`；
7. 删除旧 `Generator/config` 与旧 fit/run 配置；
8. 保留 `experiments/`、`Paper/` 和历史输出仅作为非运行资料；
9. 更新 `.gitignore` 为新 artifacts、cache 和 build 目录；
10. 重写根 README，只给出 Python API 使用示例，不出现旧命令。

禁止先提交“旧入口转发新 Facade”的中间状态作为最终结果。

## 21. 实现顺序

实现 AI 必须按以下顺序工作，但最终一次性交付：

1. 建立 pyproject、package 骨架和 domain types；
2. 建立 config types/loader；
3. 搬运并测试 fitting 数学 fixture，先锁定算法语义；
4. 实现 instruction plans、pointer data、fusion 和 codegen；
5. 实现 memory/runtime/protocol；
6. 实现 source writer、compiler 和 BuildService；
7. 实现 parser、metric calculator、Local runner；
8. 实现 HDC transport/runner；
9. 实现 offline bundle/importer；
10. 实现 library、fitting、validation、linearity、analysis workflows；
11. 实现 JSON/CSV/Markdown/PNG reporting；
12. 实现 bootstrap 和 Application Facade；
13. 完成全量测试与 AArch64/HDC 验证；
14. 删除旧代码、旧配置和旧入口；
15. 更新 README、执行最终无旧引用检查。

任何步骤发现方案与技术规范冲突时，以本文具体接口为准；如果本文自身出现无法同时满足的约束，实现者必须停止并报告，不得自行选择折中实现。
