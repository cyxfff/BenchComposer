# Trial 001

## Summary

- elapsed_seconds: 8.997
- fit_feasible_continuous: False
- fit_feasible_integer: False
- integer_max_box_violation: 0.884443
- fit_vs_perturbed_max_abs_rel_error: 0.984443
- fit_vs_perturbed_rms_rel_error: 0.441639

## Random Source Templates

  template | module          | case                                                             | random_repeat | source                            | params_json
  ---------+-----------------+------------------------------------------------------------------+---------------+-----------------------------------+------------
  S1       | fetch_amplifier | fetch_b128_d4_bp2_s16_r1_cold_128k_nstr_n16384_p32_np512_l1_sn16 | 72            | augmented_module_library.csv#2022 |            
  S2       | hot_region_loop | hot_b64_bp4_r1_hot_4k_nstr_n512_p1_np512_l1_sn1                  | 33            | augmented_module_library.csv#211  |            
  S3       | hot_region_loop | hot_b64_bp2_r1_cold_128k_nstr_n16384_p32_np512_l1_sn8            | 71            | augmented_module_library.csv#26   |            

## Fitted Integer Templates

  template | module          | case                                                            | repeat_count | source                           
  ---------+-----------------+-----------------------------------------------------------------+--------------+----------------------------------
  F1       | fetch_amplifier | fetch_b64_d4_bp4_s16_r1_cold_128k_nstr_n16384_p32_np512_l1_sn16 | 131          | augmented_module_library.csv#1182
  F2       | hot_region_loop | hot_b64_bp2_r1_cold_128k_nstr_n16384_p32_np512_l1_sn16          | 15           | augmented_module_library.csv#27  
  F3       | hot_region_loop | hot_b64_bp2_r1_cold_1m_nstr_n131072_p256_np512_l0_sn1           | 63           | augmented_module_library.csv#70  
  F4       | fetch_amplifier | fetch_b64_d4_bp1_s16_r1_cold_128k_nstr_n16384_p32_np512_l4_sn4  | 17           | augmented_module_library.csv#982 

## Metrics

  metric             | original      | perturb | perturbed     | fitted        | fit_vs_perturbed
  -------------------+---------------+---------+---------------+---------------+-----------------
  instructions:u     | 304384.955130 | +7.04%  | 325815.526359 | 281243.479330 | -13.68%         
  br_retired:u       | 52041.751930  | +2.70%  | 53448.491905  | 61286.249190  | +14.66%         
  br_mis_pred:u      | 2239.382700   | +9.13%  | 2443.756045   | 2202.712470   | -9.86%          
  l1i_cache:u        | 68452.291900  | -0.99%  | 67775.477794  | 67571.500140  | -0.30%          
  l1i_cache_refill:u | 0.026890      | -8.39%  | 0.024634      | 0.030390      | +23.37%         
  l1i_tlb:u          | 68452.291900  | -3.46%  | 66084.361698  | 67571.500140  | +2.25%          
  l1i_tlb_refill:u   | 0.001530      | +7.90%  | 0.001651      | 0.001730      | +4.79%          
  l2i_cache:u        | 0.026900      | +4.14%  | 0.028015      | 0.030380      | +8.44%          
  l2i_cache_refill:u | 0.018640      | -9.87%  | 0.016801      | 0.020180      | +20.11%         
  l2i_tlb:u          | 0.003190      | -5.89%  | 0.003002      | 0.003160      | +5.26%          
  l2i_tlb_refill:u   | 0.000700      | -8.47%  | 0.000641      | 0.000820      | +27.98%         
  l1d_cache:u        | 30803.597620  | -6.05%  | 28940.545281  | 29255.111200  | +1.09%          
  l1d_cache_refill:u | 2443.227780   | -3.48%  | 2358.298222   | 2406.212740   | +2.03%          
  l1d_tlb:u          | 32168.824820  | -9.87%  | 28992.816022  | 31389.580510  | +8.27%          
  l1d_tlb_refill:u   | 409.181360    | -1.80%  | 401.796187    | 375.432400    | -6.56%          
  l2d_cache:u        | 44663.932820  | +7.43%  | 47980.660055  | 47886.105190  | -0.20%          
  l2d_cache_refill:u | 3.968520      | +8.12%  | 4.290936      | 0.069910      | -98.37%         
  l2d_tlb:u          | 409.228920    | -3.52%  | 394.830034    | 375.856800    | -4.81%          
  l2d_tlb_refill:u   | 0.037890      | -4.00%  | 0.036375      | 0.000930      | -97.44%         
  ll_cache:u         | 2.896710      | +6.85%  | 3.095064      | 0.048150      | -98.44%         
  ll_cache_miss:u    | 0.963080      | +5.17%  | 1.012914      | 0.020650      | -97.96%         
