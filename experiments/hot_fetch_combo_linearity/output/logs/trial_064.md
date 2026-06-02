# Trial 064

## Summary

- status: ok
- elapsed_seconds: 3.270
- max_abs_rel_error: 105.570227
- mean_abs_rel_error: 7.054405
- stable_max_abs_rel_error: 105.570227
- stable_mean_abs_rel_error: 7.054405
- stable_metric_min_predicted: 1000.0
- raw_output: `experiments/hot_fetch_combo_linearity/output/raw/trial_064.txt`

## Modules

  idx | module              | case                                                     | repeat_count | source                           
  ----+---------------------+----------------------------------------------------------+--------------+----------------------------------
  1   | cold_block_sequence | cold_b1000_d2_linear_dtlb_128m_rand_n32768_p32768_np1_l1 | 100          | augmented_module_library.csv#2411
  2   | hot_region_loop     | hot_b64_bp3_r1_cold_512k_nstr_n65536_p128_np512_l3_sn1   | 100          | augmented_module_library.csv#162 
  3   | hot_region_loop     | hot_b64_bp2_r1_cold_128k_nstr_n16384_p32_np512_l4_sn4    | 100          | augmented_module_library.csv#37  
  4   | hot_region_loop     | hot_b64_bp3_r1_cold_128k_nstr_n16384_p32_np512_l2_sn4    | 100          | augmented_module_library.csv#134 

## Predicted Sum vs Measured Combo

  metric             | predicted_sum  | measured       | delta         | rel_error 
  -------------------+----------------+----------------+---------------+-----------
  instructions:u     | 2636412.982519 | 2646885.000000 | 10472.017481  | +0.40%    
  br_retired:u       | 256522.072713  | 258279.000000  | 1756.927287   | +0.68%    
  br_mis_pred:u      | 50055.124215   | 50895.000000   | 839.875785    | +1.68%    
  l1i_cache:u        | 1112961.785300 | 1092289.000000 | -20672.785300 | -1.86%    
  l1i_cache_refill:u | 1050.443479    | 111946.000000  | 110895.556521 | +10557.02%
  l1d_cache:u        | 418594.492665  | 421310.000000  | 2715.507335   | +0.65%    
  l1d_cache_refill:u | 104680.939205  | 104198.000000  | -482.939205   | -0.46%    
  l1d_tlb:u          | 718632.841884  | 710643.000000  | -7989.841884  | -1.11%    
  l1d_tlb_refill:u   | 101440.967058  | 101643.000000  | 202.032942    | +0.20%    
  l2d_cache:u        | 776421.551349  | 796215.000000  | 19793.448651  | +2.55%    
  l2d_cache_refill:u | 253688.563601  | 274881.000000  | 21192.436399  | +8.35%    
  l2d_tlb:u          | 101824.667259  | 102079.000000  | 254.332741    | +0.25%    
  l2d_tlb_refill:u   | 100508.735069  | 100643.000000  | 134.264931    | +0.13%    
  ll_cache:u         | 238919.283880  | 250902.000000  | 11982.716120  | +5.02%    
  ll_cache_miss:u    | 223812.426723  | 226599.000000  | 2786.573277   | +1.25%    
