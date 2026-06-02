# Trial 029

## Summary

- status: ok
- elapsed_seconds: 2.649
- max_abs_rel_error: 44354.300860
- mean_abs_rel_error: 2968.866110
- stable_max_abs_rel_error: 2.032895
- stable_mean_abs_rel_error: 0.434556
- stable_metric_min_predicted: 1000.0
- raw_output: `experiments/hot_fetch_combo_linearity/output/raw/trial_029.txt`

## Modules

  idx | module          | case                                                       | repeat_count | source                           
  ----+-----------------+------------------------------------------------------------+--------------+----------------------------------
  1   | hot_region_loop | hot_b64_bp2_r1_cold_512k_nstr_n65536_p128_np512_l3_sn8     | 100          | augmented_module_library.csv#59  
  2   | fetch_amplifier | fetch_b128_d2_bp4_s16_r1_hot_4k_rand_n512_p1_np512_l0      | 5000         | augmented_module_library.csv#1790
  3   | hot_region_loop | hot_b64_bp3_r1_cold_512k_nstr_n65536_p128_np512_l0_sn8     | 100          | augmented_module_library.csv#152 
  4   | fetch_amplifier | fetch_b64_d1_bp4_s16_r1_hot_16k_nstr_n1024_p2_np512_l3_sn1 | 100          | augmented_module_library.csv#538 

## Predicted Sum vs Measured Combo

  metric             | predicted_sum   | measured        | delta         | rel_error   
  -------------------+-----------------+-----------------+---------------+-------------
  instructions:u     | 14325170.425000 | 14257179.000000 | -67991.425000 | -0.47%      
  br_retired:u       | 3955352.786000  | 3937473.000000  | -17879.786000 | -0.45%      
  br_mis_pred:u      | 305966.531000   | 331987.000000   | 26020.469000  | +8.50%      
  l1i_cache:u        | 5740744.632000  | 5998992.000000  | 258247.368000 | +4.50%      
  l1i_cache_refill:u | 0.034900        | 1548.000000     | 1547.965100   | +4435430.09%
  l1d_cache:u        | 1741087.619000  | 1710149.000000  | -30938.619000 | -1.78%      
  l1d_cache_refill:u | 1927.255000     | 2355.000000     | 427.745000    | +22.19%     
  l1d_tlb:u          | 1794799.272000  | 1762066.000000  | -32733.272000 | -1.82%      
  l1d_tlb_refill:u   | 361.989000      | 529.000000      | 167.011000    | +46.14%     
  l2d_cache:u        | 74388.165000    | 80456.000000    | 6067.835000   | +8.16%      
  l2d_cache_refill:u | 5683.349000     | 17237.000000    | 11553.651000  | +203.29%    
  l2d_tlb:u          | 363.132000      | 567.000000      | 203.868000    | +56.14%     
  l2d_tlb_refill:u   | 0.363000        | 42.000000       | 41.637000     | +11470.25%  
  ll_cache:u         | 5649.561000     | 16010.000000    | 10360.439000  | +183.38%    
  ll_cache_miss:u    | 17.209000       | 1026.000000     | 1008.791000   | +5862.00%   
