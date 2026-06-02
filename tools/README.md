# tools

这个目录放“工具型入口”，适合按任务直接运行。

## 常用脚本

- `generate_from_labels.py`：根据一个或多个 case label 重建 benchmark，可直接编译运行。
- `run_combo_linearity.py`：从模块组中随机采样组合，验证组合线性。
- `run_hot_fetch_combo_linearity.py`：针对 hot/fetch 主导的大组合做专项线性实验。
- `run_random_target_fit.py`：随机生成 synthetic target，再调用拟合流程验证 solver 能力。
- `run_gromacs_collect.py`：采集目标 workload 指标。
- `render_combo_linearity_md.py`：把组合实验 CSV 渲染成更易读的 Markdown。

## diagnostics

`diagnostics/` 里放更偏排障的脚本，例如：

- `sample_scaling_linearity_check.py`
- `issue_cases/`

这类脚本通常用于定位某一类不稳定指标、扫描 repeat 因子、复现特定组合问题。

## 使用原则

- `tools/` 适合“我现在就想做一件事”的入口脚本。
- 如果脚本已经变成长期批量流程，应优先放到 `module_runs/` 或 `fit/`。
