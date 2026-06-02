# Trial 050

## Summary

- status: ok
- elapsed_seconds: 2.564
- max_abs_rel_error: 41321.242488
- mean_abs_rel_error: 2761.248621
- stable_max_abs_rel_error: 0.441449
- stable_mean_abs_rel_error: 0.086062
- stable_metric_min_predicted: 1000.0
- raw_output: `experiments/hot_fetch_combo_linearity/output/raw/trial_050.txt`

## Modules

  idx | module          | case                                                             | repeat_count | source                           
  ----+-----------------+------------------------------------------------------------------+--------------+----------------------------------
  1   | fetch_amplifier | fetch_b128_d1_bp2_s16_r1_cold_128k_nstr_n16384_p32_np512_l1_sn16 | 100          | augmented_module_library.csv#1392
  2   | hot_region_loop | hot_b64_bp2_r1_hot_16k_rand_n1024_p2_np512_l2                    | 100          | augmented_module_library.csv#17  
  3   | hot_region_loop | hot_b64_bp4_r1_cold_128k_nstr_n16384_p32_np512_l0_sn8            | 100          | augmented_module_library.csv#232 
  4   | fetch_amplifier | fetch_b128_d1_bp2_s16_r1_cold_128k_nstr_n16384_p32_np512_l1_sn4  | 5000         | augmented_module_library.csv#1390

## Predicted Sum vs Measured Combo

  metric             | predicted_sum   | measured        | delta          | rel_error   
  -------------------+-----------------+-----------------+----------------+-------------
  instructions:u     | 18745167.273893 | 18677399.000000 | -67768.273893  | -0.36%      
  br_retired:u       | 3360952.270065  | 3343102.000000  | -17850.270065  | -0.53%      
  br_mis_pred:u      | 632869.230478   | 659238.000000   | 26368.769522   | +4.17%      
  l1i_cache:u        | 8672549.917056  | 8849186.000000  | 176636.082944  | +2.04%      
  l1i_cache_refill:u | 0.043342        | 1791.000000     | 1790.956658    | +4132124.25%
  l1d_cache:u        | 4059396.014888  | 4017456.000000  | -41940.014888  | -1.03%      
  l1d_cache_refill:u | 50569.940218    | 72894.000000    | 22324.059782   | +44.14%     
  l1d_tlb:u          | 5985300.514219  | 5967763.000000  | -17537.514219  | -0.29%      
  l1d_tlb_refill:u   | 7365.823033     | 7520.000000     | 154.176967     | +2.09%      
  l2d_cache:u        | 1774131.443435  | 1256780.000000  | -517351.443435 | -29.16%     
  l2d_cache_refill:u | 272.580582      | 8645.000000     | 8372.419418    | +3071.54%   
  l2d_tlb:u          | 7622.174955     | 7793.000000     | 170.825045     | +2.24%      
  l2d_tlb_refill:u   | 3.277666        | 93.000000       | 89.722334      | +2737.38%   
  ll_cache:u         | 226.783785      | 7261.000000     | 7034.216215    | +3101.73%   
  ll_cache_miss:u    | 134.746788      | 1148.000000     | 1013.253212    | +751.97%    
