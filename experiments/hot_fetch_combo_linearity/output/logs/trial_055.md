# Trial 055

## Summary

- status: ok
- elapsed_seconds: 3.605
- max_abs_rel_error: 2313.208048
- mean_abs_rel_error: 174.907824
- stable_max_abs_rel_error: 0.969507
- stable_mean_abs_rel_error: 0.268068
- stable_metric_min_predicted: 1000.0
- raw_output: `experiments/hot_fetch_combo_linearity/output/raw/trial_055.txt`

## Modules

  idx | module          | case                                                             | repeat_count | source                           
  ----+-----------------+------------------------------------------------------------------+--------------+----------------------------------
  1   | fetch_amplifier | fetch_b128_d4_bp4_s16_r1_cold_1m_nstr_n131072_p256_np512_l4_sn1  | 100          | augmented_module_library.csv#2186
  2   | fetch_pressure  | fpress_b128_d1_bp4_s16_a512_r1_lin_n512_p1_np512                 | 100          | augmented_module_library.csv#7698
  3   | hot_region_loop | hot_b64_bp3_r1_cold_1m_nstr_n131072_p256_np512_l3_sn4            | 100          | augmented_module_library.csv#188 
  4   | fetch_amplifier | fetch_b128_d1_bp2_s16_r1_cold_512k_nstr_n65536_p128_np512_l2_sn4 | 100          | augmented_module_library.csv#1419

## Predicted Sum vs Measured Combo

  metric             | predicted_sum  | measured       | delta         | rel_error  
  -------------------+----------------+----------------+---------------+------------
  instructions:u     | 1201026.163000 | 1210743.000000 | 9716.837000   | +0.81%     
  br_retired:u       | 248002.860000  | 249633.000000  | 1630.140000   | +0.66%     
  br_mis_pred:u      | 28040.966000   | 29447.000000   | 1406.034000   | +5.01%     
  l1i_cache:u        | 441653.622000  | 464401.000000  | 22747.378000  | +5.15%     
  l1i_cache_refill:u | 0.824040       | 1907.000000    | 1906.175960   | +231320.80%
  l1d_cache:u        | 300788.565000  | 302627.000000  | 1838.435000   | +0.61%     
  l1d_cache_refill:u | 4239.492000    | 6272.000000    | 2032.508000   | +47.94%    
  l1d_tlb:u          | 377659.947000  | 381973.000000  | 4313.053000   | +1.14%     
  l1d_tlb_refill:u   | 586.908000     | 770.000000     | 183.092000    | +31.20%    
  l2d_cache:u        | 154265.553000  | 120761.000000  | -33504.553000 | -21.72%    
  l2d_cache_refill:u | 17789.222000   | 35036.000000   | 17246.778000  | +96.95%    
  l2d_tlb:u          | 597.722000     | 812.000000     | 214.278000    | +35.85%    
  l2d_tlb_refill:u   | 0.789000       | 240.000000     | 239.211000    | +30318.25% 
  ll_cache:u         | 17707.075000   | 33302.000000   | 15594.925000  | +88.07%    
  ll_cache_miss:u    | 234.019000     | 1141.000000    | 906.981000    | +387.57%   
