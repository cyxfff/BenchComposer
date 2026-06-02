# Trial 070

## Summary

- status: ok
- elapsed_seconds: 3.225
- max_abs_rel_error: 25160.669913
- mean_abs_rel_error: 1758.710814
- stable_max_abs_rel_error: 0.601805
- stable_mean_abs_rel_error: 0.135363
- stable_metric_min_predicted: 1000.0
- raw_output: `experiments/hot_fetch_combo_linearity/output/raw/trial_070.txt`

## Modules

  idx | module          | case                                                            | repeat_count | source                           
  ----+-----------------+-----------------------------------------------------------------+--------------+----------------------------------
  1   | fetch_amplifier | fetch_b64_d2_bp1_s16_r1_cold_128k_nstr_n16384_p32_np512_l3_sn16 | 100          | augmented_module_library.csv#665 
  2   | hot_region_loop | hot_b64_bp2_r1_cold_512k_rand_n65536_p128_np512_l3              | 100          | augmented_module_library.csv#68  
  3   | fetch_amplifier | fetch_b64_d1_bp1_s16_r1_cold_1m_nstr_n131072_p256_np512_l0_sn4  | 100          | augmented_module_library.csv#386 
  4   | fetch_amplifier | fetch_b128_d4_bp1_s16_r1_cold_1m_nstr_n131072_p256_np512_l4_sn4 | 100          | augmented_module_library.csv#1977

## Predicted Sum vs Measured Combo

  metric             | predicted_sum | measured      | delta         | rel_error   
  -------------------+---------------+---------------+---------------+-------------
  instructions:u     | 760125.120654 | 770384.000000 | 10258.879346  | +1.35%      
  br_retired:u       | 93904.882927  | 95639.000000  | 1734.117073   | +1.85%      
  br_mis_pred:u      | 11723.404334  | 13392.000000  | 1668.595666   | +14.23%     
  l1i_cache:u        | 237243.364596 | 254827.000000 | 17583.635404  | +7.41%      
  l1i_cache_refill:u | 0.060529      | 1523.000000   | 1522.939471   | +2516066.99%
  l1d_cache:u        | 160874.489317 | 164156.000000 | 3281.510683   | +2.04%      
  l1d_cache_refill:u | 22239.819971  | 23477.000000  | 1237.180029   | +5.56%      
  l1d_tlb:u          | 197910.126713 | 204646.000000 | 6735.873287   | +3.40%      
  l1d_tlb_refill:u   | 15868.161692  | 16109.000000  | 240.838308    | +1.52%      
  l2d_cache:u        | 254722.824169 | 234048.000000 | -20674.824169 | -8.12%      
  l2d_cache_refill:u | 30126.643604  | 48257.000000  | 18130.356396  | +60.18%     
  l2d_tlb:u          | 15899.736321  | 16150.000000  | 250.263679    | +1.57%      
  l2d_tlb_refill:u   | 0.173227      | 211.000000    | 210.826773    | +121705.53% 
  ll_cache:u         | 30118.626438  | 46744.000000  | 16625.373562  | +55.20%     
  ll_cache_miss:u    | 422.900193    | 978.000000    | 555.099807    | +131.26%    
