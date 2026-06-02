# Trial 078

## Summary

- status: ok
- elapsed_seconds: 2.676
- max_abs_rel_error: 977.709424
- mean_abs_rel_error: 66.972263
- stable_max_abs_rel_error: 1.076063
- stable_mean_abs_rel_error: 0.213504
- stable_metric_min_predicted: 1000.0
- raw_output: `experiments/hot_fetch_combo_linearity/output/raw/trial_078.txt`

## Modules

  idx | module          | case                                                   | repeat_count | source                           
  ----+-----------------+--------------------------------------------------------+--------------+----------------------------------
  1   | hot_region_loop | hot_b64_bp3_r1_cold_512k_nstr_n65536_p128_np512_l3_sn1 | 5000         | augmented_module_library.csv#162 
  2   | hot_region_loop | hot_b64_bp2_r1_cold_512k_nstr_n65536_p128_np512_l0_sn4 | 100          | augmented_module_library.csv#46  
  3   | hot_region_loop | hot_b64_bp2_r1_cold_128k_rand_n16384_p32_np512_l0      | 100          | augmented_module_library.csv#40  
  4   | fetch_pressure  | fpress_b256_d1_bp2_s16_a2048_r1_lin_n512_p1_np512      | 100          | augmented_module_library.csv#7699

## Predicted Sum vs Measured Combo

  metric             | predicted_sum  | measured       | delta         | rel_error 
  -------------------+----------------+----------------+---------------+-----------
  instructions:u     | 7473815.172667 | 7405054.000000 | -68761.172667 | -0.92%    
  br_retired:u       | 1186918.290000 | 1168881.000000 | -18037.290000 | -1.52%    
  br_mis_pred:u      | 25405.105000   | 26195.000000   | 789.895000    | +3.11%    
  l1i_cache:u        | 1230394.624000 | 1218988.000000 | -11406.624000 | -0.93%    
  l1i_cache_refill:u | 2.171227       | 2125.000000    | 2122.828773   | +97770.94%
  l1d_cache:u        | 1398849.792333 | 1366976.000000 | -31873.792333 | -2.28%    
  l1d_cache_refill:u | 36459.063333   | 41410.000000   | 4950.936667   | +13.58%   
  l1d_tlb:u          | 1480621.290000 | 1450991.000000 | -29630.290000 | -2.00%    
  l1d_tlb_refill:u   | 2010.259333    | 2171.000000    | 160.740667    | +8.00%    
  l2d_cache:u        | 320800.346000  | 331012.000000  | 10211.654000  | +3.18%    
  l2d_cache_refill:u | 26982.323667   | 56017.000000   | 29034.676333  | +107.61%  
  l2d_tlb:u          | 2013.648333    | 2207.000000    | 193.351667    | +9.60%    
  l2d_tlb_refill:u   | 1.968000       | 46.000000      | 44.032000     | +2237.40% 
  ll_cache:u         | 26753.772000   | 54439.000000   | 27685.228000  | +103.48%  
  ll_cache_miss:u    | 311.044000     | 914.000000     | 602.956000    | +193.85%  
