# Trial 063

## Summary

- status: ok
- elapsed_seconds: 2.732
- max_abs_rel_error: 956.609222
- mean_abs_rel_error: 63.894146
- stable_max_abs_rel_error: 0.553606
- stable_mean_abs_rel_error: 0.128784
- stable_metric_min_predicted: 1000.0
- raw_output: `experiments/hot_fetch_combo_linearity/output/raw/trial_063.txt`

## Modules

  idx | module          | case                                                            | repeat_count | source                           
  ----+-----------------+-----------------------------------------------------------------+--------------+----------------------------------
  1   | fetch_pressure  | fpress_b256_d1_bp2_s16_a2048_r1_lin_n512_p1_np512               | 100          | augmented_module_library.csv#7699
  2   | hot_region_loop | hot_b64_bp4_r1_dtlb_128m_pstr_n32768_p32768_np1_l1_sp1          | 100          | augmented_module_library.csv#306 
  3   | fetch_amplifier | fetch_b128_d1_bp1_s16_r1_cold_128k_nstr_n16384_p32_np512_l4_sn1 | 100          | augmented_module_library.csv#1296
  4   | fetch_amplifier | fetch_b64_d4_bp4_s16_r1_hot_4k_rand_n512_p1_np512_l3            | 100          | augmented_module_library.csv#1163

## Predicted Sum vs Measured Combo

  metric             | predicted_sum  | measured       | delta        | rel_error 
  -------------------+----------------+----------------+--------------+-----------
  instructions:u     | 1561365.870909 | 1571068.000000 | 9702.129091  | +0.62%    
  br_retired:u       | 244869.472196  | 246470.000000  | 1600.527804  | +0.65%    
  br_mis_pred:u      | 39059.170297   | 40385.000000   | 1325.829703  | +3.39%    
  l1i_cache:u        | 588050.462014  | 601852.000000  | 13801.537986 | +2.35%    
  l1i_cache_refill:u | 2.207581       | 2114.000000    | 2111.792419  | +95660.92%
  l1d_cache:u        | 491032.373293  | 493243.000000  | 2210.626707  | +0.45%    
  l1d_cache_refill:u | 9136.609799    | 7890.000000    | -1246.609799 | -13.64%   
  l1d_tlb:u          | 618565.687760  | 624206.000000  | 5640.312240  | +0.91%    
  l1d_tlb_refill:u   | 6775.300997    | 6994.000000    | 218.699003   | +3.23%    
  l2d_cache:u        | 48749.469159   | 65447.000000   | 16697.530841 | +34.25%   
  l2d_cache_refill:u | 13269.128497   | 20615.000000   | 7345.871503  | +55.36%   
  l2d_tlb:u          | 6786.841338    | 7034.000000    | 247.158662   | +3.64%    
  l2d_tlb_refill:u   | 6415.080290    | 6492.000000    | 76.919710    | +1.20%    
  ll_cache:u         | 12917.054025   | 17986.000000   | 5068.945975  | +39.24%   
  ll_cache_miss:u    | 12121.803497   | 14710.000000   | 2588.196503  | +21.35%   
