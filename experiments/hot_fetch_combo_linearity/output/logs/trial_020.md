# Trial 020

## Summary

- status: ok
- elapsed_seconds: 3.757
- max_abs_rel_error: 32882.325966
- mean_abs_rel_error: 2279.790497
- stable_max_abs_rel_error: 0.964315
- stable_mean_abs_rel_error: 0.199425
- stable_metric_min_predicted: 1000.0
- raw_output: `experiments/hot_fetch_combo_linearity/output/raw/trial_020.txt`

## Modules

  idx | module          | case                                                             | repeat_count | source                           
  ----+-----------------+------------------------------------------------------------------+--------------+----------------------------------
  1   | hot_region_loop | hot_b64_bp2_r1_cold_512k_nstr_n65536_p128_np512_l3_sn4           | 100          | augmented_module_library.csv#58  
  2   | fetch_amplifier | fetch_b128_d4_bp2_s16_r1_cold_512k_nstr_n65536_p128_np512_l1_sn4 | 100          | augmented_module_library.csv#2045
  3   | hot_region_loop | hot_b64_bp4_r1_cold_1m_nstr_n131072_p256_np512_l2_sn4            | 100          | augmented_module_library.csv#289 
  4   | hot_region_loop | hot_b64_bp2_r1_cold_1m_rand_n131072_p256_np512_l2                | 100          | augmented_module_library.csv#92  

## Predicted Sum vs Measured Combo

  metric             | predicted_sum | measured      | delta         | rel_error   
  -------------------+---------------+---------------+---------------+-------------
  instructions:u     | 626320.686570 | 636525.000000 | 10204.313430  | +1.63%      
  br_retired:u       | 101304.050195 | 103031.000000 | 1726.949805   | +1.70%      
  br_mis_pred:u      | 3021.076117   | 3568.000000   | 546.923883    | +18.10%     
  l1i_cache:u        | 121044.170429 | 126989.000000 | 5944.829571   | +4.91%      
  l1i_cache_refill:u | 0.041298      | 1358.000000   | 1357.958702   | +3288232.60%
  l1d_cache:u        | 81475.526645  | 84392.000000  | 2916.473355   | +3.58%      
  l1d_cache_refill:u | 15318.408106  | 16860.000000  | 1541.591894   | +10.06%     
  l1d_tlb:u          | 96410.733280  | 99863.000000  | 3452.266720   | +3.58%      
  l1d_tlb_refill:u   | 12009.352162  | 12065.000000  | 55.647838     | +0.46%      
  l2d_cache:u        | 155769.859471 | 143825.000000 | -11944.859471 | -7.67%      
  l2d_cache_refill:u | 24578.546899  | 48280.000000  | 23701.453101  | +96.43%     
  l2d_tlb:u          | 12017.281554  | 12093.000000  | 75.718446     | +0.63%      
  l2d_tlb_refill:u   | 0.345163      | 452.000000    | 451.654837    | +130852.78% 
  ll_cache:u         | 24573.410923  | 46823.000000  | 22249.589077  | +90.54%     
  ll_cache_miss:u    | 772.575899    | 3562.000000   | 2789.424101   | +361.06%    
