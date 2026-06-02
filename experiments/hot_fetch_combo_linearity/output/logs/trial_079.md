# Trial 079

## Summary

- status: ok
- elapsed_seconds: 3.792
- max_abs_rel_error: 108.626931
- mean_abs_rel_error: 7.851063
- stable_max_abs_rel_error: 108.626931
- stable_mean_abs_rel_error: 7.865816
- stable_metric_min_predicted: 1000.0
- raw_output: `experiments/hot_fetch_combo_linearity/output/raw/trial_079.txt`

## Modules

  idx | module              | case                                                            | repeat_count | source                           
  ----+---------------------+-----------------------------------------------------------------+--------------+----------------------------------
  1   | fetch_amplifier     | fetch_b64_d1_bp1_s16_r1_cold_128k_nstr_n16384_p32_np512_l4_sn16 | 5000         | augmented_module_library.csv#354 
  2   | fetch_amplifier     | fetch_b128_d1_bp4_s16_r1_hot_16k_nstr_n1024_p2_np512_l0_sn1     | 100          | augmented_module_library.csv#1480
  3   | cold_block_sequence | cold_b2500_d8_linear_cold_512k_nstr_n65536_p128_np512_l2_sn8    | 100          | augmented_module_library.csv#2995
  4   | hot_region_loop     | hot_b64_bp2_r1_cold_128k_nstr_n16384_p32_np512_l2_sn4           | 100          | augmented_module_library.csv#29  

## Predicted Sum vs Measured Combo

  metric             | predicted_sum   | measured        | delta         | rel_error 
  -------------------+-----------------+-----------------+---------------+-----------
  instructions:u     | 15473499.977158 | 15405474.000000 | -68025.977158 | -0.44%    
  br_retired:u       | 1753278.265548  | 1735382.000000  | -17896.265548 | -1.02%    
  br_mis_pred:u      | 348435.082163   | 370016.000000   | 21580.917837  | +6.19%    
  l1i_cache:u        | 5742188.472009  | 5933195.000000  | 191006.527991 | +3.33%    
  l1i_cache_refill:u | 4786.223580     | 524699.000000   | 519912.776420 | +10862.69%
  l1d_cache:u        | 3744535.153349  | 3705189.000000  | -39346.153349 | -1.05%    
  l1d_cache_refill:u | 258456.764002   | 267050.000000   | 8593.235998   | +3.32%    
  l1d_tlb:u          | 4795654.337263  | 4781659.000000  | -13995.337263 | -0.29%    
  l1d_tlb_refill:u   | 55065.537361    | 57645.000000    | 2579.462639   | +4.68%    
  l2d_cache:u        | 7056366.557004  | 7172070.000000  | 115703.442996 | +1.64%    
  l2d_cache_refill:u | 638441.557549   | 766291.000000   | 127849.442451 | +20.03%   
  l2d_tlb:u          | 55078.791955    | 59031.000000    | 3952.208045   | +7.18%    
  l2d_tlb_refill:u   | 8.907385        | 77.000000       | 68.092615     | +764.45%  
  ll_cache:u         | 428284.979717   | 463241.000000   | 34956.020283  | +8.16%    
  ll_cache_miss:u    | 13710.344510    | 1081.000000     | -12629.344510 | -92.12%   
