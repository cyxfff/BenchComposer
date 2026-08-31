# BenchComposer

BenchComposer 是一个以 Python API 为稳定入口的 AArch64 微基准组合系统。普通构建通过 TOML 描述一个或多个模块；高级批量实验也可以直接使用不可变领域对象。系统统一处理源码生成、交叉编译、Local/HDC 执行、离线采集、拟合、验证、线性分析和报告。

要求 Python 3.11 或更高版本，以及 NumPy、SciPy、Matplotlib。项目配置位于 `config/`；默认产物根目录是 `artifacts/`。所有 workflow 的 `output_dir` 都必须位于该目录内。

## 安装与导入

建议在虚拟环境中以 editable 模式安装：

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e .
```

安装后，`benchcomposer/` 会作为 `benchcomposer` Python 包在当前虚拟环境中可导入，例如 `from benchcomposer.api import create_application`。`-e` 表示 editable：导入仍指向当前工作区源码，修改代码后通常不需要重新安装；依赖或打包配置变化时需要重新执行安装命令。

重构前源码已移到项目外部的 `BenchComposer_old/`，不参与新版安装、导入和测试。

## 创建应用

```python
from pathlib import Path

from benchcomposer.api import create_application
from benchcomposer.config.loader import load_settings

root = Path.cwd()
settings = load_settings(root / "config")
app = create_application(settings)
```

`Application` 是稳定 Facade。公开操作包括 `build`、`run`、`run_library`、`prepare_offline_library`、`import_offline_library`、`fit`、`validate`、`run_linearity` 和 `analyze_library`。

## 配置驱动构建

日常使用不需要手写很长的 `BenchmarkSpec`。把多模块及其参数写入 TOML，然后调用一次构建入口：

```python
result = app.build_from_config(root / "config" / "benchmarks" / "multi_module.toml")

print(result.binary.binary_path)
print(result.binary.source.source_path)
print(result.binary.source.metadata_path)
```

`config/benchmarks/` 中提供三个可直接修改的例子：

- `multi_module.toml`：三个不同模块组合成一个可执行文件；
- `instruction_families.toml`：全部 Instructions 类型及参数；
- `data_families.toml`：全部 Data 类型及参数。

所有字段、默认值和约束见 [BENCHMARK_CONFIG.md](BENCHMARK_CONFIG.md)。项目根目录的 `demo_build.py` 就是最小可运行入口：

```bash
python demo_build.py
```

构建产物写到 `artifacts/<output_subdir>/`，包括 `program.c`、`program.metadata.json` 和目标平台可执行文件。

## 七类实验意图

Suite 是高级批量实验 API。下面七个 sweep 分别表达标准实验意图，调用者可以替换参数或选取任意非空子集。

```python
from benchcomposer.domain.data import RandomPointerChainSpec
from benchcomposer.domain.enums import BlockLayout, ItlbMode
from benchcomposer.domain.module import (
    BlockChainSpec,
    DataAccessLoopSpec,
    HotLoopSpec,
    ItlbWalkSpec,
)
from benchcomposer.suites.definitions import DataAttachment, ModuleSweep, SuiteDefinition

pointer = DataAttachment(
    data=RandomPointerChainSpec(
        page_count=32,
        nodes_per_page=64,
    ),
)

suite = SuiteDefinition(
    suite_id="module_library",
    sweeps=(
        ModuleSweep("hot", (HotLoopSpec(4096, 2),)),
        ModuleSweep("cold_chain", (BlockChainSpec(256, direct_run_length=1, layout=BlockLayout.FULL_SHUFFLE),)),
        ModuleSweep("fetch_chain", (BlockChainSpec(512, direct_run_length=16, layout=BlockLayout.LINEAR),)),
        ModuleSweep("itlb", (ItlbWalkSpec(128, mode=ItlbMode.CHAIN),)),
        ModuleSweep("data_pressure", (DataAccessLoopSpec(256),), (pointer,)),
        ModuleSweep("branch_pressure", (HotLoopSpec(4096, 6),), (pointer,)),
        ModuleSweep("fetch_pressure", (BlockChainSpec(256, direct_run_length=8),), (pointer,)),
    ),
)
```

`template_id` 保留实验分组边界；它不改变代码生成行为。Data 不能独立执行，只能附着到 Instructions。插入规则固定为每个 instruction unit 中部插入一条 `ldr x11, [x11]`，不再由调用者传 fusion 参数。

## 运行模块库

```python
from benchcomposer.application.workflows.library import LibraryRunRequest
from benchcomposer.domain.benchmark import ExecutionSpec, MemorySpec
from benchcomposer.domain.requests import BenchmarkDefaults, RunOptions

