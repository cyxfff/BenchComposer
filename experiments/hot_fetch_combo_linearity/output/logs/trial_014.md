# Trial 014

## Summary

- status: ok
- elapsed_seconds: 4.283
- max_abs_rel_error: 221.870704
- mean_abs_rel_error: 22.135536
- stable_max_abs_rel_error: 99.845087
- stable_mean_abs_rel_error: 7.991327
- stable_metric_min_predicted: 1000.0
- raw_output: `experiments/hot_fetch_combo_linearity/output/raw/trial_014.txt`

## Modules

  idx | module          | case                                                         | repeat_count | source                           
  ----+-----------------+--------------------------------------------------------------+--------------+----------------------------------
  1   | itlb            | itlb_f2048_l1_r1_cold_512k_nstr_n65536_p128_np512_l0_sn16    | 100          | augmented_module_library.csv#7293
  2   | hot_region_loop | hot_b64_bp4_r1_cold_128k_nstr_n16384_p32_np512_l4_sn4        | 100          | augmented_module_library.csv#247 
  3   | fetch_amplifier | fetch_b128_d2_bp1_s16_r1_cold_512k_rand_n65536_p128_np512_l1 | 100          | augmented_module_library.csv#1641
  4   | fetch_amplifier | fetch_b64_d2_bp2_s16_r1_hot_4k_rand_n512_p1_np512_l2         | 100          | augmented_module_library.csv#742 

## Predicted Sum vs Measured Combo

  metric             | predicted_sum  | measured       | delta         | rel_error 
  -------------------+----------------+----------------+---------------+-----------
  instructions:u     | 3861993.174569 | 3872362.000000 | 10368.825431  | +0.27%    
  br_retired:u       | 298918.197483  | 300660.000000  | 1741.802517   | +0.58%    
  br_mis_pred:u      | 9122.832666    | 10283.000000   | 1160.167334   | +12.72%   
  l1i_cache:u        | 607146.770968  | 634201.000000  | 27054.229032  | +4.46%    
  l1i_cache_refill:u | 6032.629030    | 608361.000000  | 602328.370970 | +9984.51% 
  l1d_cache:u        | 107034.690062  | 109649.000000  | 2614.309938   | +2.44%    
  l1d_cache_refill:u | 12886.846250   | 13360.000000   | 473.153750    | +3.67%    
  l1d_tlb:u          | 121611.949848  | 125357.000000  | 3745.050152   | +3.08%    
  l1d_tlb_refill:u   | 10122.917139   | 10508.000000   | 385.082861    | +3.80%    
  l2d_cache:u        | 876734.987679  | 892409.000000  | 15674.012321  | +1.79%    
  l2d_cache_refill:u | 610118.879070  | 629552.000000  | 19433.120930  | +3.19%    
  l2d_tlb:u          | 10135.150124   | 10556.000000   | 420.849876    | +4.15%    
  l2d_tlb_refill:u   | 1.014041       | 226.000000     | 224.985959    | +22187.07%
  ll_cache:u         | 3668.637553    | 17025.000000   | 13356.362447  | +364.07%  
  ll_cache_miss:u    | 75.050641      | 546.000000     | 470.949359    | +627.51%  
