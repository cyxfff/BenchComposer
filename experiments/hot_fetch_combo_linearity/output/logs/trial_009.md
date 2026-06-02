# Trial 009

## Summary

- status: ok
- elapsed_seconds: 2.631
- max_abs_rel_error: 37733.584450
- mean_abs_rel_error: 2566.576328
- stable_max_abs_rel_error: 1.599698
- stable_mean_abs_rel_error: 0.332987
- stable_metric_min_predicted: 1000.0
- raw_output: `experiments/hot_fetch_combo_linearity/output/raw/trial_009.txt`

## Modules

  idx | module          | case                                                   | repeat_count | source                          
  ----+-----------------+--------------------------------------------------------+--------------+---------------------------------
  1   | hot_region_loop | hot_b64_bp4_r1_cold_128k_rand_n16384_p32_np512_l2      | 100          | augmented_module_library.csv#252
  2   | hot_region_loop | hot_b64_bp4_r1_cold_512k_nstr_n65536_p128_np512_l4_sn8 | 100          | augmented_module_library.csv#273
  3   | hot_region_loop | hot_b64_bp3_r1_cold_512k_nstr_n65536_p128_np512_l0_sn1 | 100          | augmented_module_library.csv#150
  4   | hot_region_loop | hot_b64_bp4_r1_hot_16k_rand_n1024_p2_np512_l3          | 100          | augmented_module_library.csv#228

## Predicted Sum vs Measured Combo

  metric             | predicted_sum | measured      | delta        | rel_error   
  -------------------+---------------+---------------+--------------+-------------
  instructions:u     | 487620.431000 | 497995.000000 | 10374.569000 | +2.13%      
  br_retired:u       | 101203.991000 | 102956.000000 | 1752.009000  | +1.73%      
  br_mis_pred:u      | 85.773000     | 449.000000    | 363.227000   | +423.47%    
  l1i_cache:u        | 65728.755000  | 70138.000000  | 4409.245000  | +6.71%      
  l1i_cache_refill:u | 0.029840      | 1126.000000   | 1125.970160  | +3773358.45%
  l1d_cache:u        | 65206.443000  | 68059.000000  | 2852.557000  | +4.37%      
  l1d_cache_refill:u | 8313.693000   | 8939.000000   | 625.307000   | +7.52%      
  l1d_tlb:u          | 68528.360000  | 72017.000000  | 3488.640000  | +5.09%      
  l1d_tlb_refill:u   | 1642.549000   | 1463.000000   | -179.549000  | -10.93%     
  l2d_cache:u        | 113272.948000 | 125913.000000 | 12640.052000 | +11.16%     
  l2d_cache_refill:u | 8859.489000   | 23032.000000  | 14172.511000 | +159.97%    
  l2d_tlb:u          | 1643.504000   | 1499.000000   | -144.504000  | -8.79%      
  l2d_tlb_refill:u   | 0.261000      | 195.000000    | 194.739000   | +74612.64%  
  ll_cache:u         | 8856.324000   | 21953.000000  | 13096.676000 | +147.88%    
  ll_cache_miss:u    | 249.825000    | 3007.000000   | 2757.175000  | +1103.64%   
