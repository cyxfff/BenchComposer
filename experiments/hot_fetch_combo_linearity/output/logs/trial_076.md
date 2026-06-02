# Trial 076

## Summary

- status: ok
- elapsed_seconds: 3.298
- max_abs_rel_error: 8595.264730
- mean_abs_rel_error: 573.062866
- stable_max_abs_rel_error: 0.177156
- stable_mean_abs_rel_error: 0.048447
- stable_metric_min_predicted: 1000.0
- raw_output: `experiments/hot_fetch_combo_linearity/output/raw/trial_076.txt`

## Modules

  idx | module          | case                                                             | repeat_count | source                           
  ----+-----------------+------------------------------------------------------------------+--------------+----------------------------------
  1   | fetch_amplifier | fetch_b64_d1_bp2_s16_r1_dtlb_128m_pstr_n32768_p32768_np1_l4_sp1  | 100          | augmented_module_library.csv#519 
  2   | hot_region_loop | hot_b64_bp3_r1_cold_512k_nstr_n65536_p128_np512_l3_sn4           | 100          | augmented_module_library.csv#163 
  3   | fetch_amplifier | fetch_b128_d1_bp1_s16_r1_cold_1m_nstr_n131072_p256_np512_l3_sn16 | 100          | augmented_module_library.csv#1345
  4   | fetch_amplifier | fetch_b64_d4_bp4_s16_r1_cold_128k_nstr_n16384_p32_np512_l0_sn4   | 100          | augmented_module_library.csv#1176

## Predicted Sum vs Measured Combo

  metric             | predicted_sum | measured      | delta        | rel_error  
  -------------------+---------------+---------------+--------------+------------
  instructions:u     | 841737.531616 | 852263.000000 | 10525.468384 | +1.25%     
  br_retired:u       | 141907.334013 | 143672.000000 | 1764.665987  | +1.24%     
  br_mis_pred:u      | 19742.176911  | 21666.000000  | 1923.823089  | +9.74%     
  l1i_cache:u        | 315889.465375 | 333500.000000 | 17610.534625 | +5.57%     
  l1i_cache_refill:u | 0.175541      | 1509.000000   | 1508.824459  | +859526.47%
  l1d_cache:u        | 196696.148258 | 199156.000000 | 2459.851742  | +1.25%     
  l1d_cache_refill:u | 34888.501677  | 34265.000000  | -623.501677  | -1.79%     
  l1d_tlb:u          | 309812.070511 | 315530.000000 | 5717.929489  | +1.85%     
  l1d_tlb_refill:u   | 27575.218621  | 27782.000000  | 206.781379   | +0.75%     
  l2d_cache:u        | 366434.996159 | 400841.000000 | 34406.003841 | +9.39%     
  l2d_cache_refill:u | 119515.206955 | 140688.000000 | 21172.793045 | +17.72%    
  l2d_tlb:u          | 27649.721774  | 27936.000000  | 286.278226   | +1.04%     
  l2d_tlb_refill:u   | 25677.739488  | 26117.000000  | 439.260512   | +1.71%     
  ll_cache:u         | 119025.270563 | 135872.000000 | 16846.729437 | +14.15%    
  ll_cache_miss:u    | 62419.203008  | 62186.000000  | -233.203008  | -0.37%     
