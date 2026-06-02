# Trial 010

## Summary

- status: ok
- elapsed_seconds: 2.930
- max_abs_rel_error: 42408.715564
- mean_abs_rel_error: 2845.765977
- stable_max_abs_rel_error: 1.446832
- stable_mean_abs_rel_error: 0.347201
- stable_metric_min_predicted: 1000.0
- raw_output: `experiments/hot_fetch_combo_linearity/output/raw/trial_010.txt`

## Modules

  idx | module          | case                                                           | repeat_count | source                          
  ----+-----------------+----------------------------------------------------------------+--------------+---------------------------------
  1   | hot_region_loop | hot_b64_bp4_r1_cold_128k_nstr_n16384_p32_np512_l3_sn8          | 100          | augmented_module_library.csv#244
  2   | fetch_amplifier | fetch_b64_d1_bp1_s16_r1_cold_1m_nstr_n131072_p256_np512_l2_sn4 | 100          | augmented_module_library.csv#394
  3   | hot_region_loop | hot_b64_bp2_r1_hot_16k_nstr_n1024_p2_np512_l3_sn1              | 100          | augmented_module_library.csv#13 
  4   | hot_region_loop | hot_b64_bp3_r1_cold_128k_nstr_n16384_p32_np512_l1_sn4          | 100          | augmented_module_library.csv#130

## Predicted Sum vs Measured Combo

  metric             | predicted_sum | measured      | delta        | rel_error   
  -------------------+---------------+---------------+--------------+-------------
  instructions:u     | 559120.437000 | 569495.000000 | 10374.563000 | +1.86%      
  br_retired:u       | 88503.989000  | 90256.000000  | 1752.011000  | +1.98%      
  br_mis_pred:u      | 6053.770000   | 6966.000000   | 912.230000   | +15.07%     
  l1i_cache:u        | 137338.156000 | 145603.000000 | 8264.844000  | +6.02%      
  l1i_cache_refill:u | 0.031290      | 1327.000000   | 1326.968710  | +4240871.56%
  l1d_cache:u        | 98186.747000  | 101117.000000 | 2930.253000  | +2.98%      
  l1d_cache_refill:u | 3385.973000   | 4774.000000   | 1388.027000  | +40.99%     
  l1d_tlb:u          | 118368.029000 | 123043.000000 | 4674.971000  | +3.95%      
  l1d_tlb_refill:u   | 558.601000    | 748.000000    | 189.399000   | +33.91%     
  l2d_cache:u        | 104578.849000 | 107147.000000 | 2568.151000  | +2.46%      
  l2d_cache_refill:u | 6133.645000   | 15008.000000  | 8874.355000  | +144.68%    
  l2d_tlb:u          | 558.747000    | 783.000000    | 224.253000   | +40.13%     
  l2d_tlb_refill:u   | 0.332000      | 85.000000     | 84.668000    | +25502.41%  
  ll_cache:u         | 6130.364000   | 13929.000000  | 7798.636000  | +127.21%    
  ll_cache_miss:u    | 17.300000     | 338.000000    | 320.700000   | +1853.76%   
