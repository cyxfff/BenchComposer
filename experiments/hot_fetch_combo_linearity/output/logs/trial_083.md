# Trial 083

## Summary

- status: ok
- elapsed_seconds: 2.988
- max_abs_rel_error: 16561.924106
- mean_abs_rel_error: 1104.246378
- stable_max_abs_rel_error: 0.450428
- stable_mean_abs_rel_error: 0.126541
- stable_metric_min_predicted: 1000.0
- raw_output: `experiments/hot_fetch_combo_linearity/output/raw/trial_083.txt`

## Modules

  idx | module          | case                                                         | repeat_count | source                           
  ----+-----------------+--------------------------------------------------------------+--------------+----------------------------------
  1   | fetch_amplifier | fetch_b128_d4_bp2_s16_r1_cold_512k_rand_n65536_p128_np512_l0 | 100          | augmented_module_library.csv#2060
  2   | hot_region_loop | hot_b64_bp4_r1_cold_1m_nstr_n131072_p256_np512_l0_sn1        | 100          | augmented_module_library.csv#280 
  3   | hot_region_loop | hot_b64_bp4_r1_cold_1m_nstr_n131072_p256_np512_l2_sn1        | 100          | augmented_module_library.csv#288 
  4   | hot_region_loop | hot_b64_bp4_r1_dtlb_128m_rand_n32768_p32768_np1_l2           | 100          | augmented_module_library.csv#312 

## Predicted Sum vs Measured Combo

  metric             | predicted_sum | measured      | delta        | rel_error   
  -------------------+---------------+---------------+--------------+-------------
  instructions:u     | 590326.119314 | 601411.000000 | 11084.880686 | +1.88%      
  br_retired:u       | 126105.105662 | 127942.000000 | 1836.894338  | +1.46%      
  br_mis_pred:u      | 2868.733778   | 3613.000000   | 744.266222   | +25.94%     
  l1i_cache:u        | 114490.409869 | 119931.000000 | 5440.590131  | +4.75%      
  l1i_cache_refill:u | 0.078549      | 1301.000000   | 1300.921451  | +1656192.41%
  l1d_cache:u        | 48075.786145  | 51339.000000  | 3263.213855  | +6.79%      
  l1d_cache_refill:u | 13346.233285  | 13403.000000  | 56.766715    | +0.43%      
  l1d_tlb:u          | 75585.913367  | 80308.000000  | 4722.086633  | +6.25%      
  l1d_tlb_refill:u   | 13085.410312  | 13299.000000  | 213.589688   | +1.63%      
  l2d_cache:u        | 70799.236346  | 82551.000000  | 11751.763654 | +16.60%     
  l2d_cache_refill:u | 28835.630989  | 41824.000000  | 12988.369011 | +45.04%     
  l2d_tlb:u          | 13096.916575  | 13345.000000  | 248.083425   | +1.89%      
  l2d_tlb_refill:u   | 12823.316419  | 12897.000000  | 73.683581    | +0.57%      
  ll_cache:u         | 27757.249689  | 35800.000000  | 8042.750311  | +28.98%     
  ll_cache_miss:u    | 24879.138235  | 33574.000000  | 8694.861765  | +34.95%     
