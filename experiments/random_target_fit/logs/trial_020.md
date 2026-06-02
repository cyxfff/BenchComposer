# Trial 020

## Summary

- elapsed_seconds: 4.689
- fit_feasible_continuous: False
- fit_feasible_integer: False
- integer_max_box_violation: 0.253087
- fit_vs_perturbed_max_abs_rel_error: 0.951027
- fit_vs_perturbed_rms_rel_error: 0.361490

## Random Source Templates

  template | module          | case                                                            | random_repeat | source                            | params_json
  ---------+-----------------+-----------------------------------------------------------------+---------------+-----------------------------------+------------
  S1       | fetch_amplifier | fetch_b128_d2_bp1_s16_r1_cold_128k_nstr_n16384_p32_np512_l3_sn1 | 39            | augmented_module_library.csv#1607 |            
  S2       | fetch_amplifier | fetch_b64_d4_bp2_s16_r1_cold_1m_nstr_n131072_p256_np512_l2_sn16 | 33            | augmented_module_library.csv#1131 |            
  S3       | hot_region_loop | hot_b64_bp2_r1_cold_128k_nstr_n16384_p32_np512_l1_sn1           | 33            | augmented_module_library.csv#24   |            
  S4       | fetch_amplifier | fetch_b64_d1_bp2_s16_r1_cold_128k_nstr_n16384_p32_np512_l3_sn1  | 6             | augmented_module_library.csv#452  |            

## Fitted Integer Templates

  template | module          | case                                                             | repeat_count | source                           
  ---------+-----------------+------------------------------------------------------------------+--------------+----------------------------------
  F1       | fetch_amplifier | fetch_b64_d1_bp2_s16_r1_cold_1m_nstr_n131072_p256_np512_l1_sn16  | 19           | augmented_module_library.csv#497 
  F2       | hot_region_loop | hot_b64_bp2_r1_cold_128k_rand_n16384_p32_np512_l1                | 19           | augmented_module_library.csv#41  
  F3       | fetch_amplifier | fetch_b128_d4_bp2_s16_r1_cold_1m_nstr_n131072_p256_np512_l2_sn16 | 7            | augmented_module_library.csv#2076
  F4       | fetch_amplifier | fetch_b128_d2_bp1_s16_r1_dtlb_128m_rand_n32768_p32768_np1_l0     | 39           | augmented_module_library.csv#1675
  F5       | hot_region_loop | hot_b64_bp3_r1_cold_1m_nstr_n131072_p256_np512_l4_sn16           | 4            | augmented_module_library.csv#194 

## Metrics

  metric             | original      | perturb | perturbed     | fitted        | fit_vs_perturbed
  -------------------+---------------+---------+---------------+---------------+-----------------
  instructions:u     | 219071.614470 | +5.37%  | 230829.191831 | 189327.520353 | -17.98%         
  br_retired:u       | 29833.096740  | -6.44%  | 27911.474175  | 28273.884477  | +1.30%          
  br_mis_pred:u      | 3252.694830   | +5.35%  | 3426.712346   | 3691.907500   | +7.74%          
  l1i_cache:u        | 70153.660740  | +8.30%  | 75974.284867  | 69293.028993  | -8.79%          
  l1i_cache_refill:u | 0.045210      | -7.14%  | 0.041980      | 0.065041      | +54.93%         
  l1i_tlb:u          | 70153.660740  | -5.26%  | 66463.052465  | 69293.028993  | +4.26%          
  l1i_tlb_refill:u   | 0.002010      | +2.57%  | 0.002062      | 0.002483      | +20.43%         
  l2i_cache:u        | 0.045200      | +6.82%  | 0.048283      | 0.065032      | +34.69%         
  l2i_cache_refill:u | 0.028720      | +5.19%  | 0.030211      | 0.058367      | +93.20%         
  l2i_tlb:u          | 0.003830      | +1.13%  | 0.003873      | 0.004802      | +23.97%         
  l2i_tlb_refill:u   | 0.001190      | +3.19%  | 0.001228      | 0.001194      | -2.73%          
  l1d_cache:u        | 41756.816400  | -1.97%  | 40933.735974  | 26480.571644  | -35.31%         
  l1d_cache_refill:u | 2041.671330   | +9.68%  | 2239.258078   | 1481.788881   | -33.83%         
  l1d_tlb:u          | 43992.013770  | -5.98%  | 41363.216581  | 30898.694880  | -25.30%         
  l1d_tlb_refill:u   | 187.685490    | -5.44%  | 177.480978    | 225.030922    | +26.79%         
  l2d_cache:u        | 22089.951900  | -6.92%  | 20560.552275  | 18342.449731  | -10.79%         
  l2d_cache_refill:u | 6084.254280   | -3.94%  | 5844.575099   | 5799.116740   | -0.78%          
  l2d_tlb:u          | 187.853790    | +8.42%  | 203.671056    | 226.521055    | +11.22%         
  l2d_tlb_refill:u   | 0.059910      | -4.03%  | 0.057493      | 0.002816      | -95.10%         
  ll_cache:u         | 6082.498980   | -5.57%  | 5743.799998   | 5797.497427   | +0.93%          
  ll_cache_miss:u    | 696.177060    | -8.12%  | 639.651867    | 667.128824    | +4.30%          
