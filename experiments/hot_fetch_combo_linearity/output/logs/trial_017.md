# Trial 017

## Summary

- status: ok
- elapsed_seconds: 3.594
- max_abs_rel_error: 31727.511038
- mean_abs_rel_error: 2144.715465
- stable_max_abs_rel_error: 0.705100
- stable_mean_abs_rel_error: 0.204807
- stable_metric_min_predicted: 1000.0
- raw_output: `experiments/hot_fetch_combo_linearity/output/raw/trial_017.txt`

## Modules

  idx | module          | case                                                            | repeat_count | source                           
  ----+-----------------+-----------------------------------------------------------------+--------------+----------------------------------
  1   | hot_region_loop | hot_b64_bp3_r1_cold_1m_rand_n131072_p256_np512_l1               | 100          | augmented_module_library.csv#196 
  2   | hot_region_loop | hot_b64_bp3_r1_cold_512k_nstr_n65536_p128_np512_l2_sn16         | 100          | augmented_module_library.csv#161 
  3   | hot_region_loop | hot_b64_bp2_r1_cold_128k_nstr_n16384_p32_np512_l0_sn8           | 100          | augmented_module_library.csv#22  
  4   | fetch_amplifier | fetch_b128_d4_bp2_s16_r1_cold_1m_nstr_n131072_p256_np512_l3_sn4 | 100          | augmented_module_library.csv#2078

## Predicted Sum vs Measured Combo

  metric             | predicted_sum | measured      | delta         | rel_error   
  -------------------+---------------+---------------+---------------+-------------
  instructions:u     | 624320.404000 | 634731.000000 | 10410.596000  | +1.67%      
  br_retired:u       | 100903.978000 | 102659.000000 | 1755.022000   | +1.74%      
  br_mis_pred:u      | 3036.371000   | 3549.000000   | 512.629000    | +16.88%     
  l1i_cache:u        | 120958.706000 | 126199.000000 | 5240.294000   | +4.33%      
  l1i_cache_refill:u | 0.042580      | 1351.000000   | 1350.957420   | +3172751.10%
  l1d_cache:u        | 80875.030000  | 83758.000000  | 2882.970000   | +3.56%      
  l1d_cache_refill:u | 10669.744000  | 12280.000000  | 1610.256000   | +15.09%     
  l1d_tlb:u          | 90068.473000  | 94294.000000  | 4225.527000   | +4.69%      
  l1d_tlb_refill:u   | 6671.831000   | 6837.000000   | 165.169000    | +2.48%      
  l2d_cache:u        | 193474.218000 | 164895.000000 | -28579.218000 | -14.77%     
  l2d_cache_refill:u | 31230.499000  | 51854.000000  | 20623.501000  | +66.04%     
  l2d_tlb:u          | 6678.320000   | 6869.000000   | 190.680000    | +2.86%      
  l2d_tlb_refill:u   | 0.924000      | 408.000000    | 407.076000    | +44055.84%  
  ll_cache:u         | 31222.529000  | 50465.000000  | 19242.471000  | +61.63%     
  ll_cache_miss:u    | 1059.762000   | 1807.000000   | 747.238000    | +70.51%     
