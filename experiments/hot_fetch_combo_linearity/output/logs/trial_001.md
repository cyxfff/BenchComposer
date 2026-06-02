# Trial 001

## Summary

- status: ok
- elapsed_seconds: 2.467
- max_abs_rel_error: 38095.795291
- mean_abs_rel_error: 2607.305847
- stable_max_abs_rel_error: 0.684284
- stable_mean_abs_rel_error: 0.146338
- stable_metric_min_predicted: 1000.0
- raw_output: `experiments/hot_fetch_combo_linearity/output/raw/trial_001.txt`

## Modules

  idx | module          | case                                                  | repeat_count | source                          
  ----+-----------------+-------------------------------------------------------+--------------+---------------------------------
  1   | hot_region_loop | hot_b64_bp4_r1_hot_4k_nstr_n512_p1_np512_l4_sn1       | 100          | augmented_module_library.csv#214
  2   | hot_region_loop | hot_b64_bp3_r1_cold_128k_nstr_n16384_p32_np512_l4_sn1 | 100          | augmented_module_library.csv#141
  3   | hot_region_loop | hot_b64_bp2_r1_hot_4k_nstr_n512_p1_np512_l2_sn1       | 100          | augmented_module_library.csv#2  
  4   | hot_region_loop | hot_b64_bp3_r1_hot_4k_rand_n512_p1_np512_l3           | 100          | augmented_module_library.csv#113

## Predicted Sum vs Measured Combo

  metric             | predicted_sum | measured      | delta        | rel_error   
  -------------------+---------------+---------------+--------------+-------------
  instructions:u     | 515220.321000 | 525655.000000 | 10434.679000 | +2.03%      
  br_retired:u       | 82403.981000  | 84165.000000  | 1761.019000  | +2.14%      
  br_mis_pred:u      | 125.219000    | 438.000000    | 312.781000   | +249.79%    
  l1i_cache:u        | 70017.060000  | 73823.000000  | 3805.940000  | +5.44%      
  l1i_cache_refill:u | 0.030580      | 1165.000000   | 1164.969420  | +3809579.53%
  l1d_cache:u        | 91595.862000  | 94346.000000  | 2750.138000  | +3.00%      
  l1d_cache_refill:u | 1299.762000   | 1077.000000   | -222.762000  | -17.14%     
  l1d_tlb:u          | 92111.739000  | 96044.000000  | 3932.261000  | +4.27%      
  l1d_tlb_refill:u   | 53.531000     | 230.000000    | 176.469000   | +329.66%    
  l2d_cache:u        | 7150.220000   | 12043.000000  | 4892.780000  | +68.43%     
  l2d_cache_refill:u | 13.006000     | 3963.000000   | 3949.994000  | +30370.55%  
  l2d_tlb:u          | 53.609000     | 251.000000    | 197.391000   | +368.20%    
  l2d_tlb_refill:u   | 0.030000      | 9.000000      | 8.970000     | +29900.00%  
  ll_cache:u         | 11.002000     | 3001.000000   | 2989.998000  | +27176.86%  
  ll_cache_miss:u    | 1.972000      | 256.000000    | 254.028000   | +12881.74%  
