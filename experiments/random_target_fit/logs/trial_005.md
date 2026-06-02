# Trial 005

## Summary

- elapsed_seconds: 14.640
- fit_feasible_continuous: False
- fit_feasible_integer: False
- integer_max_box_violation: 0.899265
- fit_vs_perturbed_max_abs_rel_error: 0.999265
- fit_vs_perturbed_rms_rel_error: 0.303408

## Random Source Templates

  template | module          | case                                                             | random_repeat | source                            | params_json
  ---------+-----------------+------------------------------------------------------------------+---------------+-----------------------------------+------------
  S1       | fetch_amplifier | fetch_b64_d1_bp4_s16_r1_cold_1m_nstr_n131072_p256_np512_l3_sn1   | 52            | augmented_module_library.csv#607  |            
  S2       | fetch_amplifier | fetch_b128_d4_bp1_s16_r1_cold_128k_nstr_n16384_p32_np512_l1_sn16 | 62            | augmented_module_library.csv#1917 |            
  S3       | fetch_amplifier | fetch_b128_d1_bp2_s16_r1_cold_128k_nstr_n16384_p32_np512_l1_sn16 | 42            | augmented_module_library.csv#1392 |            
  S4       | fetch_amplifier | fetch_b128_d2_bp4_s16_r1_cold_512k_nstr_n65536_p128_np512_l3_sn1 | 52            | augmented_module_library.csv#1842 |            
  S5       | fetch_amplifier | fetch_b128_d1_bp2_s16_r1_cold_128k_nstr_n16384_p32_np512_l3_sn16 | 16            | augmented_module_library.csv#1400 |            
  S6       | hot_region_loop | hot_b64_bp2_r1_cold_128k_nstr_n16384_p32_np512_l2_sn1            | 15            | augmented_module_library.csv#28   |            
  S7       | itlb            | itlb_f512_l1_r1_dtlb_128m_pstr_n32768_p32768_np1_l1_sp1          | 57            | augmented_module_library.csv#6921 |            
  S8       | fetch_amplifier | fetch_b64_d2_bp1_s16_r1_cold_128k_rand_n16384_p32_np512_l2       | 7             | augmented_module_library.csv#672  |            

## Fitted Integer Templates

  template | module          | case                                                            | repeat_count | source                           
  ---------+-----------------+-----------------------------------------------------------------+--------------+----------------------------------
  F1       | fetch_amplifier | fetch_b64_d2_bp2_s16_r1_dtlb_128m_rand_n32768_p32768_np1_l1     | 189          | augmented_module_library.csv#836 
  F2       | itlb            | itlb_f512_l2_r1_cold_1m_nstr_n131072_p256_np512_l4_sn16         | 1            | augmented_module_library.csv#7019
  F3       | fetch_amplifier | fetch_b64_d1_bp2_s16_r1_dtlb_128m_pstr_n32768_p32768_np1_l1_sp1 | 226          | augmented_module_library.csv#516 
  F4       | hot_region_loop | hot_b64_bp2_r1_cold_512k_nstr_n65536_p128_np512_l2_sn16         | 157          | augmented_module_library.csv#56  

## Metrics

  metric             | original       | perturb | perturbed      | fitted        | fit_vs_perturbed
  -------------------+----------------+---------+----------------+---------------+-----------------
  instructions:u     | 1170542.430494 | +8.77%  | 1273198.344946 | 906882.385628 | -28.77%         
  br_retired:u       | 156140.694406  | -0.09%  | 156004.066051  | 148094.341318 | -5.07%          
  br_mis_pred:u      | 15694.023741   | +8.00%  | 16949.304957   | 19543.428661  | +15.31%         
  l1i_cache:u        | 323177.192912  | +3.05%  | 333034.085266  | 341403.440799 | +2.51%          
  l1i_cache_refill:u | 1471.456520    | +2.24%  | 1504.353217    | 1995.954520   | +32.68%         
  l1i_tlb:u          | 323177.192912  | +4.71%  | 338391.953880  | 341403.440799 | +0.89%          
  l1i_tlb_refill:u   | 515.010864     | +5.12%  | 541.384396     | 519.007181    | -4.13%          
  l2i_cache:u        | 1471.455714    | +5.50%  | 1552.361666    | 1995.954875   | +28.58%         
  l2i_cache_refill:u | 1390.158441    | +1.72%  | 1414.094152    | 1990.177215   | +40.74%         
  l2i_tlb:u          | 515.403272     | +8.12%  | 557.234745     | 519.019650    | -6.86%          
  l2i_tlb_refill:u   | 288.804774     | -5.23%  | 273.703126     | 0.201187      | -99.93%         
  l1d_cache:u        | 169579.809753  | +1.00%  | 171272.968150  | 168605.222918 | -1.56%          
  l1d_cache_refill:u | 41782.164702   | +1.91%  | 42579.418685   | 30939.098660  | -27.34%         
  l1d_tlb:u          | 263446.641511  | -5.66%  | 248540.912347  | 279027.342385 | +12.27%         
  l1d_tlb_refill:u   | 30203.885898   | +6.99%  | 32315.518829   | 28877.410417  | -10.64%         
  l2d_cache:u        | 310942.207706  | -2.74%  | 302417.738802  | 268565.668056 | -11.19%         
  l2d_cache_refill:u | 140044.443138  | +3.10%  | 144390.250988  | 82052.704873  | -43.17%         
  l2d_tlb:u          | 30226.269932   | -2.78%  | 29386.801990   | 28883.065414  | -1.71%          
  l2d_tlb_refill:u   | 29342.775010   | +7.02%  | 31402.678101   | 26628.989012  | -15.20%         
  ll_cache:u         | 60163.280624   | -3.22%  | 58228.188162   | 78926.132396  | +35.55%         
  ll_cache_miss:u    | 55501.689532   | -3.17%  | 53742.885011   | 60175.708894  | +11.97%         
