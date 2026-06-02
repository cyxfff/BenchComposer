# Trial 001

## Summary

- status: ok
- elapsed_seconds: 2.697
- max_abs_rel_error: 301.234508
- mean_abs_rel_error: 40.751027
- stable_max_abs_rel_error: 5.609756
- stable_mean_abs_rel_error: 1.319934
- stable_metric_min_predicted: 1000.0
- raw_output: `experiments/hot_fetch_combo_linearity/single_6_hot_r100_linear/raw/trial_001.txt`

## Modules

  idx | module          | case                                                   | repeat_count | source                          
  ----+-----------------+--------------------------------------------------------+--------------+---------------------------------
  1   | hot_region_loop | hot_b64_bp4_r1_cold_1m_nstr_n131072_p256_np512_l0_sn1  | 100          | augmented_module_library.csv#280
  2   | hot_region_loop | hot_b64_bp3_r1_hot_16k_nstr_n1024_p2_np512_l3_sn1      | 100          | augmented_module_library.csv#118
  3   | hot_region_loop | hot_b64_bp2_r1_cold_512k_nstr_n65536_p128_np512_l3_sn4 | 100          | augmented_module_library.csv#58 
  4   | hot_region_loop | hot_b64_bp3_r1_hot_16k_rand_n1024_p2_np512_l0          | 100          | augmented_module_library.csv#120
  5   | hot_region_loop | hot_b64_bp4_r1_cold_128k_nstr_n16384_p32_np512_l3_sn4  | 100          | augmented_module_library.csv#243
  6   | hot_region_loop | hot_b64_bp4_r1_dtlb_128m_pstr_n32768_p32768_np1_l0_sp1 | 100          | augmented_module_library.csv#305

## Predicted Sum vs Measured Combo

  metric             | predicted_sum | measured      | delta        | rel_error 
  -------------------+---------------+---------------+--------------+-----------
  instructions:u     | 699630.486000 | 712687.000000 | 13056.514000 | +1.87%    
  br_retired:u       | 135205.972000 | 137331.000000 | 2125.028000  | +1.57%    
  br_mis_pred:u      | 156.948000    | 480.000000    | 323.052000   | +205.83%  
  l1i_cache:u        | 94444.984000  | 99190.000000  | 4745.016000  | +5.02%    
  l1i_cache_refill:u | 4.341000      | 1312.000000   | 1307.659000  | +30123.45%
  l1d_cache:u        | 67794.458000  | 71365.000000  | 3570.542000  | +5.27%    
  l1d_cache_refill:u | 6078.627000   | 3124.000000   | -2954.627000 | -48.61%   
  l1d_tlb:u          | 69257.356000  | 74637.000000  | 5379.644000  | +7.77%    
  l1d_tlb_refill:u   | 399.236000    | 619.000000    | 219.764000   | +55.05%   
  l2d_cache:u        | 68748.955000  | 96024.000000  | 27275.045000 | +39.67%   
  l2d_cache_refill:u | 2445.476000   | 16164.000000  | 13718.524000 | +560.98%  
  l2d_tlb:u          | 399.387000    | 657.000000    | 257.613000   | +64.50%   
  l2d_tlb_refill:u   | 0.189000      | 52.000000     | 51.811000    | +27413.23%
  ll_cache:u         | 2441.719000   | 15070.000000  | 12628.281000 | +517.19%  
  ll_cache_miss:u    | 71.995000     | 1567.000000   | 1495.005000  | +2076.54% 
