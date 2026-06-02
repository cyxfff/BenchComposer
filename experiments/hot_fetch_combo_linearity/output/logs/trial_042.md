# Trial 042

## Summary

- status: ok
- elapsed_seconds: 2.909
- max_abs_rel_error: 43609.657966
- mean_abs_rel_error: 2943.633081
- stable_max_abs_rel_error: 2.019369
- stable_mean_abs_rel_error: 0.436245
- stable_metric_min_predicted: 1000.0
- raw_output: `experiments/hot_fetch_combo_linearity/output/raw/trial_042.txt`

## Modules

  idx | module          | case                                                      | repeat_count | source                           
  ----+-----------------+-----------------------------------------------------------+--------------+----------------------------------
  1   | fetch_amplifier | fetch_b128_d2_bp4_s16_r1_hot_4k_rand_n512_p1_np512_l0     | 100          | augmented_module_library.csv#1790
  2   | fetch_amplifier | fetch_b128_d1_bp2_s16_r1_hot_4k_nstr_n512_p1_np512_l0_sn1 | 100          | augmented_module_library.csv#1365
  3   | hot_region_loop | hot_b64_bp2_r1_cold_1m_nstr_n131072_p256_np512_l2_sn1     | 100          | augmented_module_library.csv#78  
  4   | fetch_amplifier | fetch_b64_d2_bp2_s16_r1_hot_4k_rand_n512_p1_np512_l3      | 100          | augmented_module_library.csv#743 

## Predicted Sum vs Measured Combo

  metric             | predicted_sum | measured      | delta        | rel_error   
  -------------------+---------------+---------------+--------------+-------------
  instructions:u     | 908520.315000 | 918904.000000 | 10383.685000 | +1.14%      
  br_retired:u       | 183103.970000 | 184857.000000 | 1753.030000  | +0.96%      
  br_mis_pred:u      | 21001.537000  | 23172.000000  | 2170.463000  | +10.33%     
  l1i_cache:u        | 352645.378000 | 363294.000000 | 10648.622000 | +3.02%      
  l1i_cache_refill:u | 0.036780      | 1604.000000   | 1603.963220  | +4360965.80%
  l1d_cache:u        | 150825.093000 | 154554.000000 | 3728.907000  | +2.47%      
  l1d_cache_refill:u | 542.415000    | 845.000000    | 302.585000   | +55.78%     
  l1d_tlb:u          | 189165.178000 | 196979.000000 | 7813.822000  | +4.13%      
  l1d_tlb_refill:u   | 26.887000     | 202.000000    | 175.113000   | +651.29%    
  l2d_cache:u        | 4429.723000   | 8141.000000   | 3711.277000  | +83.78%     
  l2d_cache_refill:u | 1171.768000   | 3538.000000   | 2366.232000  | +201.94%    
  l2d_tlb:u          | 26.961000     | 244.000000    | 217.039000   | +805.01%    
  l2d_tlb_refill:u   | 0.129000      | 58.000000     | 57.871000    | +44861.24%  
  ll_cache:u         | 1169.089000   | 2161.000000   | 991.911000   | +84.84%     
  ll_cache_miss:u    | 13.661000     | 1068.000000   | 1054.339000  | +7717.88%   
