# Trial 085

## Summary

- status: ok
- elapsed_seconds: 2.720
- max_abs_rel_error: 23757.728111
- mean_abs_rel_error: 1584.010435
- stable_max_abs_rel_error: 0.813064
- stable_mean_abs_rel_error: 0.173458
- stable_metric_min_predicted: 1000.0
- raw_output: `experiments/hot_fetch_combo_linearity/output/raw/trial_085.txt`

## Modules

  idx | module          | case                                                            | repeat_count | source                           
  ----+-----------------+-----------------------------------------------------------------+--------------+----------------------------------
  1   | fetch_amplifier | fetch_b128_d2_bp1_s16_r1_cold_128k_nstr_n16384_p32_np512_l4_sn1 | 100          | augmented_module_library.csv#1611
  2   | fetch_amplifier | fetch_b64_d2_bp4_s16_r1_dtlb_128m_pstr_n32768_p32768_np1_l1_sp1 | 100          | augmented_module_library.csv#936 
  3   | hot_region_loop | hot_b64_bp2_r1_cold_128k_rand_n16384_p32_np512_l1               | 100          | augmented_module_library.csv#41  
  4   | hot_region_loop | hot_b64_bp4_r1_cold_128k_nstr_n16384_p32_np512_l4_sn1           | 100          | augmented_module_library.csv#246 

## Predicted Sum vs Measured Combo

  metric             | predicted_sum | measured      | delta        | rel_error   
  -------------------+---------------+---------------+--------------+-------------
  instructions:u     | 727821.364261 | 738436.000000 | 10614.635739 | +1.46%      
  br_retired:u       | 120204.181410 | 121986.000000 | 1781.818590  | +1.48%      
  br_mis_pred:u      | 9306.251061   | 10272.000000  | 965.748939   | +10.38%     
  l1i_cache:u        | 217346.885088 | 231615.000000 | 14268.114912 | +6.56%      
  l1i_cache_refill:u | 0.060693      | 1442.000000   | 1441.939307  | +2375772.81%
  l1d_cache:u        | 146137.534755 | 149171.000000 | 3033.465245  | +2.08%      
  l1d_cache_refill:u | 11758.715571  | 12075.000000  | 316.284429   | +2.69%      
  l1d_tlb:u          | 164359.416246 | 168036.000000 | 3676.583754  | +2.24%      
  l1d_tlb_refill:u   | 7226.196699   | 7438.000000   | 211.803301   | +2.93%      
  l2d_cache:u        | 77029.785772  | 82442.000000  | 5412.214228  | +7.03%      
  l2d_cache_refill:u | 16365.664543  | 29672.000000  | 13306.335457 | +81.31%     
  l2d_tlb:u          | 7235.227118   | 7468.000000   | 232.772882   | +3.22%      
  l2d_tlb_refill:u   | 6414.353962   | 6544.000000   | 129.646038   | +2.02%      
  ll_cache:u         | 16234.205041  | 27551.000000  | 11316.794959 | +69.71%     
  ll_cache_miss:u    | 13855.579976  | 20748.000000  | 6892.420024  | +49.74%     
