# Benchmark 多模块配置参考

新版推荐入口是配置文件，而不是在 Python 中逐个构造 `BenchmarkSpec`：

```python
from pathlib import Path

from benchcomposer import create_application
from benchcomposer.config.loader import load_settings

root = Path.cwd()
app = create_application(load_settings(root / "config"))
result = app.build_from_config(root / "config" / "benchmarks" / "multi_module.toml")
```

`build_from_config()` 只生成源码并调用配置的交叉编译器，不上传设备。完整示例：

- `config/benchmarks/instruction_families.toml`：4 种 Instruction。
- `config/benchmarks/data_families.toml`：5 种 Data。
- `config/benchmarks/multi_module.toml`：Instruction 与 Data 混合的多模块 Benchmark。

## 顶层结构

```toml
schema_version = 1

[build]
toolchain_profile_id = "ohos_clang"
output_subdir = "my_benchmark"
force_rebuild = false

[benchmark]
benchmark_id = "my_benchmark"
seed = 1337

[benchmark.memory]
allocator = "posix"
advice = "default"
arena_gap_bytes = 0
prefault = false

[benchmark.execution]
default_iterations = 10000
warmup_iterations = 0

[[benchmark.modules]]
instance_id = "m0"
template_id = "hot"
repeat_count = 1

[benchmark.modules.instruction]
family = "hot_loop"
size_bytes = 4096
```

解析器是严格的：未知字段、缺少必填字段、类型错误、非法枚举和越界参数都会报出完整字段路径。

## Build 字段

| 字段 | 必填 | 默认值 | 含义 |
|---|---:|---:|---|
| `toolchain_profile_id` | 是 | 无 | 从 `config/toolchains.toml` 选择工具链 |
| `output_subdir` | 否 | `benchmark_id` | `artifacts/` 下的相对输出目录 |
| `force_rebuild` | 否 | `false` | 是否忽略已校验的编译缓存 |

`output_subdir` 禁止绝对路径和 `..`。

## Benchmark 字段

| 字段 | 必填 | 默认值 | 约束/含义 |
|---|---:|---:|---|
| `benchmark_id` | 是 | 无 | 匹配 `^[a-z][a-z0-9_]{0,63}$` |
| `modules` | 是 | 无 | 至少一个模块，数组顺序就是执行顺序 |
| `seed` | 否 | `1337` | `[0, 2^32-1]`，控制随机布局且保证可复现 |
| `memory` | 否 | `MemorySpec()` | Data 内存分配策略 |
| `execution` | 否 | `ExecutionSpec()` | 默认执行与预热次数 |

## Module 字段

| 字段 | 必填 | 默认值 | 含义 |
|---|---:|---:|---|
| `instance_id` | 是 | 无 | Benchmark 内唯一；用于符号名和派生 seed |
| `template_id` | 是 | 无 | Suite、拟合和报告的分组键，不选择生成器 |
| `instruction` | 是 | 无 | 每个模块恰好一个 Instruction |
| `repeat_count` | 否 | `1` | 每次外层 iteration 内调用该模块的次数，必须 `>=1` |
| `data` | 否 | 无 Data | 有 Data 时自动插入 Instruction，不存在 fusion 配置 |

## Instruction families

### `hot_loop`

```toml
[benchmark.modules.instruction]
family = "hot_loop"
size_bytes = 4096
branch_pairs_per_unit = 3
```

| 参数 | 必填 | 默认值 | 约束 |
|---|---:|---:|---|
| `size_bytes` | 是 | 无 | `>=64` 且是 64 的倍数 |
| `branch_pairs_per_unit` | 否 | `3` | `[0,7]`；附加 Data 时必须至少剩余一个可插入 slot |

### `block_chain`

```toml
[benchmark.modules.instruction]
family = "block_chain"
block_count = 256
block_align_bytes = 64
direct_run_length = 8
branch_pairs_per_block = 0
layout = "full_shuffle"
```

