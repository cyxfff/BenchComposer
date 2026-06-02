# Trial 051

## Summary

- status: ok
- elapsed_seconds: 2.478
- max_abs_rel_error: 43268.497641
- mean_abs_rel_error: 2907.024022
- stable_max_abs_rel_error: 0.570818
- stable_mean_abs_rel_error: 0.093597
- stable_metric_min_predicted: 1000.0
- raw_output: `experiments/hot_fetch_combo_linearity/output/raw/trial_051.txt`

## Modules

  idx | module          | case                                                             | repeat_count | source                           
  ----+-----------------+------------------------------------------------------------------+--------------+----------------------------------
  1   | fetch_amplifier | fetch_b64_d4_bp4_s16_r1_cold_128k_nstr_n16384_p32_np512_l1_sn16  | 100          | augmented_module_library.csv#1182
  2   | hot_region_loop | hot_b64_bp4_r1_cold_1m_nstr_n131072_p256_np512_l0_sn1            | 100          | augmented_module_library.csv#280 
  3   | hot_region_loop | hot_b64_bp2_r1_hot_16k_nstr_n1024_p2_np512_l4_sn1                | 5000         | augmented_module_library.csv#14  
  4   | fetch_amplifier | fetch_b128_d1_bp4_s16_r1_cold_128k_nstr_n16384_p32_np512_l0_sn16 | 100          | augmented_module_library.csv#1493

## Predicted Sum vs Measured Combo

  metric             | predicted_sum  | measured       | delta         | rel_error   
  -------------------+----------------+----------------+---------------+-------------
  instructions:u     | 7265669.097000 | 7197886.000000 | -67783.097000 | -0.93%      
  br_retired:u       | 863252.725000  | 845402.000000  | -17850.725000 | -2.07%      
  br_mis_pred:u      | 15639.687000   | 14915.000000   | -724.687000   | -4.63%      
  l1i_cache:u        | 1128063.119000 | 1092494.000000 | -35569.119000 | -3.15%      
  l1i_cache_refill:u | 0.036030       | 1559.000000    | 1558.963970   | +4326849.76%
  l1d_cache:u        | 1469469.731000 | 1431787.000000 | -37682.731000 | -2.56%      
  l1d_cache_refill:u | 1194.282000    | 1876.000000    | 681.718000    | +57.08%     
  l1d_tlb:u          | 1513821.269000 | 1472743.000000 | -41078.269000 | -2.71%      
  l1d_tlb_refill:u   | 231.001000     | 399.000000     | 167.999000    | +72.73%     
  l2d_cache:u        | 24651.488000   | 24225.000000   | -426.488000   | -1.73%      
  l2d_cache_refill:u | 38.213000      | 4252.000000    | 4213.787000   | +11027.10%  
  l2d_tlb:u          | 232.513000     | 430.000000     | 197.487000    | +84.94%     
  l2d_tlb_refill:u   | 1.780000       | 22.000000      | 20.220000     | +1135.96%   
  ll_cache:u         | 15.051000      | 3094.000000    | 3078.949000   | +20456.77%  
  ll_cache_miss:u    | 6.853000       | 64.000000      | 57.147000     | +833.90%    
