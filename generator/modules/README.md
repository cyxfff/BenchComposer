# modules

这个目录只负责“模块规则本身”。每个文件描述一种模块如何生成代码片段、需要哪些参数、参数如何影响访存/分支/指令形态。

## 当前模块

- `hot_region.py`：热代码区循环，主打 I-side 命中和可控 branch 对。
- `block_loop.py`：块状顺序执行/冷块访问的基础模块。
- `mixed_region.py`：冷热/跨页/混合代码区组合。
- `tlb_region.py`：ITLB 相关模块。
- `fetch_pressure.py`：偏前端取指压力的补充模块。
- `data_pressure.py`：偏 D-side / DTLB / LLC 压力的补充模块。
- `branch_pressure.py`：偏分支行为的补充模块。
- `manager.py`：模块注册和统一访问入口。

## 设计原则

- 模块文件不负责跑 benchmark，也不直接写 CSV。
- 模块只描述“如何生成代码”和“有哪些参数”。
- 公共调度、编译、运行逻辑都放在 `generator/`。

## 修改建议

- 新增模块时，先在这里实现规则，再通过 `module_runs` 或 `tools` 做单模块与组合验证。
- 能线性相加、能稳定复现的数据维度，才适合进入模块库和拟合流程。
