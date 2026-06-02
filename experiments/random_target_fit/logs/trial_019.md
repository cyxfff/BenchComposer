# Trial 019

## Summary

- elapsed_seconds: 15.064
- fit_feasible_continuous: False
- fit_feasible_integer: False
- integer_max_box_violation: 0.897312
- fit_vs_perturbed_max_abs_rel_error: 0.997312
- fit_vs_perturbed_rms_rel_error: 0.442209

## Random Source Templates

  template | module              | case                                                            | random_repeat | source                            | params_json
  ---------+---------------------+-----------------------------------------------------------------+---------------+-----------------------------------+------------
  S1       | fetch_amplifier     | fetch_b128_d1_bp4_s16_r1_cold_128k_rand_n16384_p32_np512_l1     | 45            | augmented_module_library.csv#1511 |            
  S2       | fetch_amplifier     | fetch_b64_d2_bp2_s16_r1_cold_512k_nstr_n65536_p128_np512_l4_sn4 | 35            | augmented_module_library.csv#797  |            
  S3       | branch_pressure     | bpress_b64_bp4_a512_r1_lin_n512_p1_np512                        | 75            | augmented_module_library.csv#7693 |            
  S4       | branch_pressure     | bpress_b64_bp2_a2048_r1_pstr_n8192_p8192_np1_sp65               | 9             | augmented_module_library.csv#7692 |            
  S5       | hot_region_loop     | hot_b64_bp4_r1_cold_1m_nstr_n131072_p256_np512_l1_sn4           | 77            | augmented_module_library.csv#285  |            
  S6       | fetch_amplifier     | fetch_b64_d1_bp4_s16_r1_cold_512k_nstr_n65536_p128_np512_l4_sn1 | 72            | augmented_module_library.csv#586  |            
  S7       | cold_block_sequence | cold_b2500_d8_linear_cold_1m_nstr_n131072_p256_np512_l0_sn8     | 46            | augmented_module_library.csv#3012 |            
  S8       | cold_block_sequence | cold_b2500_d1_linear_dtlb_128m_rand_n32768_p32768_np1_l2        | 18            | augmented_module_library.csv#2727 |            

## Fitted Integer Templates

  template | module              | case                                                            | repeat_count | source                           
  ---------+---------------------+-----------------------------------------------------------------+--------------+----------------------------------
  F1       | fetch_amplifier     | fetch_b64_d1_bp1_s16_r1_dtlb_128m_pstr_n32768_p32768_np1_l1_sp1 | 1214         | augmented_module_library.csv#411 
  F2       | cold_block_sequence | cold_b1000_d8_linear_cold_1m_rand_n131072_p256_np512_l2         | 9            | augmented_module_library.csv#2612
  F3       | hot_region_loop     | hot_b64_bp2_r1_cold_512k_nstr_n65536_p128_np512_l3_sn16         | 268          | augmented_module_library.csv#60  
  F4       | branch_pressure     | bpress_b64_bp2_a2048_r1_pstr_n8192_p8192_np1_sp65               | 10           | augmented_module_library.csv#7692
  F5       | hot_region_loop     | hot_b64_bp2_r1_cold_1m_nstr_n131072_p256_np512_l0_sn8           | 348          | augmented_module_library.csv#72  

## Metrics

  metric             | original       | perturb | perturbed      | fitted         | fit_vs_perturbed
  -------------------+----------------+---------+----------------+----------------+-----------------
  instructions:u     | 3910303.561680 | +2.19%  | 3996064.312990 | 3148760.913893 | -21.20%         
  br_retired:u       | 405001.002282  | -8.83%  | 369236.651060  | 423057.939088  | +14.58%         
  br_mis_pred:u      | 70787.969738   | +9.58%  | 77566.361644   | 74518.063035   | -3.93%          
  l1i_cache:u        | 1296514.107967 | +6.67%  | 1382987.668458 | 1217023.116271 | -12.00%         
  l1i_cache_refill:u | 9923.941427    | +9.45%  | 10862.047662   | 11218.108138   | +3.28%          
  l1i_tlb:u          | 1296514.107967 | -0.03%  | 1296179.918195 | 1217023.116271 | -6.11%          
  l1i_tlb_refill:u   | 165.719967     | -4.44%  | 158.357832     | 0.425731       | -99.73%         
  l2i_cache:u        | 9923.931879    | +9.12%  | 10828.581123   | 11218.049133   | +3.60%          
  l2i_cache_refill:u | 3620.314761    | -2.82%  | 3518.323847    | 119.975354     | -96.59%         
  l2i_tlb:u          | 235.407796     | -9.51%  | 213.016053     | 0.795000       | -99.63%         
  l2i_tlb_refill:u   | 85.042285      | +7.97%  | 91.822445      | 0.259396       | -99.72%         
  l1d_cache:u        | 570598.084977  | -4.78%  | 543331.181236  | 611502.768076  | +12.55%         
  l1d_cache_refill:u | 124882.008971  | +5.35%  | 131567.058463  | 124677.096346  | -5.24%          
  l1d_tlb:u          | 973936.441274  | +3.43%  | 1007357.840711 | 1087214.101687 | +7.93%          
  l1d_tlb_refill:u   | 109691.932924  | +7.92%  | 118384.205108  | 120703.099322  | +1.96%          
  l2d_cache:u        | 972942.627648  | -8.44%  | 890854.088197  | 868350.530121  | -2.53%          
  l2d_cache_refill:u | 333982.680167  | +5.40%  | 352028.640035  | 284494.781451  | -19.18%         
  l2d_tlb:u          | 110141.248136  | +8.88%  | 119919.887229  | 121929.182524  | +1.68%          
  l2d_tlb_refill:u   | 108926.810901  | -5.42%  | 103021.983037  | 98447.799510   | -4.44%          
  ll_cache:u         | 239546.638437  | -1.88%  | 235040.200587  | 281346.919630  | +19.70%         
  ll_cache_miss:u    | 191638.367638  | +0.88%  | 193316.351260  | 195424.219384  | +1.09%          
