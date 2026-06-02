# Trial 052

## Summary

- status: ok
- elapsed_seconds: 3.322
- max_abs_rel_error: 37486.437186
- mean_abs_rel_error: 2558.562545
- stable_max_abs_rel_error: 2.427382
- stable_mean_abs_rel_error: 0.536853
- stable_metric_min_predicted: 1000.0
- raw_output: `experiments/hot_fetch_combo_linearity/output/raw/trial_052.txt`

## Modules

  idx | module          | case                                                             | repeat_count | source                           
  ----+-----------------+------------------------------------------------------------------+--------------+----------------------------------
  1   | fetch_amplifier | fetch_b128_d1_bp2_s16_r1_cold_512k_nstr_n65536_p128_np512_l2_sn4 | 100          | augmented_module_library.csv#1419
  2   | fetch_amplifier | fetch_b64_d1_bp2_s16_r1_cold_1m_nstr_n131072_p256_np512_l0_sn4   | 100          | augmented_module_library.csv#491 
  3   | fetch_amplifier | fetch_b64_d4_bp4_s16_r1_cold_1m_nstr_n131072_p256_np512_l2_sn1   | 100          | augmented_module_library.csv#1233
  4   | hot_region_loop | hot_b64_bp3_r1_cold_512k_nstr_n65536_p128_np512_l1_sn4           | 100          | augmented_module_library.csv#155 

## Predicted Sum vs Measured Combo

  metric             | predicted_sum | measured      | delta         | rel_error   
  -------------------+---------------+---------------+---------------+-------------
  instructions:u     | 803320.296000 | 813708.000000 | 10387.704000  | +1.29%      
  br_retired:u       | 154703.967000 | 156456.000000 | 1752.033000   | +1.13%      
  br_mis_pred:u      | 19521.008000  | 21400.000000  | 1878.992000   | +9.63%      
  l1i_cache:u        | 305998.528000 | 325007.000000 | 19008.472000  | +6.21%      
  l1i_cache_refill:u | 0.039800      | 1492.000000   | 1491.960200   | +3748643.72%
  l1d_cache:u        | 156430.532000 | 159696.000000 | 3265.468000   | +2.09%      
  l1d_cache_refill:u | 2529.119000   | 3412.000000   | 882.881000    | +34.91%     
  l1d_tlb:u          | 212546.828000 | 219902.000000 | 7355.172000   | +3.46%      
  l1d_tlb_refill:u   | 370.739000    | 547.000000    | 176.261000    | +47.54%     
  l2d_cache:u        | 101085.515000 | 86808.000000  | -14277.515000 | -14.12%     
  l2d_cache_refill:u | 5972.196000   | 20469.000000  | 14496.804000  | +242.74%    
  l2d_tlb:u          | 379.285000    | 586.000000    | 206.715000    | +54.50%     
  l2d_tlb_refill:u   | 0.154000      | 134.000000    | 133.846000    | +86912.99%  
  ll_cache:u         | 5968.168000   | 19174.000000  | 13205.832000  | +221.27%    
  ll_cache_miss:u    | 55.428000     | 969.000000    | 913.572000    | +1648.21%   