defaults = BenchmarkDefaults(
    memory=MemorySpec(prefault=True),
    execution=ExecutionSpec(default_iterations=10_000, warmup_iterations=100),
    seed=1337,
)

library_result = app.run_library(
    LibraryRunRequest(
        suite=suite,
        defaults=defaults,
        toolchain_profile_id="ohos_clang",
        target_profile_id="ohos_device",
        metric_profile_id="ohos_frontend",
        output_dir=settings.artifact_root / "libraries",
        options=RunOptions(rounds=3),
        jobs=2,
        cpu_cores=(4, 5),
    )
)
library = library_result.candidate_library
```

每个 case 使用独立产物目录，CPU core 按展开顺序轮转分配；返回顺序始终与 suite 展开顺序一致。

## 离线采集与导入

```python
from benchcomposer.application.workflows.offline import OfflineImportRequest, OfflinePrepareRequest

prepared = app.prepare_offline_library(
    OfflinePrepareRequest(
        suite=suite,
        defaults=defaults,
        toolchain_profile_id="ohos_clang",
        target_profile_id="ohos_device",
        metric_profile_id="ohos_frontend",
        output_dir=settings.artifact_root / "offline",
        options=RunOptions(rounds=3),
        cpu_cores=(4, 5),
        jobs=2,
    )
)

# 将 prepared.bundle.bundle_dir 复制到目标机并执行其中的 run.sh，
# 再把完整目录复制回来。
imported = app.import_offline_library(
    OfflineImportRequest(
        bundle_dir=prepared.bundle.bundle_dir,
        output_dir=settings.artifact_root / "imports",
    )
)
```

离线 bundle 自带 manifest、源码、二进制、事件组和校验文件；导入时会重新校验 manifest、binary 与逐 case 日志。

## 拟合、验证与分析

拟合器现采用候选池 + MILP：整数 repeat 与模板选择同时求解，并强制执行 miss-rate、分母下界和 instructions 硬约束；`top_k > 1` 时通过 Jaccard cut 返回结构不同的方案。算法和全部搜索参数见 [FITTING_ALGORITHM.md](FITTING_ALGORITHM.md)。

```python
from benchcomposer.application.workflows.analysis import AnalysisRequest
from benchcomposer.application.workflows.fitting import FitRequest
from benchcomposer.application.workflows.validation import ValidationRequest
from benchcomposer.fitting.config import load_fitting_settings

fitting = load_fitting_settings(root / "config" / "fitting.toml")
target = fitting.targets["gromacs_stmv_28m_np1"]

fit_result = app.fit(
    FitRequest(
        library=library,
        target=target,
        config=fitting.config,
        output_dir=settings.artifact_root / "fits",
    )
)

validation = app.validate(
    ValidationRequest(
        fit_result=fit_result,
        solution_rank=0,
        defaults=defaults,
        toolchain_profile_id="ohos_clang",
        target_profile_id="ohos_device",
        metric_profile_id="ohos_frontend",
        output_dir=settings.artifact_root / "validations",
        options=RunOptions(rounds=3, cpu_core=4),
    )
)

analysis = app.analyze_library(
    AnalysisRequest(
        library=library,
        target=target,
        fit_config=fitting.config,
        output_dir=settings.artifact_root / "analysis_results",
    )
)
```

结果对象是事实来源；JSON、CSV、Markdown 和 PNG 报告位于各 workflow 的唯一子目录中。`app.load_candidate_library(...)` 与 `app.load_fit_result(...)` 可严格恢复持久化对象。

## 组合线性实验

```python
from benchcomposer.application.workflows.linearity import CombinationCase, LinearityRequest
from benchcomposer.suites.expansion import iter_suite_cases

cases = tuple(iter_suite_cases(suite, defaults=defaults))
left = cases[0].benchmark.modules[0]
right_blueprint = cases[1].benchmark.modules[0]
right = type(right_blueprint)(
    instance_id="m1",
    template_id=right_blueprint.template_id,
    instruction=right_blueprint.instruction,
    repeat_count=right_blueprint.repeat_count,
    data=right_blueprint.data,
)

linearity = app.run_linearity(
    LinearityRequest(
        cases=(CombinationCase("hot_cold", (left, right), ((1, 0),)),),
        defaults=defaults,
        toolchain_profile_id="ohos_clang",
        target_profile_id="ohos_device",
        metric_profile_id="ohos_frontend",
        output_dir=settings.artifact_root / "linearity",
        options=RunOptions(rounds=3, cpu_core=4),
    )
)
```

每个组合分别测量单模块、原始顺序和显式重排顺序，并报告 expected、observed 与 relative error。
