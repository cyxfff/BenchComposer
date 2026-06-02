# Trial 026

## Summary

- status: ok
- elapsed_seconds: 2.978
- max_abs_rel_error: 49530.250000
- mean_abs_rel_error: 3303.312096
- stable_max_abs_rel_error: 4.571972
- stable_mean_abs_rel_error: 0.763819
- stable_metric_min_predicted: 1000.0
- raw_output: `experiments/hot_fetch_combo_linearity/output/raw/trial_026.txt`

## Modules

  idx | module          | case                                                           | repeat_count | source                           
  ----+-----------------+----------------------------------------------------------------+--------------+----------------------------------
  1   | fetch_amplifier | fetch_b64_d1_bp4_s16_r1_cold_1m_nstr_n131072_p256_np512_l2_sn1 | 100          | augmented_module_library.csv#603 
  2   | fetch_amplifier | fetch_b64_d4_bp4_s16_r1_cold_1m_nstr_n131072_p256_np512_l0_sn1 | 100          | augmented_module_library.csv#1225
  3   | hot_region_loop | hot_b64_bp3_r1_cold_128k_nstr_n16384_p32_np512_l2_sn4          | 5000         | augmented_module_library.csv#134 
  4   | fetch_amplifier | fetch_b64_d4_bp2_s16_r1_cold_128k_rand_n16384_p32_np512_l2     | 5000         | augmented_module_library.csv#1092

## Predicted Sum vs Measured Combo

  metric             | predicted_sum   | measured        | delta          | rel_error   
  -------------------+-----------------+-----------------+----------------+-------------
  instructions:u     | 13228518.731000 | 13082121.000000 | -146397.731000 | -1.11%      
  br_retired:u       | 2286901.441000  | 2249389.000000  | -37512.441000  | -1.64%      
  br_mis_pred:u      | 77851.339000    | 83484.000000    | 5632.661000    | +7.24%      
  l1i_cache:u        | 2795162.689000  | 2858878.000000  | 63715.311000   | +2.28%      
  l1i_cache_refill:u | 0.032000        | 1585.000000     | 1584.968000    | +4953025.00%
  l1d_cache:u        | 1921663.703000  | 1852774.000000  | -68889.703000  | -3.58%      
  l1d_cache_refill:u | 333566.683000   | 346727.000000   | 13160.317000   | +3.95%      
  l1d_tlb:u          | 2053633.675000  | 1962107.000000  | -91526.675000  | -4.46%      
  l1d_tlb_refill:u   | 45899.319000    | 47392.000000    | 1492.681000    | +3.25%      
  l2d_cache:u        | 2643307.265000  | 2242292.000000  | -401015.265000 | -15.17%     
  l2d_cache_refill:u | 1826.463000     | 10177.000000    | 8350.537000    | +457.20%    
  l2d_tlb:u          | 45908.812000    | 47468.000000    | 1559.188000    | +3.40%      
  l2d_tlb_refill:u   | 4.641000        | 44.000000       | 39.359000      | +848.07%    
  ll_cache:u         | 1761.483000     | 9042.000000     | 7280.517000    | +413.32%    
  ll_cache_miss:u    | 117.060000      | 326.000000      | 208.940000     | +178.49%    
