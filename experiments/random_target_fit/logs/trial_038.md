# Trial 038

## Summary

- elapsed_seconds: 2.964
- fit_feasible_continuous: False
- fit_feasible_integer: False
- integer_max_box_violation: 0.069812
- fit_vs_perturbed_max_abs_rel_error: 0.496245
- fit_vs_perturbed_rms_rel_error: 0.240789

## Random Source Templates

  template | module          | case                                                             | random_repeat | source                            | params_json
  ---------+-----------------+------------------------------------------------------------------+---------------+-----------------------------------+------------
  S1       | fetch_amplifier | fetch_b64_d4_bp2_s16_r1_cold_512k_nstr_n65536_p128_np512_l3_sn16 | 30            | augmented_module_library.csv#1110 |            
  S2       | fetch_amplifier | fetch_b64_d2_bp4_s16_r1_cold_128k_nstr_n16384_p32_np512_l4_sn8   | 75            | augmented_module_library.csv#878  |            
  S3       | fetch_amplifier | fetch_b128_d4_bp1_s16_r1_cold_128k_nstr_n16384_p32_np512_l4_sn1  | 36            | augmented_module_library.csv#1926 |            
  S4       | fetch_amplifier | fetch_b128_d1_bp4_s16_r1_cold_128k_rand_n16384_p32_np512_l0      | 75            | augmented_module_library.csv#1510 |            
  S5       | fetch_amplifier | fetch_b128_d4_bp1_s16_r1_hot_4k_nstr_n512_p1_np512_l3_sn1        | 47            | augmented_module_library.csv#1893 |            
  S6       | fetch_amplifier | fetch_b64_d1_bp4_s16_r1_cold_1m_rand_n131072_p256_np512_l1       | 73            | augmented_module_library.csv#616  |            
  S7       | fetch_amplifier | fetch_b64_d4_bp1_s16_r1_dtlb_128m_rand_n32768_p32768_np1_l3      | 58            | augmented_module_library.csv#1048 |            
  S8       | hot_region_loop | hot_b64_bp4_r1_cold_1m_nstr_n131072_p256_np512_l3_sn16           | 66            | augmented_module_library.csv#295  |            

## Fitted Integer Templates

  template | module          | case                                                             | repeat_count | source                           
  ---------+-----------------+------------------------------------------------------------------+--------------+----------------------------------
  F1       | fetch_amplifier | fetch_b64_d1_bp4_s16_r1_dtlb_128m_pstr_n32768_p32768_np1_l1_sp1  | 170          | augmented_module_library.csv#621 
  F2       | fetch_amplifier | fetch_b128_d4_bp2_s16_r1_cold_512k_nstr_n65536_p128_np512_l2_sn4 | 62           | augmented_module_library.csv#2049
  F3       | fetch_amplifier | fetch_b64_d1_bp4_s16_r1_cold_128k_rand_n16384_p32_np512_l4       | 34           | augmented_module_library.csv#569 
  F4       | hot_region_loop | hot_b64_bp4_r1_hot_4k_rand_n512_p1_np512_l2                      | 58           | augmented_module_library.csv#217 
  F5       | fetch_amplifier | fetch_b64_d1_bp4_s16_r1_cold_1m_rand_n131072_p256_np512_l2       | 24           | augmented_module_library.csv#617 
  F6       | fetch_amplifier | fetch_b64_d1_bp2_s16_r1_hot_16k_nstr_n1024_p2_np512_l3_sn1       | 64           | augmented_module_library.csv#433 
  F7       | fetch_amplifier | fetch_b64_d4_bp4_s16_r1_cold_1m_nstr_n131072_p256_np512_l3_sn16  | 81           | augmented_module_library.csv#1240

## Metrics

  metric             | original      | perturb | perturbed     | fitted        | fit_vs_perturbed
  -------------------+---------------+---------+---------------+---------------+-----------------
  instructions:u     | 971594.922385 | -9.69%  | 877446.958311 | 907479.203683 | +3.42%          
  br_retired:u       | 193124.432872 | +4.88%  | 202548.293517 | 199362.123007 | -1.57%          
  br_mis_pred:u      | 19480.326805  | +2.32%  | 19932.920295  | 20682.119854  | +3.76%          
  l1i_cache:u        | 341726.594831 | +7.47%  | 367243.428670 | 343682.296381 | -6.42%          
  l1i_cache_refill:u | 0.163755      | -3.46%  | 0.158082      | 0.090481      | -42.76%         
  l1i_tlb:u          | 341726.594831 | -0.02%  | 341664.332907 | 343682.296381 | +0.59%          
  l1i_tlb_refill:u   | 0.006295      | -6.52%  | 0.005885      | 0.003555      | -39.58%         
  l2i_cache:u        | 0.163717      | +8.79%  | 0.178102      | 0.090481      | -49.20%         
  l2i_cache_refill:u | 0.111351      | -9.28%  | 0.101015      | 0.063584      | -37.05%         
  l2i_tlb:u          | 0.012443      | +5.15%  | 0.013084      | 0.006665      | -49.06%         
  l2i_tlb_refill:u   | 0.004696      | -7.93%  | 0.004323      | 0.002178      | -49.62%         
  l1d_cache:u        | 202738.595484 | -3.45%  | 195737.186942 | 196046.370533 | +0.16%          
  l1d_cache_refill:u | 23318.140278  | -5.23%  | 22098.970787  | 22234.273891  | +0.61%          
  l1d_tlb:u          | 276374.949495 | +2.78%  | 284064.221657 | 282291.353747 | -0.62%          
  l1d_tlb_refill:u   | 16756.263080  | -5.08%  | 15904.979359  | 15710.205346  | -1.22%          
  l2d_cache:u        | 192498.542061 | +2.07%  | 196484.476317 | 195460.743450 | -0.52%          
  l2d_cache_refill:u | 55221.575987  | +0.20%  | 55334.005235  | 56144.675440  | +1.47%          
  l2d_tlb:u          | 16765.680021  | -4.68%  | 15981.385062  | 16003.949607  | +0.14%          
  l2d_tlb_refill:u   | 11167.744425  | -5.23%  | 10583.447581  | 10914.871660  | +3.13%          
  ll_cache:u         | 54368.365436  | +1.45%  | 55154.315850  | 55741.606096  | +1.06%          
  ll_cache_miss:u    | 27487.603838  | +8.84%  | 29917.682699  | 28246.513963  | -5.59%          
