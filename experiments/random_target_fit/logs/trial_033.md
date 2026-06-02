# Trial 033

## Summary

- elapsed_seconds: 3.985
- fit_feasible_continuous: False
- fit_feasible_integer: False
- integer_max_box_violation: 0.059706
- fit_vs_perturbed_max_abs_rel_error: 0.519837
- fit_vs_perturbed_rms_rel_error: 0.209415

## Random Source Templates

  template | module          | case                                                             | random_repeat | source                            | params_json
  ---------+-----------------+------------------------------------------------------------------+---------------+-----------------------------------+------------
  S1       | fetch_amplifier | fetch_b64_d4_bp2_s16_r1_cold_1m_nstr_n131072_p256_np512_l4_sn1   | 67            | augmented_module_library.csv#1136 |            
  S2       | fetch_amplifier | fetch_b64_d4_bp1_s16_r1_dtlb_128m_rand_n32768_p32768_np1_l3      | 39            | augmented_module_library.csv#1048 |            
  S3       | fetch_amplifier | fetch_b64_d1_bp2_s16_r1_cold_512k_nstr_n65536_p128_np512_l1_sn16 | 52            | augmented_module_library.csv#472  |            
  S4       | fetch_amplifier | fetch_b64_d4_bp4_s16_r1_cold_128k_nstr_n16384_p32_np512_l2_sn1   | 15            | augmented_module_library.csv#1183 |            
  S5       | fetch_amplifier | fetch_b128_d1_bp1_s16_r1_cold_1m_nstr_n131072_p256_np512_l1_sn4  | 27            | augmented_module_library.csv#1335 |            

## Fitted Integer Templates

  template | module          | case                                                             | repeat_count | source                           
  ---------+-----------------+------------------------------------------------------------------+--------------+----------------------------------
  F1       | fetch_amplifier | fetch_b64_d1_bp4_s16_r1_dtlb_128m_pstr_n32768_p32768_np1_l1_sp1  | 80           | augmented_module_library.csv#621 
  F2       | hot_region_loop | hot_b64_bp2_r1_cold_1m_nstr_n131072_p256_np512_l4_sn1            | 61           | augmented_module_library.csv#86  
  F3       | fetch_amplifier | fetch_b64_d4_bp1_s16_r1_cold_1m_nstr_n131072_p256_np512_l4_sn16  | 13           | augmented_module_library.csv#1034
  F4       | fetch_amplifier | fetch_b128_d1_bp1_s16_r1_cold_128k_nstr_n16384_p32_np512_l3_sn16 | 5            | augmented_module_library.csv#1295
  F5       | fetch_amplifier | fetch_b128_d2_bp1_s16_r1_hot_16k_nstr_n1024_p2_np512_l2_sn1      | 28           | augmented_module_library.csv#1587
  F6       | fetch_amplifier | fetch_b64_d2_bp1_s16_r1_dtlb_128m_pstr_n32768_p32768_np1_l4_sp1  | 9            | augmented_module_library.csv#729 

## Metrics

  metric             | original      | perturb | perturbed     | fitted        | fit_vs_perturbed
  -------------------+---------------+---------+---------------+---------------+-----------------
  instructions:u     | 371126.407068 | +7.21%  | 397871.624801 | 368252.952857 | -7.44%          
  br_retired:u       | 59194.809141  | +4.30%  | 61738.161699  | 63109.336665  | +2.22%          
  br_mis_pred:u      | 8232.753804   | +2.60%  | 8446.819179   | 7659.376261   | -9.32%          
  l1i_cache:u        | 138819.685162 | -4.80%  | 132156.829087 | 133650.526771 | +1.13%          
  l1i_cache_refill:u | 0.172404      | -7.74%  | 0.159067      | 0.234680      | +47.53%         
  l1i_tlb:u          | 138819.685162 | -9.42%  | 125749.043703 | 133650.526771 | +6.28%          
  l1i_tlb_refill:u   | 0.003685      | +5.81%  | 0.003898      | 0.005436      | +39.45%         
  l2i_cache:u        | 0.172435      | +9.68%  | 0.189119      | 0.234757      | +24.13%         
  l2i_cache_refill:u | 0.083149      | -2.90%  | 0.080737      | 0.104034      | +28.86%         
  l2i_tlb:u          | 0.008360      | -2.17%  | 0.008178      | 0.010601      | +29.62%         
  l2i_tlb_refill:u   | 0.002790      | -0.45%  | 0.002777      | 0.004221      | +51.98%         
  l1d_cache:u        | 81111.630362  | +0.84%  | 81791.741732  | 80682.874581  | -1.36%          
  l1d_cache_refill:u | 9358.933831   | -0.14%  | 9346.095805   | 9156.633329   | -2.03%          
  l1d_tlb:u          | 117781.175668 | -0.53%  | 117154.152160 | 115531.948585 | -1.38%          
  l1d_tlb_refill:u   | 7842.512400   | +9.74%  | 8606.078094   | 7960.448315   | -7.50%          
  l2d_cache:u        | 73125.054364  | -4.64%  | 69733.287500  | 68799.265486  | -1.34%          
  l2d_cache_refill:u | 23898.565883  | +6.86%  | 25538.993398  | 24693.638752  | -3.31%          
  l2d_tlb:u          | 7844.287883   | +3.05%  | 8083.729015   | 8081.177879   | -0.03%          
  l2d_tlb_refill:u   | 7509.410099   | -8.50%  | 6871.367282   | 7446.349358   | +8.37%          
  ll_cache:u         | 23326.965712  | +3.06%  | 24041.837374  | 24452.338845  | +1.71%          
  ll_cache_miss:u    | 17028.898928  | +7.70%  | 18340.622806  | 16906.975882  | -7.82%          
