# Trial 027

## Summary

- status: ok
- elapsed_seconds: 2.469
- max_abs_rel_error: 43112.577023
- mean_abs_rel_error: 2996.767252
- stable_max_abs_rel_error: 0.788681
- stable_mean_abs_rel_error: 0.160178
- stable_metric_min_predicted: 1000.0
- raw_output: `experiments/hot_fetch_combo_linearity/output/raw/trial_027.txt`

## Modules

  idx | module          | case                                                            | repeat_count | source                          
  ----+-----------------+-----------------------------------------------------------------+--------------+---------------------------------
  1   | fetch_amplifier | fetch_b64_d1_bp4_s16_r1_cold_512k_nstr_n65536_p128_np512_l0_sn4 | 100          | augmented_module_library.csv#571
  2   | hot_region_loop | hot_b64_bp2_r1_cold_1m_nstr_n131072_p256_np512_l0_sn1           | 100          | augmented_module_library.csv#70 
  3   | fetch_amplifier | fetch_b64_d1_bp4_s16_r1_cold_512k_nstr_n65536_p128_np512_l0_sn4 | 100          | augmented_module_library.csv#571
  4   | fetch_amplifier | fetch_b64_d1_bp1_s16_r1_cold_128k_rand_n16384_p32_np512_l1      | 100          | augmented_module_library.csv#356

## Predicted Sum vs Measured Combo

  metric             | predicted_sum | measured      | delta        | rel_error   
  -------------------+---------------+---------------+--------------+-------------
  instructions:u     | 640920.340000 | 651304.000000 | 10383.660000 | +1.62%      
  br_retired:u       | 131503.984000 | 133257.000000 | 1753.016000  | +1.33%      
  br_mis_pred:u      | 17534.424000  | 19978.000000  | 2443.576000  | +13.94%     
  l1i_cache:u        | 265055.809000 | 289767.000000 | 24711.191000 | +9.32%      
  l1i_cache_refill:u | 0.030640      | 1321.000000   | 1320.969360  | +4311257.70%
  l1d_cache:u        | 108608.358000 | 113784.000000 | 5175.642000  | +4.77%      
  l1d_cache_refill:u | 3084.031000   | 3461.000000   | 376.969000   | +12.22%     
  l1d_tlb:u          | 162123.186000 | 171970.000000 | 9846.814000  | +6.07%      
  l1d_tlb_refill:u   | 409.797000    | 588.000000    | 178.203000   | +43.49%     
  l2d_cache:u        | 7152.755000   | 12794.000000  | 5641.245000  | +78.87%     
  l2d_cache_refill:u | 4.863000      | 3667.000000   | 3662.137000  | +75306.13%  
  l2d_tlb:u          | 409.987000    | 626.000000    | 216.013000   | +52.69%     
  l2d_tlb_refill:u   | 0.103000      | 16.000000     | 15.897000    | +15433.98%  
  ll_cache:u         | 2.891000      | 2604.000000   | 2601.109000  | +89972.64%  
  ll_cache_miss:u    | 1.996000      | 61.000000     | 59.004000    | +2956.11%   
