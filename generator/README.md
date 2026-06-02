# generator

这个目录负责把配置真正变成“可运行 benchmark”。现在模块规则、运行配置和 runner 也都收在这里，根目录只保留更高层的流程入口。

## 主要文件

- `modules/`：模块生成规则。
- `config/`：生成/运行/拟合配置。
- `runners/`：本地 Linux 与 OHOS/hiperf runner 脚本。
- `pipeline.py`：把扁平配置展开成 C 源码。
- `memory.py`：数据区、attached data slot、页布局相关生成。
- `snippets.py`：常用代码片段拼装。
- `constants.py`：代码生成常量。
- `benchmark.py`：编译、运行、perf 解析、CSV 写入、derived metric 计算。
- `local_perf.py`：本地 perf 调用细节。

## 负责的事情

1. 接收模块配置或组合配置。
2. 生成完整主函数和数据布局。
3. 调编译器生成可执行文件。
4. 调 runner / perf 执行。
5. 解析 raw event 并生成衍生指标。

## 不负责的事情

- 不定义模块 sweep。
- 不做拟合搜索。
- 不做模块库聚类分析。

这些分别在 `module_runs/`、`fit/`、`analysis/`。
