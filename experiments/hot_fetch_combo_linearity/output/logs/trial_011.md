# Trial 011

## Summary

- status: ok
- elapsed_seconds: 4.351
- max_abs_rel_error: 102.169206
- mean_abs_rel_error: 6.900245
- stable_max_abs_rel_error: 102.169206
- stable_mean_abs_rel_error: 6.900245
- stable_metric_min_predicted: 1000.0
- raw_output: `experiments/hot_fetch_combo_linearity/output/raw/trial_011.txt`

## Modules

  idx | module              | case                                                            | repeat_count | source                           
  ----+---------------------+-----------------------------------------------------------------+--------------+----------------------------------
  1   | cold_block_sequence | cold_b2500_d2_linear_hot_4k_nstr_n512_p1_np512_l2_sn1           | 100          | augmented_module_library.csv#2732
  2   | fetch_amplifier     | fetch_b128_d4_bp4_s16_r1_cold_1m_rand_n131072_p256_np512_l2     | 100          | augmented_module_library.csv#2192
  3   | hot_region_loop     | hot_b64_bp3_r1_dtlb_128m_rand_n32768_p32768_np1_l2              | 100          | augmented_module_library.csv#207 
  4   | fetch_amplifier     | fetch_b64_d2_bp4_s16_r1_cold_512k_nstr_n65536_p128_np512_l2_sn8 | 100          | augmented_module_library.csv#895 

## Predicted Sum vs Measured Combo

  metric             | predicted_sum  | measured       | delta         | rel_error 
  -------------------+----------------+----------------+---------------+-----------
  instructions:u     | 6426004.992400 | 6436700.000000 | 10695.007600  | +0.17%    
  br_retired:u       | 632720.555221  | 634499.000000  | 1778.444779   | +0.28%    
  br_mis_pred:u      | 130727.994538  | 132079.000000  | 1351.005462   | +1.03%    
  l1i_cache:u        | 2311778.294970 | 2265407.000000 | -46371.294970 | -2.01%    
  l1i_cache_refill:u | 4941.319403    | 509792.000000  | 504850.680597 | +10216.92%
  l1d_cache:u        | 1225084.967032 | 1228201.000000 | 3116.032968   | +0.25%    
  l1d_cache_refill:u | 41763.736467   | 47562.000000   | 5798.263533   | +13.88%   
  l1d_tlb:u          | 1312684.944640 | 1335973.000000 | 23288.055360  | +1.77%    
  l1d_tlb_refill:u   | 35969.865615   | 36347.000000   | 377.134385    | +1.05%    
  l2d_cache:u        | 735455.860525  | 768938.000000  | 33482.139475  | +4.55%    
  l2d_cache_refill:u | 133759.657461  | 163440.000000  | 29680.342539  | +22.19%   
  l2d_tlb:u          | 35985.041589   | 36438.000000   | 452.958411    | +1.26%    
  l2d_tlb_refill:u   | 12821.195298   | 13278.000000   | 456.804702    | +3.56%    
  ll_cache:u         | 68631.671577   | 85498.000000   | 16866.328423  | +24.58%   
  ll_cache_miss:u    | 27172.521550   | 42623.000000   | 15450.478450  | +56.86%   
