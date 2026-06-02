# analysis

这个目录负责对已跑出的模块库做结构化分析，不负责生成新的候选库 CSV。

## 当前内容

- `analyze_module_space.py`：对候选库做清洗后的模块空间分析，包括 shape cluster、维度覆盖、代表性残差。
- `case_similarity.py`：case 相似度分析辅助函数。
- `reduction.py`：降维/表示压缩辅助函数。

## 输入与输出

输入通常是：

- `result.csv`
- `output/augmented_module_library.csv`
- 当前的 target / fit 配置

输出通常是：

- cluster 结果
- family summary
- residual / coverage 报告
- JSON/Markdown 诊断文件

这些输出用于“理解模块库缺了什么”，而不是直接替代原始候选库。

## 和拟合的关系

`analysis/` 先回答：

- 当前模块库有哪些形状簇？
- 哪些维度已经覆盖？
- target 剩下哪些残差最难补？

`fit/` 再回答：

- 在已有候选上怎样找稀疏组合去逼近 target？
