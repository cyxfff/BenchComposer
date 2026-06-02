# Fetch Pressure Linearity Report

## Conclusion

- 新增模块 `fetch_pressure` 已接入生成、suite、label、candidate pool 和 validation 链路。
- 通过倍率验证的可入库子方向是 `hot-hit fetch + hot-hit data burst`。
- 对这类模块，`instructions / br_retired / br_mis_pred / l1d_cache` 是主信号；其余 miss 类计数在 count=1 时低于 `1 MPKI` 的，按噪声地板处理，不作为入库判据。
- 在这个判据下，下面 3 个 case 都满足随 `count=1/2/4/8` 近似成倍增长。

## Accepted Cases

### `fpress_b128_d1_bp2_s16_a512_r1_lin_n512_p1_np512`

| metric | x1 | x2 ratio | x4 ratio | x8 ratio |
| --- | ---: | ---: | ---: | ---: |
| `instructions:u` | 4020110 | 1.995 | 3.984 | 7.961 |
| `br_retired:u` | 651999 | 1.992 | 3.977 | 7.946 |
| `br_mis_pred:u` | 125279 | 1.974 | 3.938 | 7.865 |
| `l1d_cache:u` | 1180730 | 1.989 | 3.965 | 7.924 |

低于噪声阈值、未作为入库判据的计数：`l1i_cache_refill:u`=0.195 MPKI, `l1d_cache_refill:u`=0.053 MPKI, `l1d_tlb_refill:u`=0.015 MPKI, `l2d_cache_refill:u`=0.289 MPKI, `ll_cache_miss:u`=0.012 MPKI

### `fpress_b128_d1_bp4_s16_a512_r1_lin_n512_p1_np512`

| metric | x1 | x2 ratio | x4 ratio | x8 ratio |
| --- | ---: | ---: | ---: | ---: |
| `instructions:u` | 2414251 | 1.994 | 3.981 | 7.955 |
| `br_retired:u` | 545219 | 1.994 | 3.981 | 7.956 |
| `br_mis_pred:u` | 75293 | 1.972 | 3.933 | 7.854 |
| `l1d_cache:u` | 708481 | 1.990 | 3.970 | 7.924 |

低于噪声阈值、未作为入库判据的计数：`l1i_cache_refill:u`=0.350 MPKI, `l1d_cache_refill:u`=0.090 MPKI, `l1d_tlb_refill:u`=0.026 MPKI, `l2d_cache_refill:u`=0.525 MPKI, `ll_cache_miss:u`=0.022 MPKI

### `fpress_b256_d1_bp2_s16_a2048_r1_lin_n512_p1_np512`

| metric | x1 | x2 ratio | x4 ratio | x8 ratio |
| --- | ---: | ---: | ---: | ---: |
| `instructions:u` | 5409304 | 1.997 | 3.992 | 7.980 |
| `br_retired:u` | 775599 | 1.996 | 3.987 | 7.969 |
| `br_mis_pred:u` | 152083 | 1.986 | 3.967 | 7.928 |
| `l1d_cache:u` | 2015291 | 1.996 | 3.985 | 7.969 |

低于噪声阈值、未作为入库判据的计数：`l1i_cache_refill:u`=0.244 MPKI, `l1d_cache_refill:u`=0.041 MPKI, `l1d_tlb_refill:u`=0.011 MPKI, `l2d_cache_refill:u`=0.290 MPKI, `ll_cache_miss:u`=0.004 MPKI

