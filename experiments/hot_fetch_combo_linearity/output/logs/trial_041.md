# Trial 041

## Summary

- status: ok
- elapsed_seconds: 3.207
- max_abs_rel_error: 2050.320979
- mean_abs_rel_error: 150.897904
- stable_max_abs_rel_error: 0.778998
- stable_mean_abs_rel_error: 0.121904
- stable_metric_min_predicted: 1000.0
- raw_output: `experiments/hot_fetch_combo_linearity/output/raw/trial_041.txt`

## Modules

  idx | module          | case                                                             | repeat_count | source                           
  ----+-----------------+------------------------------------------------------------------+--------------+----------------------------------
  1   | fetch_amplifier | fetch_b128_d2_bp1_s16_r1_cold_512k_nstr_n65536_p128_np512_l2_sn1 | 100          | augmented_module_library.csv#1628
  2   | fetch_pressure  | fpress_b128_d1_bp4_s16_a512_r1_lin_n512_p1_np512                 | 100          | augmented_module_library.csv#7698
  3   | hot_region_loop | hot_b64_bp2_r1_cold_128k_rand_n16384_p32_np512_l0                | 100          | augmented_module_library.csv#40  
  4   | fetch_amplifier | fetch_b128_d2_bp2_s16_r1_cold_1m_nstr_n131072_p256_np512_l4_sn16 | 100          | augmented_module_library.csv#1769

## Predicted Sum vs Measured Combo

  metric             | predicted_sum  | measured       | delta        | rel_error  
  -------------------+----------------+----------------+--------------+------------
  instructions:u     | 1144633.653597 | 1154403.000000 | 9769.346403  | +0.85%     
  br_retired:u       | 196404.327929  | 198042.000000  | 1637.672071  | +0.83%     
  br_mis_pred:u      | 25148.250322   | 26377.000000   | 1228.749678  | +4.89%     
  l1i_cache:u        | 434517.378041  | 462090.000000  | 27572.621959 | +6.35%     
  l1i_cache_refill:u | 0.872608       | 1790.000000    | 1789.127392  | +205032.10%
  l1d_cache:u        | 264840.867472  | 267098.000000  | 2257.132528  | +0.85%     
  l1d_cache_refill:u | 11056.374797   | 12949.000000   | 1892.625203  | +17.12%    
  l1d_tlb:u          | 308230.234364  | 311907.000000  | 3676.765636  | +1.19%     
  l1d_tlb_refill:u   | 1861.137093    | 2026.000000    | 164.862907   | +8.86%     
  l2d_cache:u        | 226235.712753  | 233778.000000  | 7542.287247  | +3.33%     
  l2d_cache_refill:u | 74135.936998   | 84694.000000   | 10558.063002 | +14.24%    
  l2d_tlb:u          | 1866.086275    | 2051.000000    | 184.913725   | +9.91%     
  l2d_tlb_refill:u   | 0.545721       | 116.000000     | 115.454279   | +21156.28% 
  ll_cache:u         | 74034.634845   | 83030.000000   | 8995.365155  | +12.15%    
  ll_cache_miss:u    | 8018.023848    | 1772.000000    | -6246.023848 | -77.90%    
