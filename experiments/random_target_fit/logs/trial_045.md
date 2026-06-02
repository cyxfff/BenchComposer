# Trial 045

## Summary

- elapsed_seconds: 14.354
- fit_feasible_continuous: False
- fit_feasible_integer: False
- integer_max_box_violation: 0.879910
- fit_vs_perturbed_max_abs_rel_error: 0.979910
- fit_vs_perturbed_rms_rel_error: 0.282158

## Random Source Templates

  template | module          | case                                                             | random_repeat | source                            | params_json
  ---------+-----------------+------------------------------------------------------------------+---------------+-----------------------------------+------------
  S1       | hot_region_loop | hot_b64_bp4_r1_cold_1m_nstr_n131072_p256_np512_l3_sn16           | 22            | augmented_module_library.csv#295  |            
  S2       | fetch_amplifier | fetch_b128_d2_bp4_s16_r1_cold_1m_nstr_n131072_p256_np512_l2_sn4  | 56            | augmented_module_library.csv#1864 |            
  S3       | fetch_amplifier | fetch_b64_d1_bp1_s16_r1_cold_128k_nstr_n16384_p32_np512_l1_sn1   | 56            | augmented_module_library.csv#339  |            
  S4       | fetch_amplifier | fetch_b128_d2_bp4_s16_r1_cold_512k_nstr_n65536_p128_np512_l1_sn4 | 27            | augmented_module_library.csv#1835 |            
  S5       | fetch_amplifier | fetch_b128_d1_bp4_s16_r1_cold_128k_rand_n16384_p32_np512_l0      | 26            | augmented_module_library.csv#1510 |            
  S6       | data_pressure   | dpress_a256_r1_rand_n512_p512_np1                                | 77            | augmented_module_library.csv#7666 |            
  S7       | fetch_amplifier | fetch_b128_d1_bp4_s16_r1_cold_128k_nstr_n16384_p32_np512_l4_sn1  | 37            | augmented_module_library.csv#1506 |            
  S8       | fetch_amplifier | fetch_b64_d2_bp1_s16_r1_cold_128k_nstr_n16384_p32_np512_l3_sn1   | 67            | augmented_module_library.csv#662  |            

## Fitted Integer Templates

  template | module          | case                                                             | repeat_count | source                           
  ---------+-----------------+------------------------------------------------------------------+--------------+----------------------------------
  F1       | fetch_amplifier | fetch_b64_d1_bp1_s16_r1_cold_1m_rand_n131072_p256_np512_l1       | 123          | augmented_module_library.csv#406 
  F2       | data_pressure   | dpress_a4096_r1_pstr_n512_p512_np1_sp65                          | 3            | augmented_module_library.csv#7669
  F3       | fetch_amplifier | fetch_b128_d2_bp4_s16_r1_hot_4k_nstr_n512_p1_np512_l4_sn1        | 104          | augmented_module_library.csv#1789
  F4       | fetch_amplifier | fetch_b128_d2_bp2_s16_r1_cold_1m_nstr_n131072_p256_np512_l3_sn16 | 20           | augmented_module_library.csv#1765
  F5       | fetch_amplifier | fetch_b64_d2_bp1_s16_r1_cold_1m_nstr_n131072_p256_np512_l4_sn8   | 40           | augmented_module_library.csv#718 
  F6       | fetch_amplifier | fetch_b128_d2_bp4_s16_r1_cold_1m_nstr_n131072_p256_np512_l1_sn8  | 26           | augmented_module_library.csv#1861

## Metrics

  metric             | original      | perturb | perturbed     | fitted        | fit_vs_perturbed
  -------------------+---------------+---------+---------------+---------------+-----------------
  instructions:u     | 756125.899310 | -3.22%  | 731762.704241 | 790083.999135 | +7.97%          
  br_retired:u       | 157877.723970 | -3.05%  | 153056.535099 | 152760.561309 | -0.19%          
  br_mis_pred:u      | 18506.377450  | -3.52%  | 17854.422615  | 17877.788489  | +0.13%          
  l1i_cache:u        | 305756.986780 | +9.82%  | 335784.125152 | 317212.772764 | -5.53%          
  l1i_cache_refill:u | 5.513240      | -7.09%  | 5.122412      | 8.297032      | +61.98%         
  l1i_tlb:u          | 305756.986780 | +9.12%  | 333654.201746 | 317212.772764 | -4.93%          
  l1i_tlb_refill:u   | 0.393400      | -1.10%  | 0.389087      | 0.412995      | +6.14%          
  l2i_cache:u        | 5.523200      | +5.02%  | 5.800516      | 8.296970      | +43.04%         
  l2i_cache_refill:u | 5.147200      | +9.87%  | 5.655142      | 7.559577      | +33.68%         
  l2i_tlb:u          | 0.816310      | -3.59%  | 0.787040      | 0.799959      | +1.64%          
  l2i_tlb_refill:u   | 0.241630      | -6.55%  | 0.225804      | 0.231604      | +2.57%          
  l1d_cache:u        | 182303.687860 | +5.82%  | 192905.011395 | 183644.839474 | -4.80%          
  l1d_cache_refill:u | 23089.118430  | -4.21%  | 22117.310922  | 22077.497204  | -0.18%          
  l1d_tlb:u          | 241119.532420 | -7.47%  | 223096.024005 | 231330.805864 | +3.69%          
  l1d_tlb_refill:u   | 20381.508610  | -4.92%  | 19379.061194  | 20073.193116  | +3.58%          
  l2d_cache:u        | 156836.997390 | -2.51%  | 152897.575238 | 148124.364006 | -3.12%          
  l2d_cache_refill:u | 56142.963460  | -7.49%  | 51937.943729  | 53605.296614  | +3.21%          
  l2d_tlb:u          | 20407.084340  | +6.86%  | 21806.546414  | 20217.849161  | -7.29%          
  l2d_tlb_refill:u   | 251.870610    | +7.63%  | 271.093215    | 5.446389      | -97.99%         
  ll_cache:u         | 55650.854010  | -3.13%  | 53908.742701  | 53573.150351  | -0.62%          
  ll_cache_miss:u    | 825.165710    | +8.32%  | 893.858368    | 886.202222    | -0.86%          
