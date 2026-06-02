# module_runs

这个目录负责模块库批量运行流程。它把“case 定义、label 规则、组合配置、批量运行入口、结果目录”放在一起，避免散落在 `tools/` 和 `output/`。

## 主要文件

- `definitions.py`：模块 sweep 定义，包含模块库 case 集合和随机组合配置。
- `labels.py`：case label 的编码与反解规则。
- `case_lookup.py`：label 到 case 的索引与解析。
- `runner.py`：单 case / 组合 case 的配置拼装和执行逻辑。
- `run_module_library.py`：模块库离线运行主入口。
- `runners/`：离线模块库运行脚本模板。

## 结果目录

默认结果根目录是：

```text
module_runs/results/
```

单模块离线流程默认输出到：

```text
module_runs/results/<suite_stem>/
```

其中会包含：

- `src/`
- `bin/`
- `logs/`
- `manifest.tsv`
- `case_index.json`
- `result.csv`
- `result.json`

## run_module_library.py

### prepare

```bash
python3 module_runs/run_module_library.py prepare
```

作用：

- 读取 `definitions.py` 中的 case sweep
- 根据 `run_config.toml` 过滤待跑 case
- 生成源码与二进制
- 写 `manifest.tsv`、`run.sh`、`run.env`
- 自动跳过已经准备好的 case；如果需要重编译，用 `--force-rebuild`

### analyze

```bash
python3 module_runs/run_module_library.py analyze --offline-dir module_runs/results/module_library
```

作用：

- 读取回传日志
- 解析 perf/raw event
- 写出 `result.csv` 和 `result.json`

## 设计意图

- `module_runs/` 只关心“怎么批量跑模块库”
- `tools/` 只保留一次性或专题工具脚本
