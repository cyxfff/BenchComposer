# Trial 022

## Summary

- status: ok
- elapsed_seconds: 2.648
- max_abs_rel_error: 11553.902630
- mean_abs_rel_error: 770.300468
- stable_max_abs_rel_error: 0.162032
- stable_mean_abs_rel_error: 0.043171
- stable_metric_min_predicted: 1000.0
- raw_output: `experiments/hot_fetch_combo_linearity/output/raw/trial_022.txt`

## Modules

  idx | module          | case                                                            | repeat_count | source                           
  ----+-----------------+-----------------------------------------------------------------+--------------+----------------------------------
  1   | fetch_amplifier | fetch_b128_d4_bp2_s16_r1_hot_16k_nstr_n1024_p2_np512_l4_sn1     | 100          | augmented_module_library.csv#2009
  2   | hot_region_loop | hot_b64_bp3_r1_dtlb_128m_pstr_n32768_p32768_np1_l3_sp1          | 100          | augmented_module_library.csv#203 
  3   | fetch_amplifier | fetch_b128_d4_bp4_s16_r1_cold_128k_nstr_n16384_p32_np512_l0_sn1 | 100          | augmented_module_library.csv#2120
  4   | hot_region_loop | hot_b64_bp4_r1_cold_128k_nstr_n16384_p32_np512_l2_sn16          | 100          | augmented_module_library.csv#241 

## Predicted Sum vs Measured Combo

  metric             | predicted_sum | measured      | delta        | rel_error   
  -------------------+---------------+---------------+--------------+-------------
  instructions:u     | 786629.297747 | 797223.000000 | 10593.702253 | +1.35%      
  br_retired:u       | 164605.725064 | 166381.000000 | 1775.274936  | +1.08%      
  br_mis_pred:u      | 5721.011384   | 6648.000000   | 926.988616   | +16.20%     
  l1i_cache:u        | 175668.940317 | 185788.000000 | 10119.059683 | +5.76%      
  l1i_cache_refill:u | 0.144874      | 1674.000000   | 1673.855126  | +1155390.26%
  l1d_cache:u        | 121804.584133 | 125102.000000 | 3297.415867  | +2.71%      
  l1d_cache_refill:u | 21758.659052  | 21405.000000  | -353.659052  | -1.63%      
  l1d_tlb:u          | 163223.259640 | 168066.000000 | 4842.740360  | +2.97%      
  l1d_tlb_refill:u   | 19941.922151  | 20222.000000  | 280.077849   | +1.40%      
  l2d_cache:u        | 145854.372767 | 153244.000000 | 7389.627233  | +5.07%      
  l2d_cache_refill:u | 43122.059703  | 49009.000000  | 5886.940297  | +13.65%     
  l2d_tlb:u          | 19948.415046  | 20273.000000  | 324.584954   | +1.63%      
  l2d_tlb_refill:u   | 19244.142570  | 19335.000000  | 90.857430    | +0.47%      
  ll_cache:u         | 42597.227836  | 45232.000000  | 2634.772164  | +6.19%      
  ll_cache_miss:u    | 39806.846114  | 39670.000000  | -136.846114  | -0.34%      
