# Trial 047

## Summary

- elapsed_seconds: 5.991
- fit_feasible_continuous: False
- fit_feasible_integer: False
- integer_max_box_violation: 0.859665
- fit_vs_perturbed_max_abs_rel_error: 0.972492
- fit_vs_perturbed_rms_rel_error: 0.323164

## Random Source Templates

  template | module          | case                                                             | random_repeat | source                            | params_json
  ---------+-----------------+------------------------------------------------------------------+---------------+-----------------------------------+------------
  S1       | fetch_amplifier | fetch_b128_d2_bp1_s16_r1_cold_1m_nstr_n131072_p256_np512_l4_sn4  | 51            | augmented_module_library.csv#1662 |            
  S2       | fetch_amplifier | fetch_b128_d2_bp4_s16_r1_cold_512k_nstr_n65536_p128_np512_l2_sn1 | 34            | augmented_module_library.csv#1838 |            
  S3       | fetch_amplifier | fetch_b128_d2_bp4_s16_r1_cold_128k_nstr_n16384_p32_np512_l2_sn16 | 38            | augmented_module_library.csv#1816 |            
  S4       | fetch_amplifier | fetch_b64_d4_bp4_s16_r1_cold_128k_nstr_n16384_p32_np512_l3_sn1   | 75            | augmented_module_library.csv#1187 |            
  S5       | fetch_amplifier | fetch_b128_d4_bp1_s16_r1_cold_128k_nstr_n16384_p32_np512_l4_sn1  | 46            | augmented_module_library.csv#1926 |            
  S6       | hot_region_loop | hot_b64_bp3_r1_cold_128k_rand_n16384_p32_np512_l1                | 4             | augmented_module_library.csv#146  |            

## Fitted Integer Templates

  template | module          | case                                                             | repeat_count | source                           
  ---------+-----------------+------------------------------------------------------------------+--------------+----------------------------------
  F1       | fetch_amplifier | fetch_b64_d2_bp2_s16_r1_cold_512k_nstr_n65536_p128_np512_l1_sn16 | 113          | augmented_module_library.csv#787 
  F2       | hot_region_loop | hot_b64_bp4_r1_cold_1m_nstr_n131072_p256_np512_l4_sn1            | 142          | augmented_module_library.csv#296 
  F3       | fetch_amplifier | fetch_b128_d2_bp2_s16_r1_cold_128k_nstr_n16384_p32_np512_l2_sn16 | 13           | augmented_module_library.csv#1711
  F4       | fetch_amplifier | fetch_b128_d1_bp1_s16_r1_cold_1m_nstr_n131072_p256_np512_l4_sn4  | 28           | augmented_module_library.csv#1347
  F5       | fetch_amplifier | fetch_b64_d1_bp4_s16_r1_hot_4k_rand_n512_p1_np512_l4             | 26           | augmented_module_library.csv#534 
  F6       | hot_region_loop | hot_b64_bp4_r1_cold_128k_nstr_n16384_p32_np512_l4_sn16           | 19           | augmented_module_library.csv#249 
  F7       | fetch_amplifier | fetch_b128_d4_bp4_s16_r1_cold_512k_nstr_n65536_p128_np512_l0_sn1 | 32           | augmented_module_library.csv#2145

## Metrics

  metric             | original      | perturb | perturbed     | fitted        | fit_vs_perturbed
  -------------------+---------------+---------+---------------+---------------+-----------------
  instructions:u     | 637448.753196 | +7.07%  | 682531.833979 | 665750.970070 | -2.46%          
  br_retired:u       | 119510.495831 | +8.89%  | 130135.722549 | 129773.710670 | -0.28%          
  br_mis_pred:u      | 10158.166655  | +6.37%  | 10805.111874  | 10229.635870  | -5.33%          
  l1i_cache:u        | 214517.776075 | -9.46%  | 194226.281461 | 206056.477120 | +6.09%          
  l1i_cache_refill:u | 0.089500      | +9.31%  | 0.097833      | 0.120410      | +23.08%         
  l1i_tlb:u          | 214517.776075 | -5.64%  | 202416.448932 | 206056.477120 | +1.80%          
  l1i_tlb_refill:u   | 0.002938      | +4.99%  | 0.003085      | 0.003250      | +5.36%          
  l2i_cache:u        | 0.089449      | -9.22%  | 0.081206      | 0.120430      | +48.30%         
  l2i_cache_refill:u | 0.062185      | +5.68%  | 0.065715      | 0.062770      | -4.48%          
  l2i_tlb:u          | 0.005384      | +2.94%  | 0.005542      | 0.005810      | +4.84%          
  l2i_tlb_refill:u   | 0.001339      | +4.76%  | 0.001403      | 0.001310      | -6.60%          
  l1d_cache:u        | 140562.979410 | +5.45%  | 148230.238970 | 134112.085310 | -9.52%          
  l1d_cache_refill:u | 8069.402164   | -2.07%  | 7902.075090   | 7988.199350   | +1.09%          
  l1d_tlb:u          | 144034.393960 | -1.57%  | 141777.017332 | 153519.701650 | +8.28%          
  l1d_tlb_refill:u   | 731.281011    | +1.47%  | 742.051173    | 717.627760    | -3.29%          
  l2d_cache:u        | 119404.175357 | -9.41%  | 108165.649626 | 111158.857780 | +2.77%          
  l2d_cache_refill:u | 13018.141919  | -1.94%  | 12765.247446  | 13213.693930  | +3.51%          
  l2d_tlb:u          | 737.178443    | +0.05%  | 737.570076    | 736.030820    | -0.21%          
  l2d_tlb_refill:u   | 0.223135      | +6.71%  | 0.238111      | 0.006550      | -97.25%         
  ll_cache:u         | 13014.500563  | +5.83%  | 13773.006883  | 13209.416760  | -4.09%          
  ll_cache_miss:u    | 75.797617     | -3.67%  | 73.019598     | 2.945230      | -95.97%         
