# Trial 022

## Summary

- elapsed_seconds: 15.555
- fit_feasible_continuous: False
- fit_feasible_integer: False
- integer_max_box_violation: 2.245705
- fit_vs_perturbed_max_abs_rel_error: 2.345705
- fit_vs_perturbed_rms_rel_error: 0.590785

## Random Source Templates

  template | module          | case                                                             | random_repeat | source                            | params_json
  ---------+-----------------+------------------------------------------------------------------+---------------+-----------------------------------+------------
  S1       | fetch_amplifier | fetch_b128_d2_bp1_s16_r1_cold_128k_nstr_n16384_p32_np512_l3_sn1  | 57            | augmented_module_library.csv#1607 |            
  S2       | hot_region_loop | hot_b64_bp4_r1_cold_128k_rand_n16384_p32_np512_l0                | 67            | augmented_module_library.csv#250  |            
  S3       | fetch_amplifier | fetch_b128_d4_bp4_s16_r1_cold_1m_nstr_n131072_p256_np512_l2_sn1  | 21            | augmented_module_library.csv#2178 |            
  S4       | fetch_amplifier | fetch_b64_d1_bp4_s16_r1_dtlb_128m_pstr_n32768_p32768_np1_l1_sp1  | 61            | augmented_module_library.csv#621  |            
  S5       | itlb            | itlb_f1024_l1_r1_cold_512k_nstr_n65536_p128_np512_l3_sn4         | 70            | augmented_module_library.csv#7093 |            
  S6       | fetch_amplifier | fetch_b64_d4_bp2_s16_r1_cold_512k_nstr_n65536_p128_np512_l1_sn16 | 77            | augmented_module_library.csv#1102 |            
  S7       | fetch_amplifier | fetch_b128_d2_bp2_s16_r1_cold_128k_nstr_n16384_p32_np512_l1_sn1  | 30            | augmented_module_library.csv#1704 |            

## Fitted Integer Templates

  template | module          | case                                                              | repeat_count | source                           
  ---------+-----------------+-------------------------------------------------------------------+--------------+----------------------------------
  F1       | fetch_amplifier | fetch_b128_d4_bp1_s16_r1_cold_512k_nstr_n65536_p128_np512_l3_sn16 | 403          | augmented_module_library.csv#1950
  F2       | itlb            | itlb_f512_l1_r1_dtlb_128m_pstr_n32768_p32768_np1_l2_sp1           | 2            | augmented_module_library.csv#6922

## Metrics

  metric             | original       | perturb | perturbed      | fitted         | fit_vs_perturbed
  -------------------+----------------+---------+----------------+----------------+-----------------
  instructions:u     | 1976106.343504 | +3.10%  | 2037322.332341 | 1159490.289244 | -43.09%         
  br_retired:u       | 189735.066540  | -4.82%  | 180581.631545  | 134452.956157  | -25.54%         
  br_mis_pred:u      | 10914.418708   | -5.13%  | 10354.393171   | 12098.079885   | +16.84%         
  l1i_cache:u        | 383988.691359  | -6.00%  | 360941.006200  | 307946.690162  | -14.68%         
  l1i_cache_refill:u | 2952.662895    | -1.37%  | 2912.194833    | 2966.054252    | +1.85%          
  l1i_tlb:u          | 383988.691359  | +9.42%  | 420174.935444  | 307946.690162  | -26.71%         
  l1i_tlb_refill:u   | 1030.009662    | +0.68%  | 1036.992907    | 1032.419343    | -0.44%          
  l2i_cache:u        | 2952.660997    | +3.25%  | 3048.635532    | 2966.072051    | -2.71%          
  l2i_cache_refill:u | 2947.637403    | +1.56%  | 2993.617146    | 2806.204420    | -6.26%          
  l2i_tlb:u          | 1030.040126    | +4.07%  | 1071.931870    | 1033.640937    | -3.57%          
  l2i_tlb_refill:u   | 122.158245     | +3.20%  | 126.063745     | 421.772061     | +234.57%        
  l1d_cache:u        | 319944.209373  | +2.35%  | 327475.170989  | 229124.162802  | -30.03%         
  l1d_cache_refill:u | 20700.458342   | +4.31%  | 21591.709798   | 27653.375719   | +28.07%         
  l1d_tlb:u          | 349487.516666  | -7.03%  | 324916.292940  | 243506.211735  | -25.06%         
  l1d_tlb_refill:u   | 6665.136940    | +10.00% | 7331.591259    | 7463.683187    | +1.80%          
  l2d_cache:u        | 873651.592721  | -5.09%  | 829162.872919  | 736822.277233  | -11.14%         
  l2d_cache_refill:u | 254567.541377  | +6.73%  | 271689.775308  | 79696.805406   | -70.67%         
  l2d_tlb:u          | 6759.017898    | +1.83%  | 6882.945785    | 7469.315757    | +8.52%          
  l2d_tlb_refill:u   | 5866.312426    | -6.36%  | 5493.403402    | 2053.867365    | -62.61%         
  ll_cache:u         | 47342.970810   | +4.60%  | 49519.312460   | 76855.899342   | +55.20%         
  ll_cache_miss:u    | 9478.328142    | -7.26%  | 8790.372662    | 9045.902547    | +2.91%          
