# Trial 044

## Summary

- status: ok
- elapsed_seconds: 7.195
- max_abs_rel_error: 102.023412
- mean_abs_rel_error: 7.871757
- stable_max_abs_rel_error: 102.023412
- stable_mean_abs_rel_error: 7.349689
- stable_metric_min_predicted: 1000.0
- raw_output: `experiments/hot_fetch_combo_linearity/output/raw/trial_044.txt`

## Modules

  idx | module              | case                                                         | repeat_count | source                           
  ----+---------------------+--------------------------------------------------------------+--------------+----------------------------------
  1   | fetch_pressure      | fpress_b128_d1_bp4_s16_a512_r1_lin_n512_p1_np512             | 100          | augmented_module_library.csv#7698
  2   | fetch_amplifier     | fetch_b64_d1_bp2_s16_r1_hot_4k_nstr_n512_p1_np512_l4_sn1     | 100          | augmented_module_library.csv#424 
  3   | hot_region_loop     | hot_b64_bp2_r1_cold_1m_nstr_n131072_p256_np512_l2_sn1        | 100          | augmented_module_library.csv#78  
  4   | cold_block_sequence | cold_b10000_d4_linear_cold_128k_nstr_n16384_p32_np512_l3_sn8 | 100          | augmented_module_library.csv#4969

## Predicted Sum vs Measured Combo

  metric             | predicted_sum   | measured        | delta          | rel_error 
  -------------------+-----------------+-----------------+----------------+-----------
  instructions:u     | 22480868.623919 | 22490565.000000 | 9696.376081    | +0.04%    
  br_retired:u       | 1639250.372661  | 1640861.000000  | 1610.627339    | +0.10%    
  br_mis_pred:u      | 268435.115989   | 270198.000000   | 1762.884011    | +0.66%    
  l1i_cache:u        | 6117884.039638  | 6053928.000000  | -63956.039638  | -1.05%    
  l1i_cache_refill:u | 21114.783144    | 2175317.000000  | 2154202.216856 | +10202.34%
  l1d_cache:u        | 4456799.431990  | 4458297.000000  | 1497.568010    | +0.03%    
  l1d_cache_refill:u | 319141.887070   | 292800.000000   | -26341.887070  | -8.25%    
  l1d_tlb:u          | 4567126.030460  | 4567767.000000  | 640.969540     | +0.01%    
  l1d_tlb_refill:u   | 8051.754158     | 8184.000000     | 132.245842     | +1.64%    
  l2d_cache:u        | 13756485.891751 | 13847301.000000 | 90815.108249   | +0.66%    
  l2d_cache_refill:u | 2691595.165809  | 2737827.000000  | 46231.834191   | +1.72%    
  l2d_tlb:u          | 8056.003603     | 8271.000000     | 214.996397     | +2.67%    
  l2d_tlb_refill:u   | 11.865981       | 192.000000      | 180.134019     | +1518.07% 
  ll_cache:u         | 579374.953737   | 569034.000000   | -10340.953737  | -1.78%    
  ll_cache_miss:u    | 38501.556290    | 12088.000000    | -26413.556290  | -68.60%   
