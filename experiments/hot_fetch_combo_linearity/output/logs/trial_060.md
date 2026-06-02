# Trial 060

## Summary

- status: ok
- elapsed_seconds: 4.648
- max_abs_rel_error: 99.774847
- mean_abs_rel_error: 8.370345
- stable_max_abs_rel_error: 99.774847
- stable_mean_abs_rel_error: 7.221364
- stable_metric_min_predicted: 1000.0
- raw_output: `experiments/hot_fetch_combo_linearity/output/raw/trial_060.txt`

## Modules

  idx | module              | case                                                    | repeat_count | source                           
  ----+---------------------+---------------------------------------------------------+--------------+----------------------------------
  1   | hot_region_loop     | hot_b64_bp4_r1_cold_1m_nstr_n131072_p256_np512_l0_sn16  | 100          | augmented_module_library.csv#283 
  2   | hot_region_loop     | hot_b64_bp4_r1_cold_512k_nstr_n65536_p128_np512_l0_sn16 | 100          | augmented_module_library.csv#258 
  3   | cold_block_sequence | cold_b5500_d2_linear_hot_16k_rand_n1024_p2_np512_l1     | 100          | augmented_module_library.csv#3586
  4   | fetch_pressure      | fpress_b128_d1_bp2_s16_a512_r1_lin_n512_p1_np512        | 100          | augmented_module_library.csv#7697

## Predicted Sum vs Measured Combo

  metric             | predicted_sum   | measured        | delta          | rel_error
  -------------------+-----------------+-----------------+----------------+----------
  instructions:u     | 12993848.655364 | 13003875.000000 | 10026.344636   | +0.08%   
  br_retired:u       | 1219526.870921  | 1221190.000000  | 1663.129079    | +0.14%   
  br_mis_pred:u      | 287704.899924   | 288525.000000   | 820.100076     | +0.29%   
  l1i_cache:u        | 4999022.003357  | 5275426.000000  | 276403.996643  | +5.53%   
  l1i_cache_refill:u | 11163.539653    | 1125004.000000  | 1113840.460347 | +9977.48%
  l1d_cache:u        | 2055572.084201  | 2059890.000000  | 4317.915799    | +0.21%   
  l1d_cache_refill:u | 135539.853359   | 112042.000000   | -23497.853359  | -17.34%  
  l1d_tlb:u          | 2154823.064500  | 2206208.000000  | 51384.935500   | +2.38%   
  l1d_tlb_refill:u   | 3635.198326     | 3951.000000     | 315.801674     | +8.69%   
  l2d_cache:u        | 1657010.511257  | 1753983.000000  | 96972.488743   | +5.85%   
  l2d_cache_refill:u | 1043881.338045  | 1086262.000000  | 42380.661955   | +4.06%   
  l2d_tlb:u          | 4038.464145     | 4243.000000     | 204.535855     | +5.06%   
  l2d_tlb_refill:u   | 2.003452        | 51.000000       | 48.996548      | +2445.61%
  ll_cache:u         | 62669.153394    | 74157.000000    | 11487.846606   | +18.33%  
  ll_cache_miss:u    | 4236.010731     | 1505.000000     | -2731.010731   | -64.47%  
