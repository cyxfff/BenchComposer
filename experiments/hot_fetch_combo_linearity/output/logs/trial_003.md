# Trial 003

## Summary

- status: ok
- elapsed_seconds: 3.464
- max_abs_rel_error: 14641.302470
- mean_abs_rel_error: 982.904585
- stable_max_abs_rel_error: 0.123027
- stable_mean_abs_rel_error: 0.026762
- stable_metric_min_predicted: 1000.0
- raw_output: `experiments/hot_fetch_combo_linearity/output/raw/trial_003.txt`

## Modules

  idx | module          | case                                                         | repeat_count | source                           
  ----+-----------------+--------------------------------------------------------------+--------------+----------------------------------
  1   | hot_region_loop | hot_b64_bp2_r1_cold_512k_nstr_n65536_p128_np512_l3_sn4       | 100          | augmented_module_library.csv#58  
  2   | fetch_amplifier | fetch_b64_d1_bp1_s16_r1_hot_16k_nstr_n1024_p2_np512_l4_sn1   | 100          | augmented_module_library.csv#329 
  3   | fetch_amplifier | fetch_b128_d4_bp2_s16_r1_cold_512k_rand_n65536_p128_np512_l2 | 100          | augmented_module_library.csv#2062
  4   | hot_region_loop | hot_b64_bp2_r1_cold_1m_rand_n131072_p256_np512_l4            | 5000         | augmented_module_library.csv#94  

## Predicted Sum vs Measured Combo

  metric             | predicted_sum  | measured       | delta          | rel_error   
  -------------------+----------------+----------------+----------------+-------------
  instructions:u     | 7280871.183871 | 7212778.000000 | -68093.183871  | -0.94%      
  br_retired:u       | 796852.981304  | 778956.000000  | -17896.981304  | -2.25%      
  br_mis_pred:u      | 8982.863858    | 10088.000000   | 1105.136142    | +12.30%     
  l1i_cache:u        | 1066321.321231 | 1048481.000000 | -17840.321231  | -1.67%      
  l1i_cache_refill:u | 0.115760       | 1695.000000    | 1694.884240    | +1464130.25%
  l1d_cache:u        | 1506062.206281 | 1473943.000000 | -32119.206281  | -2.13%      
  l1d_cache_refill:u | 1194309.423467 | 1202841.000000 | 8531.576533    | +0.71%      
  l1d_tlb:u          | 2711951.559566 | 2682012.000000 | -29939.559566  | -1.10%      
  l1d_tlb_refill:u   | 1150210.152897 | 1150283.000000 | 72.847103      | +0.01%      
  l2d_cache:u        | 4029411.948490 | 3853985.000000 | -175426.948490 | -4.35%      
  l2d_cache_refill:u | 1431243.609406 | 1376024.000000 | -55219.609406  | -3.86%      
  l2d_tlb:u          | 1150514.659342 | 1150551.000000 | 36.340658      | +0.00%      
  l2d_tlb_refill:u   | 2.934363       | 302.000000     | 299.065637     | +10191.84%  
  ll_cache:u         | 1431132.531777 | 1374361.000000 | -56771.531777  | -3.97%      
  ll_cache_miss:u    | 2705.416117    | 2665.000000    | -40.416117     | -1.49%      
