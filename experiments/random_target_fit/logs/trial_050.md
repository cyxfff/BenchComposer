# Trial 050

## Summary

- elapsed_seconds: 15.756
- fit_feasible_continuous: False
- fit_feasible_integer: False
- integer_max_box_violation: 0.899985
- fit_vs_perturbed_max_abs_rel_error: 0.999985
- fit_vs_perturbed_rms_rel_error: 0.581985

## Random Source Templates

  template | module              | case                                                            | random_repeat | source                            | params_json
  ---------+---------------------+-----------------------------------------------------------------+---------------+-----------------------------------+------------
  S1       | fetch_amplifier     | fetch_b128_d1_bp2_s16_r1_hot_4k_rand_n512_p1_np512_l4           | 53            | augmented_module_library.csv#1374 |            
  S2       | fetch_amplifier     | fetch_b64_d1_bp4_s16_r1_cold_128k_nstr_n16384_p32_np512_l4_sn8  | 19            | augmented_module_library.csv#563  |            
  S3       | hot_region_loop     | hot_b64_bp4_r1_cold_128k_rand_n16384_p32_np512_l0               | 56            | augmented_module_library.csv#250  |            
  S4       | cold_block_sequence | cold_b5500_d8_linear_cold_512k_nstr_n65536_p128_np512_l0_sn4    | 21            | augmented_module_library.csv#3826 |            
  S5       | fetch_amplifier     | fetch_b64_d4_bp4_s16_r1_cold_128k_nstr_n16384_p32_np512_l1_sn1  | 51            | augmented_module_library.csv#1179 |            
  S6       | branch_pressure     | bpress_b64_bp4_a2048_r1_pstr_n8192_p8192_np1_sp65               | 27            | augmented_module_library.csv#7696 |            
  S7       | fetch_amplifier     | fetch_b64_d2_bp1_s16_r1_cold_512k_nstr_n65536_p128_np512_l2_sn1 | 16            | augmented_module_library.csv#683  |            

## Fitted Integer Templates

  template | module          | case                                                             | repeat_count | source                           
  ---------+-----------------+------------------------------------------------------------------+--------------+----------------------------------
  F1       | fetch_amplifier | fetch_b64_d2_bp2_s16_r1_dtlb_128m_rand_n32768_p32768_np1_l1      | 90           | augmented_module_library.csv#836 
  F2       | fetch_amplifier | fetch_b128_d2_bp4_s16_r1_dtlb_128m_pstr_n32768_p32768_np1_l1_sp1 | 175          | augmented_module_library.csv#1881
  F3       | fetch_amplifier | fetch_b128_d4_bp4_s16_r1_cold_1m_rand_n131072_p256_np512_l1      | 94           | augmented_module_library.csv#2191
  F4       | fetch_amplifier | fetch_b128_d2_bp1_s16_r1_cold_1m_rand_n131072_p256_np512_l2      | 82           | augmented_module_library.csv#1667

## Metrics

  metric             | original       | perturb | perturbed      | fitted         | fit_vs_perturbed
  -------------------+----------------+---------+----------------+----------------+-----------------
  instructions:u     | 2495096.832634 | +7.43%  | 2680395.569763 | 1138648.210006 | -57.52%         
  br_retired:u       | 231856.865696  | +9.49%  | 253867.153415  | 259961.483761  | +2.40%          
  br_mis_pred:u      | 23475.599993   | -1.73%  | 23070.298688   | 21748.137604   | -5.73%          
  l1i_cache:u        | 663988.050109  | +8.01%  | 717142.613127  | 430949.985990  | -39.91%         
  l1i_cache_refill:u | 10430.625430   | +5.78%  | 11033.503847   | 15.574977      | -99.86%         
  l1i_tlb:u          | 663988.050109  | +4.22%  | 692007.209761  | 430949.985990  | -37.72%         
  l1i_tlb_refill:u   | 174.361458     | +5.03%  | 183.126180     | 0.002774       | -100.00%        
  l2i_cache:u        | 10430.619264   | -1.91%  | 10231.224625   | 15.589941      | -99.85%         
  l2i_cache_refill:u | 8260.103588    | +2.17%  | 8439.408930    | 11.328393      | -99.87%         
  l2i_tlb:u          | 174.920111     | -0.49%  | 174.055933     | 0.008967       | -99.99%         
  l2i_tlb_refill:u   | 0.305128       | +9.92%  | 0.335404       | 0.002004       | -99.40%         
  l1d_cache:u        | 143970.005540  | -5.74%  | 135701.474924  | 182751.575191  | +34.67%         
  l1d_cache_refill:u | 56392.625070   | +6.46%  | 60037.049303   | 58120.006910   | -3.19%          
  l1d_tlb:u          | 279053.147830  | +5.00%  | 292999.053845  | 279546.803848  | -4.59%          
  l1d_tlb_refill:u   | 55482.264520   | -1.84%  | 54463.547476   | 58247.478621   | +6.95%          
  l2d_cache:u        | 288010.601080  | -1.51%  | 283666.207621  | 263617.997826  | -7.07%          
  l2d_cache_refill:u | 112491.000900  | +3.67%  | 116620.625663  | 107866.793945  | -7.51%          
  l2d_tlb:u          | 55500.948690   | -8.22%  | 50939.581985   | 58268.983649   | +14.39%         
  l2d_tlb_refill:u   | 55347.886250   | +7.37%  | 59427.148568   | 28224.316056   | -52.51%         
  ll_cache:u         | 111303.480990  | +8.15%  | 120379.114601  | 106788.055958  | -11.29%         
  ll_cache_miss:u    | 51936.780440   | +0.64%  | 52268.790263   | 63863.601374   | +22.18%         
