# Trial 035

## Summary

- elapsed_seconds: 5.810
- fit_feasible_continuous: False
- fit_feasible_integer: False
- integer_max_box_violation: 0.845336
- fit_vs_perturbed_max_abs_rel_error: 1.464713
- fit_vs_perturbed_rms_rel_error: 0.581217

## Random Source Templates

  template | module          | case                                                             | random_repeat | source                            | params_json
  ---------+-----------------+------------------------------------------------------------------+---------------+-----------------------------------+------------
  S1       | fetch_amplifier | fetch_b128_d2_bp2_s16_r1_cold_512k_nstr_n65536_p128_np512_l1_sn4 | 79            | augmented_module_library.csv#1730 |            
  S2       | fetch_amplifier | fetch_b128_d4_bp1_s16_r1_cold_128k_nstr_n16384_p32_np512_l4_sn1  | 60            | augmented_module_library.csv#1926 |            
  S3       | fetch_amplifier | fetch_b64_d4_bp2_s16_r1_cold_512k_nstr_n65536_p128_np512_l0_sn16 | 76            | augmented_module_library.csv#1098 |            
  S4       | fetch_amplifier | fetch_b64_d1_bp4_s16_r1_cold_512k_nstr_n65536_p128_np512_l2_sn1  | 11            | augmented_module_library.csv#578  |            
  S5       | hot_region_loop | hot_b64_bp4_r1_cold_512k_nstr_n65536_p128_np512_l1_sn1           | 73            | augmented_module_library.csv#259  |            

## Fitted Integer Templates

  template | module          | case                                                             | repeat_count | source                           
  ---------+-----------------+------------------------------------------------------------------+--------------+----------------------------------
  F1       | fetch_amplifier | fetch_b128_d4_bp1_s16_r1_cold_512k_nstr_n65536_p128_np512_l2_sn1 | 102          | augmented_module_library.csv#1943
  F2       | fetch_amplifier | fetch_b128_d4_bp4_s16_r1_cold_128k_nstr_n16384_p32_np512_l3_sn8  | 14           | augmented_module_library.csv#2134
  F3       | fetch_amplifier | fetch_b128_d2_bp4_s16_r1_cold_1m_nstr_n131072_p256_np512_l1_sn8  | 19           | augmented_module_library.csv#1861
  F4       | hot_region_loop | hot_b64_bp4_r1_cold_1m_nstr_n131072_p256_np512_l1_sn16           | 14           | augmented_module_library.csv#287 
  F5       | fetch_amplifier | fetch_b64_d1_bp2_s16_r1_cold_128k_rand_n16384_p32_np512_l1       | 26           | augmented_module_library.csv#461 
  F6       | fetch_amplifier | fetch_b128_d1_bp2_s16_r1_hot_16k_nstr_n1024_p2_np512_l2_sn1      | 18           | augmented_module_library.csv#1377
  F7       | hot_region_loop | hot_b64_bp2_r1_cold_1m_nstr_n131072_p256_np512_l0_sn1            | 88           | augmented_module_library.csv#70  
  F8       | fetch_amplifier | fetch_b64_d2_bp1_s16_r1_cold_128k_nstr_n16384_p32_np512_l1_sn4   | 32           | augmented_module_library.csv#655 

## Metrics

  metric             | original      | perturb | perturbed     | fitted        | fit_vs_perturbed
  -------------------+---------------+---------+---------------+---------------+-----------------
  instructions:u     | 606485.249920 | +2.18%  | 619726.098224 | 643324.885820 | +3.81%          
  br_retired:u       | 103494.977270 | -1.50%  | 101942.199851 | 101320.111080 | -0.61%          
  br_mis_pred:u      | 8312.499480   | +9.25%  | 9081.401363   | 9471.925470   | +4.30%          
  l1i_cache:u        | 185416.475410 | +9.74%  | 203469.809729 | 195503.841800 | -3.92%          
  l1i_cache_refill:u | 0.151480      | -9.56%  | 0.136994      | 0.092030      | -32.82%         
  l1i_tlb:u          | 185416.475410 | +9.39%  | 202822.177324 | 195503.841800 | -3.61%          
  l1i_tlb_refill:u   | 0.002250      | +10.00% | 0.002475      | 0.003970      | +60.41%         
  l2i_cache:u        | 0.151440      | +8.89%  | 0.164901      | 0.091970      | -44.23%         
  l2i_cache_refill:u | 0.054520      | +2.50%  | 0.055881      | 0.062030      | +11.00%         
  l2i_tlb:u          | 0.004330      | -6.58%  | 0.004045      | 0.007590      | +87.64%         
  l2i_tlb_refill:u   | 0.000920      | -7.39%  | 0.000852      | 0.002100      | +146.47%        
  l1d_cache:u        | 96811.645860  | -9.78%  | 87342.956189  | 89569.452120  | +2.55%          
  l1d_cache_refill:u | 2425.255540   | +4.32%  | 2530.065159   | 2540.836060   | +0.43%          
  l1d_tlb:u          | 100481.129670 | +6.97%  | 107481.649349 | 102895.920320 | -4.27%          
  l1d_tlb_refill:u   | 187.546170    | +5.36%  | 197.603827    | 13.332990     | -93.25%         
  l2d_cache:u        | 42698.775280  | -9.53%  | 38629.212549  | 38706.796100  | +0.20%          
  l2d_cache_refill:u | 2066.322060   | -4.97%  | 1963.583359   | 2079.315340   | +5.89%          
  l2d_tlb:u          | 188.693720    | -1.85%  | 185.210302    | 13.340070     | -92.80%         
  l2d_tlb_refill:u   | 0.062530      | -6.14%  | 0.058691      | 0.004320      | -92.64%         
  ll_cache:u         | 2063.744740   | +8.68%  | 2242.778012   | 2076.661180   | -7.41%          
  ll_cache_miss:u    | 64.336330     | +9.28%  | 70.308396     | 3.843330      | -94.53%         
