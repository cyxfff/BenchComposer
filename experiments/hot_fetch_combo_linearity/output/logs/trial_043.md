# Trial 043

## Summary

- status: ok
- elapsed_seconds: 3.056
- max_abs_rel_error: 33488.351744
- mean_abs_rel_error: 2263.164801
- stable_max_abs_rel_error: 1.388162
- stable_mean_abs_rel_error: 0.299900
- stable_metric_min_predicted: 1000.0
- raw_output: `experiments/hot_fetch_combo_linearity/output/raw/trial_043.txt`

## Modules

  idx | module          | case                                                            | repeat_count | source                           
  ----+-----------------+-----------------------------------------------------------------+--------------+----------------------------------
  1   | hot_region_loop | hot_b64_bp4_r1_cold_128k_nstr_n16384_p32_np512_l3_sn8           | 100          | augmented_module_library.csv#244 
  2   | hot_region_loop | hot_b64_bp2_r1_cold_1m_nstr_n131072_p256_np512_l2_sn8           | 100          | augmented_module_library.csv#80  
  3   | fetch_amplifier | fetch_b128_d4_bp1_s16_r1_cold_128k_nstr_n16384_p32_np512_l4_sn1 | 100          | augmented_module_library.csv#1926
  4   | hot_region_loop | hot_b64_bp4_r1_cold_128k_nstr_n16384_p32_np512_l4_sn16          | 100          | augmented_module_library.csv#249 

## Predicted Sum vs Measured Combo

  metric             | predicted_sum | measured      | delta        | rel_error   
  -------------------+---------------+---------------+--------------+-------------
  instructions:u     | 677520.309000 | 687835.000000 | 10314.691000 | +1.52%      
  br_retired:u       | 101303.972000 | 103047.000000 | 1743.028000  | +1.72%      
  br_mis_pred:u      | 3024.415000   | 3571.000000   | 546.585000   | +18.07%     
  l1i_cache:u        | 127284.580000 | 132988.000000 | 5703.420000  | +4.48%      
  l1i_cache_refill:u | 0.042730      | 1431.000000   | 1430.957270  | +3348835.17%
  l1d_cache:u        | 132855.928000 | 135667.000000 | 2811.072000  | +2.12%      
  l1d_cache_refill:u | 9420.010000   | 10075.000000  | 654.990000   | +6.95%      
  l1d_tlb:u          | 136444.693000 | 141011.000000 | 4566.307000  | +3.35%      
  l1d_tlb_refill:u   | 1422.736000   | 1789.000000   | 366.264000   | +25.74%     
  l2d_cache:u        | 213850.379000 | 219166.000000 | 5315.621000  | +2.49%      
  l2d_cache_refill:u | 10618.626000  | 25359.000000  | 14740.374000 | +138.82%    
  l2d_tlb:u          | 1423.109000   | 1824.000000   | 400.891000   | +28.17%     
  l2d_tlb_refill:u   | 0.332000      | 151.000000    | 150.668000   | +45381.93%  
  ll_cache:u         | 10614.137000  | 24036.000000  | 13421.863000 | +126.45%    
  ll_cache_miss:u    | 236.105000    | 638.000000    | 401.895000   | +170.22%    
