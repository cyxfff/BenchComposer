# Trial 066

## Summary

- status: ok
- elapsed_seconds: 4.823
- max_abs_rel_error: 98.371933
- mean_abs_rel_error: 7.059452
- stable_max_abs_rel_error: 98.371933
- stable_mean_abs_rel_error: 7.128951
- stable_metric_min_predicted: 1000.0
- raw_output: `experiments/hot_fetch_combo_linearity/output/raw/trial_066.txt`

## Modules

  idx | module          | case                                                     | repeat_count | source                           
  ----+-----------------+----------------------------------------------------------+--------------+----------------------------------
  1   | hot_region_loop | hot_b64_bp3_r1_cold_512k_nstr_n65536_p128_np512_l0_sn1   | 100          | augmented_module_library.csv#150 
  2   | itlb            | itlb_f2048_l1_r1_cold_512k_nstr_n65536_p128_np512_l3_sn1 | 100          | augmented_module_library.csv#7302
  3   | hot_region_loop | hot_b64_bp4_r1_cold_512k_nstr_n65536_p128_np512_l3_sn16  | 100          | augmented_module_library.csv#270 
  4   | hot_region_loop | hot_b64_bp3_r1_cold_1m_nstr_n131072_p256_np512_l3_sn8    | 5000         | augmented_module_library.csv#189 

## Predicted Sum vs Measured Combo

  metric             | predicted_sum   | measured        | delta         | rel_error
  -------------------+-----------------+-----------------+---------------+----------
  instructions:u     | 10490568.084347 | 10422419.000000 | -68149.084347 | -0.65%   
  br_retired:u       | 1283391.000494  | 1265475.000000  | -17916.000494 | -1.40%   
  br_mis_pred:u      | 74.649346       | 529.000000      | 454.350654    | +608.65% 
  l1i_cache:u        | 1361916.916604  | 1347961.000000  | -13955.916604 | -1.02%   
  l1i_cache_refill:u | 6153.176082     | 611453.000000   | 605299.823918 | +9837.19%
  l1d_cache:u        | 1699536.537636  | 1668244.000000  | -31292.537636 | -1.84%   
  l1d_cache_refill:u | 121530.846847   | 122795.000000   | 1264.153153   | +1.04%   
  l1d_tlb:u          | 1747816.957645  | 1715835.000000  | -31981.957645 | -1.83%   
  l1d_tlb_refill:u   | 19949.013499    | 20108.000000    | 158.986501    | +0.80%   
  l2d_cache:u        | 5055198.997062  | 5296253.000000  | 241054.002938 | +4.77%   
  l2d_cache_refill:u | 1423631.410733  | 1462926.000000  | 39294.589267  | +2.76%   
  l2d_tlb:u          | 19957.032255    | 20144.000000    | 186.967745    | +0.94%   
  l2d_tlb_refill:u   | 1313.759140     | 1738.000000     | 424.240860    | +32.29%  
  ll_cache:u         | 805363.455603   | 846983.000000   | 41619.544397  | +5.17%   
  ll_cache_miss:u    | 12950.354879    | 1446.000000     | -11504.354879 | -88.83%  
