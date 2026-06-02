# Trial 032

## Summary

- status: ok
- elapsed_seconds: 2.758
- max_abs_rel_error: 2183.303719
- mean_abs_rel_error: 148.764110
- stable_max_abs_rel_error: 0.353137
- stable_mean_abs_rel_error: 0.078430
- stable_metric_min_predicted: 1000.0
- raw_output: `experiments/hot_fetch_combo_linearity/output/raw/trial_032.txt`

## Modules

  idx | module          | case                                                         | repeat_count | source                           
  ----+-----------------+--------------------------------------------------------------+--------------+----------------------------------
  1   | hot_region_loop | hot_b64_bp2_r1_cold_512k_nstr_n65536_p128_np512_l1_sn1       | 100          | augmented_module_library.csv#49  
  2   | fetch_pressure  | fpress_b128_d1_bp2_s16_a512_r1_lin_n512_p1_np512             | 100          | augmented_module_library.csv#7697
  3   | fetch_amplifier | fetch_b128_d2_bp2_s16_r1_dtlb_128m_rand_n32768_p32768_np1_l0 | 100          | augmented_module_library.csv#1780
  4   | hot_region_loop | hot_b64_bp2_r1_cold_128k_nstr_n16384_p32_np512_l1_sn1        | 100          | augmented_module_library.csv#24  

## Predicted Sum vs Measured Combo

  metric             | predicted_sum | measured      | delta        | rel_error  
  -------------------+---------------+---------------+--------------+------------
  instructions:u     | 908726.943187 | 918608.000000 | 9881.056813  | +1.09%     
  br_retired:u       | 145503.019052 | 147156.000000 | 1652.980948  | +1.14%     
  br_mis_pred:u      | 18529.983819  | 19889.000000  | 1359.016181  | +7.33%     
  l1i_cache:u        | 318848.032321 | 338352.000000 | 19503.967679 | +6.12%     
  l1i_cache_refill:u | 0.800255      | 1748.000000   | 1747.199745  | +218330.37%
  l1d_cache:u        | 168125.992667 | 170998.000000 | 2872.007333  | +1.71%     
  l1d_cache_refill:u | 466.933974    | 919.000000    | 452.066026   | +96.82%    
  l1d_tlb:u          | 206920.679825 | 211482.000000 | 4561.320175  | +2.20%     
  l1d_tlb_refill:u   | 32.743800     | 191.000000    | 158.256200   | +483.32%   
  l2d_cache:u        | 4822.868314   | 6526.000000   | 1703.131686  | +35.31%    
  l2d_cache_refill:u | 369.609201    | 3452.000000   | 3082.390799  | +833.96%   
  l2d_tlb:u          | 34.728905     | 220.000000    | 185.271095   | +533.48%   
  l2d_tlb_refill:u   | 0.761050      | 15.000000     | 14.238950    | +1870.96%  
  ll_cache:u         | 284.437444    | 2153.000000   | 1868.562556  | +656.93%   
  ll_cache_miss:u    | 10.637509     | 41.000000     | 30.362491    | +285.43%   
