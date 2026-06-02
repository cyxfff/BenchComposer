# Trial 059

## Summary

- status: ok
- elapsed_seconds: 2.881
- max_abs_rel_error: 39653.046997
- mean_abs_rel_error: 2716.109834
- stable_max_abs_rel_error: 0.928476
- stable_mean_abs_rel_error: 0.196930
- stable_metric_min_predicted: 1000.0
- raw_output: `experiments/hot_fetch_combo_linearity/output/raw/trial_059.txt`

## Modules

  idx | module          | case                                                           | repeat_count | source                          
  ----+-----------------+----------------------------------------------------------------+--------------+---------------------------------
  1   | hot_region_loop | hot_b64_bp3_r1_hot_4k_rand_n512_p1_np512_l0                    | 100          | augmented_module_library.csv#110
  2   | hot_region_loop | hot_b64_bp4_r1_cold_128k_rand_n16384_p32_np512_l4              | 100          | augmented_module_library.csv#254
  3   | hot_region_loop | hot_b64_bp3_r1_hot_4k_rand_n512_p1_np512_l3                    | 100          | augmented_module_library.csv#113
  4   | fetch_amplifier | fetch_b64_d1_bp1_s16_r1_cold_1m_nstr_n131072_p256_np512_l2_sn4 | 100          | augmented_module_library.csv#394

## Predicted Sum vs Measured Combo

  metric             | predicted_sum | measured      | delta        | rel_error   
  -------------------+---------------+---------------+--------------+-------------
  instructions:u     | 557120.445000 | 567444.000000 | 10323.555000 | +1.85%      
  br_retired:u       | 94503.992000  | 96248.000000  | 1744.008000  | +1.85%      
  br_mis_pred:u      | 6094.257000   | 6962.000000   | 867.743000   | +14.24%     
  l1i_cache:u        | 137517.772000 | 144881.000000 | 7363.228000  | +5.35%      
  l1i_cache_refill:u | 0.030640      | 1215.000000   | 1214.969360  | +3965304.70%
  l1d_cache:u        | 97494.509000  | 100457.000000 | 2962.491000  | +3.04%      
  l1d_cache_refill:u | 12983.263000  | 14175.000000  | 1191.737000  | +9.18%      
  l1d_tlb:u          | 118756.374000 | 123662.000000 | 4905.626000  | +4.13%      
  l1d_tlb_refill:u   | 1603.776000   | 1789.000000   | 185.224000   | +11.55%     
  l2d_cache:u        | 56069.856000  | 57633.000000  | 1563.144000  | +2.79%      
  l2d_cache_refill:u | 6129.712000   | 11821.000000  | 5691.288000  | +92.85%     
  l2d_tlb:u          | 1604.146000   | 1830.000000   | 225.854000   | +14.08%     
  l2d_tlb_refill:u   | 0.270000      | 196.000000    | 195.730000   | +72492.59%  
  ll_cache:u         | 6126.740000   | 10747.000000  | 4620.260000  | +75.41%     
  ll_cache_miss:u    | 15.644000     | 5668.000000   | 5652.356000  | +36131.14%  
