# icache_test

`icache_test` 是一个面向指令流/数据流微基准的实验项目。它的核心目标有三件事：

1. 按模块规则生成可控 benchmark。
2. 运行 benchmark 并采集 perf/raw-count 指标。
3. 用模块库去分析、验证和拟合目标 workload。

## 目录结构

- [generator](./generator/README.md)：代码生成主目录，里面包含模块规则、配置、runner、编译与执行逻辑。
- [tools](./tools/README.md)：工具型入口脚本，例如按 label 重建程序、可加性验证、随机组合测试。
- [analysis](./analysis/README.md)：对模块库或 `result.csv` 做分类、聚类、覆盖度分析，不生成新的候选库 CSV。
- [module_runs](./module_runs/README.md)：模块库批量运行入口，负责定义 sweep、管理离线运行目录、增量补跑未完成 case。
- [fit](./fit/README.md)：候选清洗、稀疏非负拟合、整数化和 validation。

## 典型工作流

### 1. 跑模块库

```bash
python3 module_runs/run_module_library.py prepare
python3 module_runs/run_module_library.py analyze --offline-dir module_runs/results/module_library
```

`prepare` 会生成源码、二进制、manifest 和运行脚本；`analyze` 会解析回传日志，写出 `result.csv` / `result.json`。

### 2. 按 label 重建某个 benchmark

```bash
python3 tools/generate_from_labels.py \
  "hot_b64_bp2_r1_hot_4k_nstr_n512_p1_np512_l0_sn1+itlb_f512_l1_r1_hot_4k_nstr_n512_p1_np512_l0_sn1"
```

### 3. 跑组合线性实验

```bash
python3 tools/run_combo_linearity.py
python3 tools/run_hot_fetch_combo_linearity.py --trials 1 --modules-per-combo 100
```

### 4. 分析模块空间

```bash
python3 analysis/analyze_module_space.py
```

### 5. 执行拟合

```bash
python3 fit/solvers/raw_count_sparse_solver.py
```

## 结果目录约定

- `module_runs/results/`：模块库 sweep、离线准备、日志解析后的结果。
- `experiments/`：保留的实验记录和诊断产物。
- `output/`：拟合器输出、临时分析结果、补充模块产物。
- `build/`：生成的源码和可执行文件。

## 入口建议

- 想改模块本身：先看 [generator/modules/README.md](./generator/modules/README.md)
- 想改代码生成或 perf 运行：先看 [generator](./generator/README.md)
- 想批量补跑模块库：先看 [module_runs](./module_runs/README.md)
- 想看拟合逻辑：先看 [fit](./fit/README.md)
- 想调配置：先看 [generator/config/README.md](./generator/config/README.md)