| 参数 | 必填 | 默认值 | 约束 |
|---|---:|---:|---|
| `block_count` | 是 | 无 | `>=1` |
| `block_align_bytes` | 否 | `64` | `>=64` 且是 64 的倍数；page layout 时必须整除 4096 |
| `direct_run_length` | 否 | `1` | `[1, block_count]` |
| `branch_pairs_per_block` | 否 | `0` | `>=0`，且不能占用跳转控制尾部 |
| `layout` | 否 | `linear` | `linear`、`in_page_shuffle`、`page_shuffle`、`full_shuffle` |

### `itlb_walk`

```toml
[benchmark.modules.instruction]
family = "itlb_walk"
function_count = 128
cache_lines_per_page = 1
mode = "chain"
direct_run_length = 0
```

| 参数 | 必填 | 默认值 | 约束 |
|---|---:|---:|---|
| `function_count` | 是 | 无 | `>=1` |
| `cache_lines_per_page` | 否 | `1` | `[1,64]` |
| `mode` | 否 | `chain` | `chain` 或 `for_call` |
| `direct_run_length` | 否 | `0` | `chain` 时 `[0,function_count]`；`for_call` 时必须为 0 |

### `data_access_loop`

```toml
[benchmark.modules.instruction]
family = "data_access_loop"
iteration_count = 256
```

| 参数 | 必填 | 默认值 | 约束 |
|---|---:|---:|---|
| `iteration_count` | 是 | 无 | `>=1`；附加 Data 后每次循环执行 1 条内联 load |

## Data families

Data 不能独立执行，只能出现在某个 `[[benchmark.modules]]` 的 `[benchmark.modules.data]` 中。所有 Data family 都构建 8-byte node 的 pointer chain；pool 大小固定为 `page_count * 4096`。

统一规则：有 Data 时，每个 64-byte Instruction unit 自动插入恰好 1 条 `ldr x11, [x11]`。没有 mode、位置或 load 数参数；Instruction 没有可插入 slot 时配置校验失败。

### `linear_pointer_chain`

```toml
[benchmark.modules.data]
family = "linear_pointer_chain"
page_count = 32
nodes_per_page = 64
```

按 page-major、node-major 顺序连接。

### `node_stride_pointer_chain`

```toml
[benchmark.modules.data]
family = "node_stride_pointer_chain"
page_count = 32
nodes_per_page = 64
node_stride = 3
```

`node_stride` 默认 `1`，必须 `>=1`。实现会把 stride 规范化为覆盖全部节点的互质步长。

### `page_stride_pointer_chain`

```toml
[benchmark.modules.data]
family = "page_stride_pointer_chain"
page_count = 32
nodes_per_page = 64
page_stride = 3
```

`page_stride` 默认 `1`，必须 `>=1`。按相同 node 位置跨 page 遍历。

### `line_shuffle_pointer_chain`

```toml
[benchmark.modules.data]
family = "line_shuffle_pointer_chain"
page_count = 32
nodes_per_page = 64
```

在每个 page 内独立随机打乱 node；随机结果由 `benchmark.seed + instance_id` 确定。

### `random_pointer_chain`

```toml
[benchmark.modules.data]
family = "random_pointer_chain"
page_count = 32
nodes_per_page = 64
```

在整个 pool 范围内随机打乱全部 node；随机结果可复现。

所有 Data family 的公共字段：

| 参数 | 必填 | 默认值 | 约束 |
|---|---:|---:|---|
| `page_count` | 是 | 无 | `>=1` |
| `nodes_per_page` | 是 | 无 | `[1,512]` |

## Memory 默认值

| 参数 | 默认值 | 约束 |
|---|---:|---|
| `allocator` | `posix` | `posix` 或 `arena` |
| `advice` | `default` | `default/random/sequential/hugepage/nohugepage` |
| `arena_gap_bytes` | `0` | `>=0` 且是 64 的倍数；`posix` 时必须为 0 |
| `arena_hint_address` | 不设置 | 正整数且 4096 对齐；仅 `arena` 可用 |
| `prefault` | `false` | Boolean |

## Execution 默认值

| 参数 | 默认值 | 约束 |
|---|---:|---|
| `default_iterations` | `10000` | `>=1` |
| `warmup_iterations` | `0` | `>=0` |

## 输出

若 `output_subdir = "multi_module"`，则：

```text
artifacts/multi_module/
├── source/program.c
├── source/program.metadata.json
├── build/program
└── build/build.json
```
