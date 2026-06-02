# Trial 047

## Summary

- status: ok
- elapsed_seconds: 3.071
- max_abs_rel_error: 2728.796497
- mean_abs_rel_error: 182.067300
- stable_max_abs_rel_error: 0.314631
- stable_mean_abs_rel_error: 0.044735
- stable_metric_min_predicted: 1000.0
- raw_output: `experiments/hot_fetch_combo_linearity/output/raw/trial_047.txt`

## Modules

  idx | module          | case                                                              | repeat_count | source                           
  ----+-----------------+-------------------------------------------------------------------+--------------+----------------------------------
  1   | fetch_amplifier | fetch_b128_d4_bp2_s16_r1_cold_1m_rand_n131072_p256_np512_l2       | 100          | augmented_module_library.csv#2087
  2   | fetch_amplifier | fetch_b128_d1_bp4_s16_r1_cold_512k_nstr_n65536_p128_np512_l0_sn16 | 100          | augmented_module_library.csv#1518
  3   | fetch_pressure  | fpress_b128_d1_bp2_s16_a512_r1_lin_n512_p1_np512                  | 5000         | augmented_module_library.csv#7697
  4   | fetch_amplifier | fetch_b128_d1_bp1_s16_r1_cold_128k_nstr_n16384_p32_np512_l0_sn8   | 100          | augmented_module_library.csv#1282

## Predicted Sum vs Measured Combo

  metric             | predicted_sum   | measured        | delta         | rel_error  
  -------------------+-----------------+-----------------+---------------+------------
  instructions:u     | 21067466.842905 | 20974015.000000 | -93451.842905 | -0.44%     
  br_retired:u       | 3448098.293371  | 3425252.000000  | -22846.293371 | -0.66%     
  br_mis_pred:u      | 653652.534727   | 674397.000000   | 20744.465273  | +3.17%     
  l1i_cache:u        | 9187178.294532  | 9293821.000000  | 106642.705468 | +1.16%     
  l1i_cache_refill:u | 0.830099        | 2266.000000     | 2265.169901   | +272879.65%
  l1d_cache:u        | 6079925.630859  | 6021067.000000  | -58858.630859 | -0.97%     
  l1d_cache_refill:u | 24189.387038    | 23582.000000    | -607.387038   | -2.51%     
  l1d_tlb:u          | 8046252.949444  | 8032017.000000  | -14235.949444 | -0.18%     
  l1d_tlb_refill:u   | 23028.182619    | 22916.000000    | -112.182619   | -0.49%     
  l2d_cache:u        | 91111.173017    | 89928.000000    | -1183.173017  | -1.30%     
  l2d_cache_refill:u | 35594.597903    | 36842.000000    | 1247.402097   | +3.50%     
  l2d_tlb:u          | 23133.722081    | 22972.000000    | -161.722081   | -0.70%     
  l2d_tlb_refill:u   | 25.081158       | 66.000000       | 40.918842     | +163.15%   
  ll_cache:u         | 31439.094776    | 35088.000000    | 3648.905224   | +11.61%    
  ll_cache_miss:u    | 1540.775348     | 1056.000000     | -484.775348   | -31.46%    
