# Data 模块与插入架构

## 设计结论

Data 与 Instructions 使用相同的拆分方式：一个领域文件描述一种数据模块，一个代码生成文件实现一种数据布局。Data 不是可独立执行的模块，它只能附着到 Instructions；fusion 不再是用户参数。

当前支持五种 Data family：

| 配置中的 `family` | 领域对象 | 数据排列 |
|---|---|---|
| `linear_pointer_chain` | `LinearPointerChainSpec` | 按页、按节点线性连接 |
| `node_stride_pointer_chain` | `NodeStridePointerChainSpec` | 页内按节点步长排列 |
| `page_stride_pointer_chain` | `PageStridePointerChainSpec` | 按页步长排列 |
| `line_shuffle_pointer_chain` | `LineShufflePointerChainSpec` | 每个 page 内独立打乱节点 |
| `random_pointer_chain` | `RandomPointerChainSpec` | 全节点确定性洗牌 |

## 数据流

```text
benchmark TOML
    -> load_benchmark_build_definition()
    -> BenchmarkSpec / ModuleInstance / DataSpec
    -> CProgramBuilder
       -> InstructionRegistry -> InstructionPlan
       -> DataRegistry        -> DataPlan
       -> insert_data_access()
    -> GeneratedProgram
    -> BuildService
    -> program.c + metadata + executable
```

`domain/data.py` 的 `DataSpec` union 是整个系统传递的数据结构；`codegen/data/registry.py` 只负责把具体类型分派给对应 builder。布局算法分别位于 `codegen/data/*_pointer_chain.py`，共享的 C 声明与初始化逻辑位于 `codegen/data/pointer_chain.py`。

## 固定插入语义

只要模块配置了 Data，`codegen/data/insertion.py` 就在每个 instruction unit 的可插入槽位中部插入恰好一条：

```asm
ldr x11, [x11]
```

因此配置中不存在 `fusion`、`loads_per_unit`、插入位置或插入模式。这样做让相同 Data 在不同 Instructions 上具有一致语义，也避免用户构造不可比较的组合。

## 扩展一种 Data

增加新 Data family 时需要同步完成四个边界：

1. 在 `domain/data.py` 增加不可变 spec、验证与 family 名；
2. 在 `codegen/data/` 增加独立 builder，并注册到 `DataRegistry`；
3. 在 `config/benchmark_loader.py` 与 `domain/serialization.py` 增加严格解析和持久化；
4. 增加排列确定性、插入语义、配置解析与端到端构建测试。

用户侧的完整字段表和示例见 [BENCHMARK_CONFIG.md](BENCHMARK_CONFIG.md)。
