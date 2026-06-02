# Trial 081

## Summary

- status: ok
- elapsed_seconds: 5.983
- max_abs_rel_error: 100.240290
- mean_abs_rel_error: 6.695689
- stable_max_abs_rel_error: 100.240290
- stable_mean_abs_rel_error: 6.695689
- stable_metric_min_predicted: 1000.0
- raw_output: `experiments/hot_fetch_combo_linearity/output/raw/trial_081.txt`

## Modules

  idx | module              | case                                                            | repeat_count | source                           
  ----+---------------------+-----------------------------------------------------------------+--------------+----------------------------------
  1   | fetch_amplifier     | fetch_b64_d4_bp2_s16_r1_dtlb_128m_pstr_n32768_p32768_np1_l4_sp1 | 100          | augmented_module_library.csv#1149
  2   | hot_region_loop     | hot_b64_bp2_r1_dtlb_128m_pstr_n32768_p32768_np1_l2_sp1          | 100          | augmented_module_library.csv#97  
  3   | cold_block_sequence | cold_b7000_d8_linear_cold_512k_nstr_n65536_p128_np512_l1_sn8    | 100          | augmented_module_library.csv#4251
  4   | fetch_amplifier     | fetch_b64_d1_bp2_s16_r1_cold_512k_nstr_n65536_p128_np512_l3_sn1 | 100          | augmented_module_library.csv#477 

## Predicted Sum vs Measured Combo

  metric             | predicted_sum   | measured        | delta          | rel_error 
  -------------------+-----------------+-----------------+----------------+-----------
  instructions:u     | 13335323.398199 | 13345849.000000 | 10525.601801   | +0.08%    
  br_retired:u       | 946963.339449   | 948704.000000   | 1740.660551    | +0.18%    
  br_mis_pred:u      | 94960.832521    | 96209.000000    | 1248.167479    | +1.31%    
  l1i_cache:u        | 3612246.335459  | 3681211.000000  | 68964.664541   | +1.91%    
  l1i_cache_refill:u | 13967.571590    | 1414081.000000  | 1400113.428410 | +10024.03%
  l1d_cache:u        | 1244806.463981  | 1246226.000000  | 1419.536019    | +0.11%    
  l1d_cache_refill:u | 181192.492800   | 180093.000000   | -1099.492800   | -0.61%    
  l1d_tlb:u          | 1371304.883409  | 1372730.000000  | 1425.116591    | +0.10%    
  l1d_tlb_refill:u   | 53679.086431    | 53941.000000    | 261.913569     | +0.49%    
  l2d_cache:u        | 4653480.101873  | 4827187.000000  | 173706.898127  | +3.73%    
  l2d_cache_refill:u | 2276572.003640  | 2323973.000000  | 47400.996360   | +2.08%    
  l2d_tlb:u          | 53779.058748    | 54001.000000    | 221.941252     | +0.41%    
  l2d_tlb_refill:u   | 38522.146292    | 38816.000000    | 293.853708     | +0.76%    
  ll_cache:u         | 884771.795414   | 908326.000000   | 23554.204586   | +2.66%    
  ll_cache_miss:u    | 113443.069665   | 107711.000000   | -5732.069665   | -5.05%    
