# Trial 069

## Summary

- status: ok
- elapsed_seconds: 3.087
- max_abs_rel_error: 1917.192170
- mean_abs_rel_error: 137.516638
- stable_max_abs_rel_error: 1.210919
- stable_mean_abs_rel_error: 0.377515
- stable_metric_min_predicted: 1000.0
- raw_output: `experiments/hot_fetch_combo_linearity/output/raw/trial_069.txt`

## Modules

  idx | module          | case                                                           | repeat_count | source                           
  ----+-----------------+----------------------------------------------------------------+--------------+----------------------------------
  1   | fetch_amplifier | fetch_b64_d1_bp4_s16_r1_hot_16k_rand_n1024_p2_np512_l0         | 100          | augmented_module_library.csv#540 
  2   | fetch_amplifier | fetch_b64_d1_bp1_s16_r1_cold_1m_nstr_n131072_p256_np512_l2_sn4 | 100          | augmented_module_library.csv#394 
  3   | hot_region_loop | hot_b64_bp2_r1_cold_512k_nstr_n65536_p128_np512_l2_sn4         | 100          | augmented_module_library.csv#54  
  4   | fetch_pressure  | fpress_b128_d1_bp2_s16_a512_r1_lin_n512_p1_np512               | 100          | augmented_module_library.csv#7697

## Predicted Sum vs Measured Combo

  metric             | predicted_sum | measured      | delta         | rel_error  
  -------------------+---------------+---------------+---------------+------------
  instructions:u     | 888626.353000 | 898453.000000 | 9826.647000   | +1.11%     
  br_retired:u       | 151602.896000 | 153249.000000 | 1646.104000   | +1.09%     
  br_mis_pred:u      | 24242.799000  | 26382.000000  | 2139.201000   | +8.82%     
  l1i_cache:u        | 361064.963000 | 382218.000000 | 21153.037000  | +5.86%     
  l1i_cache_refill:u | 0.799190      | 1533.000000   | 1532.200810   | +191719.22%
  l1d_cache:u        | 213409.151000 | 217767.000000 | 4357.849000   | +2.04%     
  l1d_cache_refill:u | 1925.937000   | 3974.000000   | 2048.063000   | +106.34%   
  l1d_tlb:u          | 287205.386000 | 294571.000000 | 7365.614000   | +2.56%     
  l1d_tlb_refill:u   | 272.272000    | 451.000000    | 178.728000    | +65.64%    
  l2d_cache:u        | 67870.836000  | 52585.000000  | -15285.836000 | -22.52%    
  l2d_cache_refill:u | 8205.187000   | 18141.000000  | 9935.813000   | +121.09%   
  l2d_tlb:u          | 274.294000    | 483.000000    | 208.706000    | +76.09%    
  l2d_tlb_refill:u   | 0.914000      | 113.000000    | 112.086000    | +12263.24% 
  ll_cache:u         | 8119.187000   | 16732.000000  | 8612.813000   | +106.08%   
  ll_cache_miss:u    | 31.496000     | 590.000000    | 558.504000    | +1773.25%  
