# Trial 049

## Summary

- status: ok
- elapsed_seconds: 3.416
- max_abs_rel_error: 40991.282249
- mean_abs_rel_error: 2742.401268
- stable_max_abs_rel_error: 1.039129
- stable_mean_abs_rel_error: 0.093341
- stable_metric_min_predicted: 1000.0
- raw_output: `experiments/hot_fetch_combo_linearity/output/raw/trial_049.txt`

## Modules

  idx | module          | case                                                            | repeat_count | source                           
  ----+-----------------+-----------------------------------------------------------------+--------------+----------------------------------
  1   | fetch_amplifier | fetch_b64_d4_bp4_s16_r1_cold_512k_nstr_n65536_p128_np512_l4_sn4 | 5000         | augmented_module_library.csv#1217
  2   | hot_region_loop | hot_b64_bp2_r1_hot_4k_nstr_n512_p1_np512_l0_sn1                 | 100          | augmented_module_library.csv#0   
  3   | fetch_amplifier | fetch_b128_d4_bp4_s16_r1_cold_512k_rand_n65536_p128_np512_l1    | 5000         | augmented_module_library.csv#2166
  4   | fetch_amplifier | fetch_b128_d4_bp1_s16_r1_cold_1m_nstr_n131072_p256_np512_l3_sn4 | 100          | augmented_module_library.csv#1973

## Predicted Sum vs Measured Combo

  metric             | predicted_sum   | measured        | delta          | rel_error   
  -------------------+-----------------+-----------------+----------------+-------------
  instructions:u     | 20779616.410000 | 20633175.000000 | -146441.410000 | -0.70%      
  br_retired:u       | 5437000.929000  | 5399481.000000  | -37519.929000  | -0.69%      
  br_mis_pred:u      | 226082.759000   | 233586.000000   | 7503.241000    | +3.32%      
  l1i_cache:u        | 5698932.656000  | 5659716.000000  | -39216.656000  | -0.69%      
  l1i_cache_refill:u | 0.045350        | 1859.000000     | 1858.954650    | +4099128.22%
  l1d_cache:u        | 3360435.543000  | 3274605.000000  | -85830.543000  | -2.55%      
  l1d_cache_refill:u | 614907.173000   | 624889.000000   | 9981.827000    | +1.62%      
  l1d_tlb:u          | 3975112.460000  | 3851994.000000  | -123118.460000 | -3.10%      
  l1d_tlb_refill:u   | 506912.089000   | 507808.000000   | 895.911000     | +0.18%      
  l2d_cache:u        | 5320213.600000  | 5239804.000000  | -80409.600000  | -1.51%      
  l2d_cache_refill:u | 437090.581000   | 431645.000000   | -5445.581000   | -1.25%      
  l2d_tlb:u          | 507525.472000   | 508423.000000   | 897.528000     | +0.18%      
  l2d_tlb_refill:u   | 1.972000        | 285.000000      | 283.028000     | +14352.33%  
  ll_cache:u         | 436953.060000   | 429771.000000   | -7182.060000   | -1.64%      
  ll_cache_miss:u    | 5914.291000     | 12060.000000    | 6145.709000    | +103.91%    
