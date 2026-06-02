# Trial 053

## Summary

- status: ok
- elapsed_seconds: 3.286
- max_abs_rel_error: 11717.364786
- mean_abs_rel_error: 781.241657
- stable_max_abs_rel_error: 0.424421
- stable_mean_abs_rel_error: 0.090005
- stable_metric_min_predicted: 1000.0
- raw_output: `experiments/hot_fetch_combo_linearity/output/raw/trial_053.txt`

## Modules

  idx | module          | case                                                            | repeat_count | source                           
  ----+-----------------+-----------------------------------------------------------------+--------------+----------------------------------
  1   | fetch_amplifier | fetch_b64_d4_bp2_s16_r1_dtlb_128m_pstr_n32768_p32768_np1_l4_sp1 | 100          | augmented_module_library.csv#1149
  2   | hot_region_loop | hot_b64_bp4_r1_cold_1m_nstr_n131072_p256_np512_l4_sn4           | 100          | augmented_module_library.csv#297 
  3   | hot_region_loop | hot_b64_bp3_r1_cold_512k_nstr_n65536_p128_np512_l4_sn16         | 100          | augmented_module_library.csv#169 
  4   | hot_region_loop | hot_b64_bp2_r1_cold_128k_rand_n16384_p32_np512_l4               | 100          | augmented_module_library.csv#44  

## Predicted Sum vs Measured Combo

  metric             | predicted_sum | measured      | delta        | rel_error   
  -------------------+---------------+---------------+--------------+-------------
  instructions:u     | 551134.490940 | 561609.000000 | 10474.509060 | +1.90%      
  br_retired:u       | 85306.751058  | 87061.000000  | 1754.248942  | +2.06%      
  br_mis_pred:u      | 1404.079671   | 2000.000000   | 595.920329   | +42.44%     
  l1i_cache:u        | 92696.858682  | 99314.000000  | 6617.141318  | +7.14%      
  l1i_cache_refill:u | 0.113753      | 1333.000000   | 1332.886247  | +1171736.48%
  l1d_cache:u        | 119416.229427 | 121517.000000 | 2100.770573  | +1.76%      
  l1d_cache_refill:u | 43319.319918  | 43923.000000  | 603.680082   | +1.39%      
  l1d_tlb:u          | 178262.961666 | 182183.000000 | 3920.038334  | +2.20%      
  l1d_tlb_refill:u   | 28637.066528  | 29391.000000  | 753.933472   | +2.63%      
  l2d_cache:u        | 358454.646003 | 360665.000000 | 2210.353997  | +0.62%      
  l2d_cache_refill:u | 85210.685427  | 112065.000000 | 26854.314573 | +31.52%     
  l2d_tlb:u          | 28693.245048  | 29424.000000  | 730.754952   | +2.55%      
  l2d_tlb_refill:u   | 25683.488287  | 26144.000000  | 460.511713   | +1.79%      
  ll_cache:u         | 84783.634483  | 107477.000000 | 22693.365517 | +26.77%     
  ll_cache_miss:u    | 59371.683622  | 60112.000000  | 740.316378   | +1.25%      
