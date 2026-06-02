# fit

这个目录负责“用模块库逼近 target”。

## 子目录

- `core/`：候选库读取、target 解析、矩阵构造、候选清洗。
- `solvers/`：连续稀疏求解、整数 repeat 求解、评估与主入口。
- `validation/`：把拟合得到的 plan 重新生成成 benchmark，做真实回放验证。
- `reporting/`：输出 Markdown/JSON 报告。

## 当前流程

1. 从 `generator/config/fit.py` 读取 `FIT_CONFIG`
2. 读取候选库并转成统一 raw-count 向量
3. 解析 target，构造 raw target
4. 做候选清洗：
   删除无效项、保守 dominated pruning、近似 shape clustering
5. 用稀疏非负回归/OMP 风格流程找小候选集合
6. 对选出的候选做连续系数求解
7. 再做整数 repeat 求解与局部压缩
8. 输出结果并可选做 validation

## 关键文件

- `core/candidate_pool.py`：候选读取与单位计数归一化
- `core/candidate_cleaning.py`：候选清洗与聚类保留
- `core/target.py`：target 解析、MPKI/raw-count 转换
- `core/matrix.py`：拟合矩阵构造
- `solvers/pipeline.py`：主流程
- `solvers/sparse_regression.py`：稀疏连续解
- `solvers/integer_solver.py`：整数 repeat 求解
- `solvers/evaluation.py`：误差评估与结果格式化
- `solvers/raw_count_sparse_solver.py`：命令行入口
- `validation/validate_fitted_bench.py`：拟合 plan 回放验证

## 运行

```bash
python3 fit/solvers/raw_count_sparse_solver.py
```

拟合配置在：

- [generator/config/fit.py](/home/tchen/icache_test/generator/config/fit.py:1)
- [generator/config/fit_config.json](/home/tchen/icache_test/generator/config/fit_config.json:1)

## 输出

当前默认仍写到 `output/`，例如：

- `raw_count_sparse_solver.log`
- `raw_count_sparse_solver_results.json`
- `raw_count_sparse_solver_best.json`
- `raw_count_sparse_solver_report.md`

如果要改输出位置，改 `generator/config/fit_config.json` 里的 `search_config` 与 `validation_config`。
