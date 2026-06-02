# Trial 045

## Summary

- status: ok
- elapsed_seconds: 2.735
- max_abs_rel_error: 12264.516771
- mean_abs_rel_error: 817.707843
- stable_max_abs_rel_error: 0.377508
- stable_mean_abs_rel_error: 0.078633
- stable_metric_min_predicted: 1000.0
- raw_output: `experiments/hot_fetch_combo_linearity/output/raw/trial_045.txt`

## Modules

  idx | module          | case                                                            | repeat_count | source                           
  ----+-----------------+-----------------------------------------------------------------+--------------+----------------------------------
  1   | fetch_amplifier | fetch_b128_d2_bp2_s16_r1_cold_128k_nstr_n16384_p32_np512_l3_sn4 | 100          | augmented_module_library.csv#1713
  2   | fetch_amplifier | fetch_b64_d2_bp1_s16_r1_hot_4k_rand_n512_p1_np512_l3            | 100          | augmented_module_library.csv#638 
  3   | hot_region_loop | hot_b64_bp4_r1_dtlb_128m_rand_n32768_p32768_np1_l4              | 100          | augmented_module_library.csv#314 
  4   | fetch_amplifier | fetch_b128_d1_bp2_s16_r1_cold_128k_nstr_n16384_p32_np512_l1_sn1 | 100          | augmented_module_library.csv#1389

## Predicted Sum vs Measured Combo

  metric             | predicted_sum | measured      | delta        | rel_error   
  -------------------+---------------+---------------+--------------+-------------
  instructions:u     | 976536.794826 | 987072.000000 | 10535.205174 | +1.08%      
  br_retired:u       | 164707.181207 | 166473.000000 | 1765.818793  | +1.07%      
  br_mis_pred:u      | 21595.496181  | 23238.000000  | 1642.503819  | +7.61%      
  l1i_cache:u        | 370890.382919 | 389540.000000 | 18649.617081 | +5.03%      
  l1i_cache_refill:u | 0.155558      | 1908.000000   | 1907.844442  | +1226451.68%
  l1d_cache:u        | 216832.688580 | 219578.000000 | 2745.311420  | +1.27%      
  l1d_cache_refill:u | 28576.807457  | 28303.000000  | -273.807457  | -0.96%      
  l1d_tlb:u          | 310565.079102 | 314751.000000 | 4185.920898  | +1.35%      
  l1d_tlb_refill:u   | 26284.286368  | 26516.000000  | 231.713632   | +0.88%      
  l2d_cache:u        | 247156.299228 | 256612.000000 | 9455.700772  | +3.83%      
  l2d_cache_refill:u | 52936.172036  | 72920.000000  | 19983.827964 | +37.75%     
  l2d_tlb:u          | 26304.804149  | 26563.000000  | 258.195851   | +0.98%      
  l2d_tlb_refill:u   | 25645.882215  | 25748.000000  | 102.117785   | +0.40%      
  ll_cache:u         | 52062.043344  | 65846.000000  | 13783.956656 | +26.48%     
  ll_cache_miss:u    | 49170.734851  | 59701.000000  | 10530.265149 | +21.42%     
