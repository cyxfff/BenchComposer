# 单模块 offline 结果分析

生成时间：2026-05-17

## 解析结果

- 输入日志数：9125
- 解析成功：9124
- 解析失败：1
- CSV：`offline_run_single_module/result.csv`
- JSON：`offline_run_single_module/result.json`
- analyze 日志：`offline_run_single_module/analyze.log`

唯一失败 case：

- `7874_main_b16000_d2_lin_dtlb_512m_rnd_n131072_p131072_np1_l4_r1000`
- 原因：benchmark 在等待 `PROXYBENCH_READY` 时超时，导致没有拿到 `instructions:u`
- 建议：先从拟合/筛选里排除该 case；如果这个 512MB DTLB random 场景必须保留，需要单独重跑并提高 ready timeout 或降低该 case 的规模。

## case 分布

| module | count |
| --- | ---: |
| cold_block_sequence | 5500 |
| fetch_amplifier | 2250 |
| hot_region_loop | 375 |
| itlb | 1000 |

## counter 有效率

这次运行的 `run.sh` 把所有 Linux perf event 放在同一个 group 里。解析器已经兼容该格式，但 perf 对一个 group 中过多 event 会产生 `<not counted>`，所以 data/LL 侧 counter 有缺失。

| metric | valid / ok | rate |
| --- | ---: | ---: |
| cpu-cycles:u | 9124 / 9124 | 100.0% |
| instructions:u | 9124 / 9124 | 100.0% |
| br_retired:u | 9124 / 9124 | 100.0% |
| br_mis_pred:u | 9124 / 9124 | 100.0% |
| l1i_cache:u | 9124 / 9124 | 100.0% |
| l1i_cache_refill:u | 9124 / 9124 | 100.0% |
| l1i_tlb:u | 9124 / 9124 | 100.0% |
| l1i_tlb_refill:u | 9124 / 9124 | 100.0% |
| l2i_cache:u | 9124 / 9124 | 100.0% |
| l2i_cache_refill:u | 9124 / 9124 | 100.0% |
| l2i_tlb:u | 9124 / 9124 | 100.0% |
| l2i_tlb_refill:u | 9124 / 9124 | 100.0% |
| l1d_cache:u | 9124 / 9124 | 100.0% |
| l1d_cache_refill:u | 8538 / 9124 | 93.6% |
| l1d_tlb:u | 7964 / 9124 | 87.3% |
| l1d_tlb_refill:u | 7605 / 9124 | 83.4% |
| l2d_cache:u | 7335 / 9124 | 80.4% |
| l2d_cache_refill:u | 7145 / 9124 | 78.3% |
| l2d_tlb:u | 7040 / 9124 | 77.2% |
| l2d_tlb_refill:u | 6983 / 9124 | 76.5% |
| ll_cache:u | 6931 / 9124 | 76.0% |
| ll_cache_miss:u | 6908 / 9124 | 75.7% |

后续 `run_linux.sh` 已改成 2 组 event，重新跑时 data/LL 侧缺失率应明显降低。

## 模块中位数

| module | count | ipc | instructions | l1i_refill_mpki | l1i_tlb_refill_mpki | l2i_refill_mpki | l2i_tlb_refill_mpki | l1d_refill_mpki |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| cold_block_sequence | 5499 | 0.2701 | 1918013419 | 91.2254 | 1.4596 | 87.5429 | 0.0004 | 16.0019 |
| fetch_amplifier | 2250 | 0.7846 | 22191015 | 0.0409 | 0.0021 | 0.0333 | 0.0013 | 7.5976 |
| hot_region_loop | 375 | 1.0015 | 11915273 | 0.0537 | 0.0038 | 0.0464 | 0.0016 | 42.9134 |
| itlb | 1000 | 0.0979 | 369091563.5 | 125.1044 | 40.5140 | 124.2831 | 24.1427 | 5.2463 |

## 初步结论

- instruction 侧指标完整，可以直接用于 I-cache / I-TLB 方向的初筛、拟合和组合校验。
- data/LL 侧指标存在缺失；如果后续要用 D-cache / D-TLB / LLC 作为强约束，建议用已经修正的 2 组 event runner 重新跑一次。
- `case_similarity` 粗筛在 100 count bucket 下找到约 535 个潜在近重复 case，可作为后续减少 sweep 规模的参考，但由于 data 侧缺失，这个结论暂时只适合做粗筛。
