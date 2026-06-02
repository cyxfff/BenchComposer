# data_pressure Linearity Check

## Module

`data_pressure` is an independent pointer-chase data module. It has a small fixed code body and scales by:

- `access_count`: pointer loads per module call
- `region_reps`: repeat count per outer iteration
- `data_pages` / `data_nodes_per_page` / `data_mode`: data footprint and traversal order

## Count Scaling Probe

Probe configuration:

- `data_pages=32768`
- `data_pool_nodes=32768`
- `data_nodes_per_page=1`
- `data_mode=page_stride`
- `data_stride_pages=65`
- `access_count=4096`
- `region_reps=count`
- `iters=100`
- `warmup_iters=10`
- `allocator=arena`
- `advice=nohugepage`
- `prefault=1`

| count | instructions | l1d_refill | l1d_tlb_refill | l2d_refill | l2d_tlb_refill | ll_cache | ll_miss |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 1.000x | 1.000x | 1.000x | 1.000x | 1.000x | 1.000x | 1.000x |
| 2 | 1.984x | 2.002x | 1.999x | 1.985x | 1.999x | 1.991x | 1.992x |
| 4 | 3.951x | 4.002x | 3.999x | 3.950x | 3.999x | 3.972x | 3.979x |
| 8 | 7.887x | 8.006x | 7.997x | 7.890x | 7.998x | 7.947x | 7.962x |

Conclusion: the measured D-side and LL metrics scale close to count, so this qualifies as a repeat-scalable module under the current rule.

## Fitting Outcome

With `fit/settings/fit_config.json` pointed at `output/augmented_module_library.csv` and `active_target=gromacs_stmv_28M_np1`, the quick solver run selected:

- `cold_b1000_d1_linear_hot_4k_nstr_n512_p1_np512_l4_sn1`
- `cold_b2500_d1_linear_dtlb_128m_pstr_n32768_p32768_np1_l1_sp1`
- `dpress_a16384_r1_lin_n512_p1_np512`

The fit is still not feasible at 1% tolerance. The best integer plan has:

- `ll_cache_miss:u` error: 2.94%
- `l2d_cache_refill:u` error: 29.28%
- `l1d_tlb_refill:u` error: 45.98%
- `instructions:u` error: 78.14%
- `br_retired:u` error: 90.25%

So `data_pressure` improves the module basis for D-side pressure, but the current library still lacks a linearly scalable module family for the remaining instruction/branch/I-side shape.
