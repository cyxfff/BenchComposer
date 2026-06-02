# Trial 005

## Summary

- status: ok
- elapsed_seconds: 3.054
- max_abs_rel_error: 25600.763789
- mean_abs_rel_error: 1706.912320
- stable_max_abs_rel_error: 0.719030
- stable_mean_abs_rel_error: 0.208644
- stable_metric_min_predicted: 1000.0
- raw_output: `experiments/hot_fetch_combo_linearity/output/raw/trial_005.txt`

## Modules

  idx | module          | case                                                           | repeat_count | source                           
  ----+-----------------+----------------------------------------------------------------+--------------+----------------------------------
  1   | fetch_amplifier | fetch_b64_d4_bp2_s16_r1_hot_4k_rand_n512_p1_np512_l4           | 100          | augmented_module_library.csv#1059
  2   | hot_region_loop | hot_b64_bp4_r1_cold_1m_nstr_n131072_p256_np512_l2_sn4          | 100          | augmented_module_library.csv#289 
  3   | fetch_amplifier | fetch_b64_d2_bp4_s16_r1_cold_128k_nstr_n16384_p32_np512_l2_sn8 | 100          | augmented_module_library.csv#870 
  4   | hot_region_loop | hot_b64_bp4_r1_dtlb_128m_rand_n32768_p32768_np1_l1             | 100          | augmented_module_library.csv#311 

## Predicted Sum vs Measured Combo

  metric             | predicted_sum | measured      | delta        | rel_error   
  -------------------+---------------+---------------+--------------+-------------
  instructions:u     | 540621.775922 | 551182.000000 | 10560.224078 | +1.95%      
  br_retired:u       | 117004.259691 | 118775.000000 | 1770.740309  | +1.51%      
  br_mis_pred:u      | 4324.019865   | 5296.000000   | 971.980135   | +22.48%     
  l1i_cache:u        | 129958.896725 | 141452.000000 | 11493.103275 | +8.84%      
  l1i_cache_refill:u | 0.050075      | 1282.000000   | 1281.949925  | +2560076.38%
  l1d_cache:u        | 89501.541184  | 92701.000000  | 3199.458816  | +3.57%      
  l1d_cache_refill:u | 9977.313573   | 9362.000000   | -615.313573  | -6.17%      
  l1d_tlb:u          | 106505.864733 | 110694.000000 | 4188.135267  | +3.93%      
  l1d_tlb_refill:u   | 7032.380582   | 7266.000000   | 233.619418   | +3.32%      
  l2d_cache:u        | 75981.030803  | 109134.000000 | 33152.969197 | +43.63%     
  l2d_cache_refill:u | 19244.578490  | 33082.000000  | 13837.421510 | +71.90%     
  l2d_tlb:u          | 7038.651533   | 7302.000000   | 263.348467   | +3.74%      
  l2d_tlb_refill:u   | 6410.995121   | 6611.000000   | 200.004879   | +3.12%      
  ll_cache:u         | 19020.208888  | 27953.000000  | 8932.791112  | +46.96%     
  ll_cache_miss:u    | 12202.694715  | 20861.000000  | 8658.305285  | +70.95%     
