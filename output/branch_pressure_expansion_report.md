# Branch Pressure Expansion Report

## Conclusion

- `branch_pressure` 目前只有早先的冷大工作集方向勉强接近“可线性放大”。
- 本轮尝试的 16K hot / 128K node-stride / 16K page-stride 变体，都会在一个或多个关键计数上偏离按 `count` 成倍增长。
- 按当前规则，这些变体不能作为新的有效模块收入候选库。

## Scaling Checks

### 4K hot linear (rejected)

| metric | x1 | x2 ratio | x4 ratio | x8 ratio |
| --- | ---: | ---: | ---: | ---: |
| `instructions:u` | 3133154 | 1.993 | 3.979 | 7.950 |
| `br_retired:u` | 271010 | 1.982 | 3.945 | 7.871 |
| `l1i_cache_refill:u` | 745 | 1.026 | 1.009 | 1.109 |
| `l1d_cache:u` | 2071153 | 1.995 | 3.987 | 7.967 |
| `l1d_cache_refill:u` | 179 | 0.939 | 0.961 | 1.106 |
| `l2d_cache_refill:u` | 1002 | 1.035 | 1.033 | 1.158 |
| `ll_cache_miss:u` | 106 | 2.038 | 2.236 | 2.519 |

明显失配指标：`l1i_cache_refill:u` (86.1%), `l1d_cache_refill:u` (86.2%), `l2d_cache_refill:u` (85.5%), `ll_cache_miss:u` (68.5%)

### 128K node-stride 16K code (rejected)

| metric | x1 | x2 ratio | x4 ratio | x8 ratio |
| --- | ---: | ---: | ---: | ---: |
| `instructions:u` | 1040169 | 1.992 | 3.976 | 7.944 |
| `br_retired:u` | 208583 | 1.992 | 3.974 | 7.940 |
| `l1i_cache_refill:u` | 870 | 0.940 | 0.987 | 1.108 |
| `l1d_cache:u` | 210976 | 1.983 | 3.949 | 7.885 |
| `l1d_cache_refill:u` | 14584 | 1.942 | 3.767 | 9.069 |
| `l1d_tlb_refill:u` | 2156 | 1.976 | 2.392 | 4.763 |
| `l2d_cache_refill:u` | 4007 | 1.105 | 1.127 | 1.072 |
| `ll_cache_miss:u` | 604 | 0.523 | 0.278 | 0.305 |

明显失配指标：`l1i_cache_refill:u` (86.1%), `l1d_tlb_refill:u` (40.5%), `l2d_cache_refill:u` (86.6%), `ll_cache_miss:u` (96.2%)

### 32M page-stride 16K code (rejected)

| metric | x1 | x2 ratio | x4 ratio | x8 ratio |
| --- | ---: | ---: | ---: | ---: |
| `instructions:u` | 471513 | 1.986 | 3.957 | 7.899 |
| `br_retired:u` | 104800 | 1.987 | 3.960 | 7.906 |
| `l1i_cache_refill:u` | 910 | 1.065 | 1.088 | 1.280 |
| `l1d_cache:u` | 55617 | 1.945 | 3.844 | 7.626 |
| `l1d_cache_refill:u` | 51147 | 2.003 | 4.003 | 8.008 |
| `l1d_tlb_refill:u` | 51511 | 1.999 | 3.999 | 7.997 |
| `l2d_cache_refill:u` | 108036 | 1.956 | 3.873 | 7.700 |
| `ll_cache_miss:u` | 60484 | 1.521 | 2.497 | 4.167 |

明显失配指标：`l1i_cache_refill:u` (84.0%), `ll_cache_miss:u` (47.9%)

