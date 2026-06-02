# Trial 025

## Summary

- status: ok
- elapsed_seconds: 2.876
- max_abs_rel_error: 40136.221269
- mean_abs_rel_error: 2677.190794
- stable_max_abs_rel_error: 0.461762
- stable_mean_abs_rel_error: 0.118531
- stable_metric_min_predicted: 1000.0
- raw_output: `experiments/hot_fetch_combo_linearity/output/raw/trial_025.txt`

## Modules

  idx | module          | case                                                    | repeat_count | source                           
  ----+-----------------+---------------------------------------------------------+--------------+----------------------------------
  1   | hot_region_loop | hot_b64_bp4_r1_cold_512k_nstr_n65536_p128_np512_l2_sn1  | 100          | augmented_module_library.csv#263 
  2   | hot_region_loop | hot_b64_bp4_r1_cold_128k_nstr_n16384_p32_np512_l1_sn8   | 100          | augmented_module_library.csv#236 
  3   | fetch_amplifier | fetch_b128_d2_bp2_s16_r1_hot_16k_rand_n1024_p2_np512_l1 | 100          | augmented_module_library.csv#1696
  4   | hot_region_loop | hot_b64_bp2_r1_cold_512k_nstr_n65536_p128_np512_l1_sn16 | 5000         | augmented_module_library.csv#52  

## Predicted Sum vs Measured Combo

  metric             | predicted_sum  | measured       | delta         | rel_error   
  -------------------+----------------+----------------+---------------+-------------
  instructions:u     | 6248169.703000 | 6180249.000000 | -67920.703000 | -1.09%      
  br_retired:u       | 816352.796000  | 798479.000000  | -17873.796000 | -2.19%      
  br_mis_pred:u      | 6126.814000    | 6999.000000    | 872.186000    | +14.24%     
  l1i_cache:u        | 909379.469000  | 904426.000000  | -4953.469000  | -0.54%      
  l1i_cache_refill:u | 0.034980       | 1404.000000    | 1403.965020   | +4013622.13%
  l1d_cache:u        | 490525.263000  | 459090.000000  | -31435.263000 | -6.41%      
  l1d_cache_refill:u | 66848.563000   | 74475.000000   | 7626.437000   | +11.41%     
  l1d_tlb:u          | 528835.696000  | 498778.000000  | -30057.696000 | -5.68%      
  l1d_tlb_refill:u   | 11457.665000   | 11636.000000   | 178.335000    | +1.56%      
  l2d_cache:u        | 1496807.736000 | 1541681.000000 | 44873.264000  | +3.00%      
  l2d_cache_refill:u | 133901.532000  | 174496.000000  | 40594.468000  | +30.32%     
  l2d_tlb:u          | 11464.400000   | 11696.000000   | 231.600000    | +2.02%      
  l2d_tlb_refill:u   | 3.128000       | 66.000000      | 62.872000     | +2009.97%   
  ll_cache:u         | 133845.949000  | 173284.000000  | 39438.051000  | +29.47%     
  ll_cache_miss:u    | 39097.919000   | 21044.000000   | -18053.919000 | -46.18%     
