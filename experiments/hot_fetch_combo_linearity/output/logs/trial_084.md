# Trial 084

## Summary

- status: ok
- elapsed_seconds: 2.750
- max_abs_rel_error: 27414.939303
- mean_abs_rel_error: 1827.789230
- stable_max_abs_rel_error: 0.617302
- stable_mean_abs_rel_error: 0.135654
- stable_metric_min_predicted: 1000.0
- raw_output: `experiments/hot_fetch_combo_linearity/output/raw/trial_084.txt`

## Modules

  idx | module          | case                                                       | repeat_count | source                          
  ----+-----------------+------------------------------------------------------------+--------------+---------------------------------
  1   | fetch_amplifier | fetch_b64_d1_bp2_s16_r1_cold_128k_rand_n16384_p32_np512_l0 | 100          | augmented_module_library.csv#460
  2   | hot_region_loop | hot_b64_bp4_r1_dtlb_128m_pstr_n32768_p32768_np1_l1_sp1     | 100          | augmented_module_library.csv#306
  3   | fetch_amplifier | fetch_b64_d1_bp4_s16_r1_hot_4k_nstr_n512_p1_np512_l0_sn1   | 100          | augmented_module_library.csv#525
  4   | hot_region_loop | hot_b64_bp4_r1_cold_512k_nstr_n65536_p128_np512_l1_sn8     | 100          | augmented_module_library.csv#261

## Predicted Sum vs Measured Combo

  metric             | predicted_sum | measured      | delta        | rel_error   
  -------------------+---------------+---------------+--------------+-------------
  instructions:u     | 579820.370243 | 590499.000000 | 10678.629757 | +1.84%      
  br_retired:u       | 132203.980196 | 133993.000000 | 1789.019804  | +1.35%      
  br_mis_pred:u      | 11410.647297  | 13465.000000  | 2054.352703  | +18.00%     
  l1i_cache:u        | 193636.392014 | 210362.000000 | 16725.607986 | +8.64%      
  l1i_cache_refill:u | 0.044864      | 1230.000000   | 1229.955136  | +2741493.93%
  l1d_cache:u        | 83275.021960  | 88993.000000  | 5717.978040  | +6.87%      
  l1d_cache_refill:u | 7026.750465   | 7301.000000   | 274.249535   | +3.90%      
  l1d_tlb:u          | 132349.251760 | 140100.000000 | 7750.748240  | +5.86%      
  l1d_tlb_refill:u   | 6774.722664   | 6990.000000   | 215.277336   | +3.18%      
  l2d_cache:u        | 57512.023159  | 61672.000000  | 4159.976841  | +7.23%      
  l2d_cache_refill:u | 14778.936831  | 23902.000000  | 9123.063169  | +61.73%     
  l2d_tlb:u          | 6780.413005   | 7028.000000   | 247.586995   | +3.65%      
  l2d_tlb_refill:u   | 6414.055290   | 6566.000000   | 151.944710   | +2.37%      
  ll_cache:u         | 14617.177025  | 21854.000000  | 7236.822975  | +49.51%     
  ll_cache_miss:u    | 12140.861497  | 14057.000000  | 1916.138503  | +15.78%     
