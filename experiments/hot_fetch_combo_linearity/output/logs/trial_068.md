# Trial 068

## Summary

- status: ok
- elapsed_seconds: 2.943
- max_abs_rel_error: 34443.922547
- mean_abs_rel_error: 2299.353966
- stable_max_abs_rel_error: 0.768080
- stable_mean_abs_rel_error: 0.114501
- stable_metric_min_predicted: 1000.0
- raw_output: `experiments/hot_fetch_combo_linearity/output/raw/trial_068.txt`

## Modules

  idx | module          | case                                                             | repeat_count | source                           
  ----+-----------------+------------------------------------------------------------------+--------------+----------------------------------
  1   | fetch_amplifier | fetch_b64_d2_bp1_s16_r1_cold_512k_nstr_n65536_p128_np512_l4_sn16 | 100          | augmented_module_library.csv#694 
  2   | fetch_amplifier | fetch_b128_d1_bp2_s16_r1_cold_128k_nstr_n16384_p32_np512_l2_sn4  | 100          | augmented_module_library.csv#1394
  3   | hot_region_loop | hot_b64_bp4_r1_cold_128k_nstr_n16384_p32_np512_l1_sn16           | 100          | augmented_module_library.csv#237 
  4   | hot_region_loop | hot_b64_bp4_r1_cold_512k_nstr_n65536_p128_np512_l2_sn16          | 5000         | augmented_module_library.csv#266 

## Predicted Sum vs Measured Combo

  metric             | predicted_sum  | measured       | delta         | rel_error   
  -------------------+----------------+----------------+---------------+-------------
  instructions:u     | 6698469.513000 | 6630470.000000 | -67999.513000 | -1.02%      
  br_retired:u       | 1462452.760000 | 1444572.000000 | -17880.760000 | -1.22%      
  br_mis_pred:u      | 15539.127000   | 16686.000000   | 1146.873000   | +7.38%      
  l1i_cache:u        | 1051597.490000 | 1065642.000000 | 14044.510000  | +1.34%      
  l1i_cache_refill:u | 0.046480       | 1601.000000    | 1600.953520   | +3444392.25%
  l1d_cache:u        | 884587.782000  | 852893.000000  | -31694.782000 | -3.58%      
  l1d_cache_refill:u | 124060.828000  | 129673.000000  | 5612.172000   | +4.52%      
  l1d_tlb:u          | 982330.412000  | 949477.000000  | -32853.412000 | -3.34%      
  l1d_tlb_refill:u   | 23931.181000   | 24083.000000   | 151.819000    | +0.63%      
  l2d_cache:u        | 3188389.784000 | 3139010.000000 | -49379.784000 | -1.55%      
  l2d_cache_refill:u | 257304.549000  | 318146.000000  | 60841.451000  | +23.65%     
  l2d_tlb:u          | 23942.697000   | 24117.000000   | 174.303000    | +0.73%      
  l2d_tlb_refill:u   | 3.072000       | 141.000000     | 137.928000    | +4489.84%   
  ll_cache:u         | 257243.913000  | 316619.000000  | 59375.087000  | +23.08%     
  ll_cache_miss:u    | 8412.397000    | 1951.000000    | -6461.397000  | -76.81%     
