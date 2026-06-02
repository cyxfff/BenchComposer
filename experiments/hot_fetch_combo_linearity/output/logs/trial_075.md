# Trial 075

## Summary

- status: ok
- elapsed_seconds: 3.306
- max_abs_rel_error: 42313.095450
- mean_abs_rel_error: 2838.330281
- stable_max_abs_rel_error: 0.283380
- stable_mean_abs_rel_error: 0.075507
- stable_metric_min_predicted: 1000.0
- raw_output: `experiments/hot_fetch_combo_linearity/output/raw/trial_075.txt`

## Modules

  idx | module          | case                                                            | repeat_count | source                          
  ----+-----------------+-----------------------------------------------------------------+--------------+---------------------------------
  1   | hot_region_loop | hot_b64_bp4_r1_hot_4k_nstr_n512_p1_np512_l3_sn1                 | 100          | augmented_module_library.csv#213
  2   | hot_region_loop | hot_b64_bp4_r1_cold_512k_nstr_n65536_p128_np512_l3_sn16         | 100          | augmented_module_library.csv#270
  3   | fetch_amplifier | fetch_b64_d2_bp2_s16_r1_cold_512k_nstr_n65536_p128_np512_l1_sn1 | 100          | augmented_module_library.csv#784
  4   | fetch_amplifier | fetch_b64_d1_bp2_s16_r1_cold_1m_nstr_n131072_p256_np512_l1_sn16 | 5000         | augmented_module_library.csv#497

## Predicted Sum vs Measured Combo

  metric             | predicted_sum  | measured       | delta          | rel_error   
  -------------------+----------------+----------------+----------------+-------------
  instructions:u     | 9598366.944000 | 9530439.000000 | -67927.944000  | -0.71%      
  br_retired:u       | 1735752.195000 | 1717882.000000 | -17870.195000  | -1.03%      
  br_mis_pred:u      | 303450.494000  | 329313.000000  | 25862.506000   | +8.52%      
  l1i_cache:u        | 4465779.866000 | 5126332.000000 | 660552.134000  | +14.79%     
  l1i_cache_refill:u | 0.036040       | 1525.000000    | 1524.963960    | +4231309.54%
  l1d_cache:u        | 2115976.574000 | 2059644.000000 | -56332.574000  | -2.66%      
  l1d_cache_refill:u | 92412.206000   | 118600.000000  | 26187.794000   | +28.34%     
  l1d_tlb:u          | 3075902.453000 | 3015708.000000 | -60194.453000  | -1.96%      
  l1d_tlb_refill:u   | 12393.747000   | 12566.000000   | 172.253000     | +1.39%      
  l2d_cache:u        | 1443941.815000 | 1278559.000000 | -165382.815000 | -11.45%     
  l2d_cache_refill:u | 474360.019000  | 482715.000000  | 8354.981000    | +1.76%      
  l2d_tlb:u          | 12745.222000   | 12615.000000   | -130.222000    | -1.02%      
  l2d_tlb_refill:u   | 1.726000       | 452.000000     | 450.274000     | +26087.72%  
  ll_cache:u         | 474273.438000  | 481162.000000  | 6888.562000    | +1.45%      
  ll_cache_miss:u    | 34893.629000   | 26843.000000   | -8050.629000   | -23.07%     
