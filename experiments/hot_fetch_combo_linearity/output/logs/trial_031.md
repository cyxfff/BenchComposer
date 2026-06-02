# Trial 031

## Summary

- status: ok
- elapsed_seconds: 2.768
- max_abs_rel_error: 1723.267657
- mean_abs_rel_error: 123.881484
- stable_max_abs_rel_error: 0.570103
- stable_mean_abs_rel_error: 0.118532
- stable_metric_min_predicted: 1000.0
- raw_output: `experiments/hot_fetch_combo_linearity/output/raw/trial_031.txt`

## Modules

  idx | module          | case                                                   | repeat_count | source                           
  ----+-----------------+--------------------------------------------------------+--------------+----------------------------------
  1   | hot_region_loop | hot_b64_bp3_r1_cold_128k_nstr_n16384_p32_np512_l4_sn8  | 100          | augmented_module_library.csv#143 
  2   | fetch_pressure  | fpress_b128_d1_bp2_s16_a512_r1_lin_n512_p1_np512       | 100          | augmented_module_library.csv#7697
  3   | hot_region_loop | hot_b64_bp3_r1_cold_128k_nstr_n16384_p32_np512_l2_sn4  | 100          | augmented_module_library.csv#134 
  4   | hot_region_loop | hot_b64_bp4_r1_cold_512k_nstr_n65536_p128_np512_l1_sn1 | 100          | augmented_module_library.csv#259 

## Predicted Sum vs Measured Combo

  metric             | predicted_sum | measured      | delta         | rel_error  
  -------------------+---------------+---------------+---------------+------------
  instructions:u     | 770826.271000 | 780635.000000 | 9808.729000   | +1.27%     
  br_retired:u       | 133402.890000 | 135047.000000 | 1644.110000   | +1.23%     
  br_mis_pred:u      | 12530.842000  | 13338.000000  | 807.158000    | +6.44%     
  l1i_cache:u        | 224605.690000 | 232573.000000 | 7967.310000   | +3.55%     
  l1i_cache_refill:u | 0.797440      | 1375.000000   | 1374.202560   | +172326.77%
  l1d_cache:u        | 168932.714000 | 171830.000000 | 2897.286000   | +1.72%     
  l1d_cache_refill:u | 3001.714000   | 4713.000000   | 1711.286000   | +57.01%    
  l1d_tlb:u          | 207766.425000 | 213300.000000 | 5533.575000   | +2.66%     
  l1d_tlb_refill:u   | 631.070000    | 802.000000    | 170.930000    | +27.09%    
  l2d_cache:u        | 126474.854000 | 99987.000000  | -26487.854000 | -20.94%    
  l2d_cache_refill:u | 468.539000    | 7926.000000   | 7457.461000   | +1591.64%  
  l2d_tlb:u          | 633.436000    | 843.000000    | 209.564000    | +33.08%    
  l2d_tlb_refill:u   | 0.611000      | 41.000000     | 40.389000     | +6610.31%  
  ll_cache:u         | 383.883000    | 6762.000000   | 6378.117000   | +1661.47%  
  ll_cache_miss:u    | 8.275000      | 296.000000    | 287.725000    | +3477.04%  
