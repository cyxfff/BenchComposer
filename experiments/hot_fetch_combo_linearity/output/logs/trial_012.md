# Trial 012

## Summary

- status: ok
- elapsed_seconds: 2.682
- max_abs_rel_error: 35266.500665
- mean_abs_rel_error: 2397.308569
- stable_max_abs_rel_error: 5.143229
- stable_mean_abs_rel_error: 1.028843
- stable_metric_min_predicted: 1000.0
- raw_output: `experiments/hot_fetch_combo_linearity/output/raw/trial_012.txt`

## Modules

  idx | module          | case                                                        | repeat_count | source                           
  ----+-----------------+-------------------------------------------------------------+--------------+----------------------------------
  1   | fetch_amplifier | fetch_b128_d1_bp4_s16_r1_hot_16k_nstr_n1024_p2_np512_l1_sn1 | 100          | augmented_module_library.csv#1481
  2   | hot_region_loop | hot_b64_bp4_r1_hot_16k_nstr_n1024_p2_np512_l1_sn1           | 100          | augmented_module_library.csv#221 
  3   | hot_region_loop | hot_b64_bp2_r1_cold_512k_nstr_n65536_p128_np512_l3_sn4      | 100          | augmented_module_library.csv#58  
  4   | hot_region_loop | hot_b64_bp4_r1_cold_128k_rand_n16384_p32_np512_l1           | 100          | augmented_module_library.csv#251 

## Predicted Sum vs Measured Combo

  metric             | predicted_sum | measured      | delta        | rel_error   
  -------------------+---------------+---------------+--------------+-------------
  instructions:u     | 719120.284000 | 729495.000000 | 10374.716000 | +1.44%      
  br_retired:u       | 158903.971000 | 160656.000000 | 1752.029000  | +1.10%      
  br_mis_pred:u      | 12354.387000  | 13349.000000  | 994.613000   | +8.05%      
  l1i_cache:u        | 216450.972000 | 226372.000000 | 9921.028000  | +4.58%      
  l1i_cache_refill:u | 0.037570      | 1325.000000   | 1324.962430  | +3526650.07%
  l1d_cache:u        | 117122.617000 | 120740.000000 | 3617.383000  | +3.09%      
  l1d_cache_refill:u | 4288.514000   | 4904.000000   | 615.486000   | +14.35%     
  l1d_tlb:u          | 155528.695000 | 162071.000000 | 6542.305000  | +4.21%      
  l1d_tlb_refill:u   | 613.994000    | 821.000000    | 207.006000   | +33.71%     
  l2d_cache:u        | 61356.755000  | 56465.000000  | -4891.755000 | -7.97%      
  l2d_cache_refill:u | 2443.666000   | 15012.000000  | 12568.334000 | +514.32%    
  l2d_tlb:u          | 614.162000    | 858.000000    | 243.838000   | +39.70%     
  l2d_tlb_refill:u   | 0.072000      | 49.000000     | 48.928000    | +67955.56%  
  ll_cache:u         | 2441.194000   | 13908.000000  | 11466.806000 | +469.72%    
  ll_cache_miss:u    | 71.837000     | 255.000000    | 183.163000   | +254.97%    
