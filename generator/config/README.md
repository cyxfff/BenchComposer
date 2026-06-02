# generator/config

这里集中放项目配置，而不是业务逻辑。

## 主要文件

- `base_config.py`：benchmark 基础配置构造。
- `metrics.py`：原始指标和 derived 指标定义。
- `profiles.py`：编译/运行 profile 与 `build_knobs()`。
- `run_config.py`：读取 `run_config.toml` 的辅助函数。
- `run_config.toml`：模块库运行、组合实验、label 重建等流程配置。
- `fit.py`：加载拟合配置并导出 `FIT_CONFIG`。
- `fit_config.json`：拟合目标、候选库、搜索参数、validation 参数。

## 配置边界

- benchmark 生成/运行默认值：`run_config.toml` + `base_config.py`
- 拟合配置：`fit_config.json`
- 指标定义：`metrics.py`
- 构建/运行环境：`profiles.py`

## 推荐做法

- 经常改、需要版本化的流程参数优先写进 `*.toml` / `*.json`
- 只有在“配置结构本身变了”时才改 `*.py`
