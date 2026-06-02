# Trial 024

## Summary

- status: ok
- elapsed_seconds: 3.285
- max_abs_rel_error: 34892.489349
- mean_abs_rel_error: 2358.409513
- stable_max_abs_rel_error: 0.746468
- stable_mean_abs_rel_error: 0.164466
- stable_metric_min_predicted: 1000.0
- raw_output: `experiments/hot_fetch_combo_linearity/output/raw/trial_024.txt`

## Modules

  idx | module          | case                                                   | repeat_count | source                          
  ----+-----------------+--------------------------------------------------------+--------------+---------------------------------
  1   | hot_region_loop | hot_b64_bp4_r1_cold_512k_rand_n65536_p128_np512_l4     | 100          | augmented_module_library.csv#279
  2   | hot_region_loop | hot_b64_bp4_r1_cold_1m_nstr_n131072_p256_np512_l4_sn1  | 100          | augmented_module_library.csv#296
  3   | hot_region_loop | hot_b64_bp4_r1_hot_16k_nstr_n1024_p2_np512_l1_sn1      | 100          | augmented_module_library.csv#221
  4   | hot_region_loop | hot_b64_bp2_r1_cold_512k_nstr_n65536_p128_np512_l4_sn1 | 100          | augmented_module_library.csv#61 

## Predicted Sum vs Measured Combo

  metric             | predicted_sum | measured      | delta        | rel_error   
  -------------------+---------------+---------------+--------------+-------------
  instructions:u     | 515220.293000 | 525620.000000 | 10399.707000 | +2.02%      
  br_retired:u       | 95203.972000  | 96952.000000  | 1748.028000  | +1.84%      
  br_mis_pred:u      | 53.313000     | 453.000000    | 399.687000   | +749.70%    
  l1i_cache:u        | 69016.239000  | 74026.000000  | 5009.761000  | +7.26%      
  l1i_cache_refill:u | 0.033330      | 1163.000000   | 1162.966670  | +3489248.93%
  l1d_cache:u        | 91427.741000  | 94573.000000  | 3145.259000  | +3.44%      
  l1d_cache_refill:u | 23449.039000  | 23879.000000  | 429.961000   | +1.83%      
  l1d_tlb:u          | 112349.423000 | 117547.000000 | 5197.577000  | +4.63%      
  l1d_tlb_refill:u   | 19547.596000  | 19891.000000  | 343.404000   | +1.76%      
  l2d_cache:u        | 76212.585000  | 87603.000000  | 11390.415000 | +14.95%     
  l2d_cache_refill:u | 13677.317000  | 23887.000000  | 10209.683000 | +74.65%     
  l2d_tlb:u          | 19554.825000  | 19943.000000  | 388.175000   | +1.99%      
  l2d_tlb_refill:u   | 0.367000      | 172.000000    | 171.633000   | +46766.49%  
  ll_cache:u         | 13674.506000  | 22777.000000  | 9102.494000  | +66.57%     
  ll_cache_miss:u    | 140.972000    | 1083.000000   | 942.028000   | +668.24%    
