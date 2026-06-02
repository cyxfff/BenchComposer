# Trial 033

## Summary

- status: ok
- elapsed_seconds: 2.509
- max_abs_rel_error: 39532.788557
- mean_abs_rel_error: 3173.606203
- stable_max_abs_rel_error: 0.690315
- stable_mean_abs_rel_error: 0.161033
- stable_metric_min_predicted: 1000.0
- raw_output: `experiments/hot_fetch_combo_linearity/output/raw/trial_033.txt`

## Modules

  idx | module          | case                                                            | repeat_count | source                           
  ----+-----------------+-----------------------------------------------------------------+--------------+----------------------------------
  1   | fetch_amplifier | fetch_b128_d2_bp4_s16_r1_cold_128k_nstr_n16384_p32_np512_l0_sn8 | 100          | augmented_module_library.csv#1807
  2   | hot_region_loop | hot_b64_bp4_r1_hot_4k_rand_n512_p1_np512_l3                     | 100          | augmented_module_library.csv#218 
  3   | hot_region_loop | hot_b64_bp4_r1_cold_128k_nstr_n16384_p32_np512_l2_sn16          | 100          | augmented_module_library.csv#241 
  4   | hot_region_loop | hot_b64_bp2_r1_cold_128k_nstr_n16384_p32_np512_l2_sn16          | 100          | augmented_module_library.csv#31  

## Predicted Sum vs Measured Combo

  metric             | predicted_sum | measured      | delta         | rel_error   
  -------------------+---------------+---------------+---------------+-------------
  instructions:u     | 646720.355000 | 657095.000000 | 10374.645000  | +1.60%      
  br_retired:u       | 145703.983000 | 147456.000000 | 1752.017000   | +1.20%      
  br_mis_pred:u      | 6046.333000   | 6947.000000   | 900.667000    | +14.90%     
  l1i_cache:u        | 162031.738000 | 159884.000000 | -2147.738000  | -1.33%      
  l1i_cache_refill:u | 0.042470      | 1679.000000   | 1678.957530   | +3953278.86%
  l1d_cache:u        | 84215.142000  | 87446.000000  | 3230.858000   | +3.84%      
  l1d_cache_refill:u | 14947.431000  | 4629.000000   | -10318.431000 | -69.03%     
  l1d_tlb:u          | 87213.962000  | 92132.000000  | 4918.038000   | +5.64%      
  l1d_tlb_refill:u   | 900.285000    | 1084.000000   | 183.715000    | +20.41%     
  l2d_cache:u        | 68446.894000  | 89865.000000  | 21418.106000  | +31.29%     
  l2d_cache_refill:u | 3.120000      | 7104.000000   | 7100.880000   | +227592.31% 
  l2d_tlb:u          | 900.383000    | 1110.000000   | 209.617000    | +23.28%     
  l2d_tlb_refill:u   | 0.052000      | 26.000000     | 25.948000     | +49900.00%  
  ll_cache:u         | 1.203000      | 6020.000000   | 6018.797000   | +500315.63% 
  ll_cache_miss:u    | 0.400000      | 117.000000    | 116.600000    | +29150.00%  
