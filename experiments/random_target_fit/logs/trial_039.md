# Trial 039

## Summary

- elapsed_seconds: 6.946
- fit_feasible_continuous: False
- fit_feasible_integer: False
- integer_max_box_violation: 0.032012
- fit_vs_perturbed_max_abs_rel_error: 0.132012
- fit_vs_perturbed_rms_rel_error: 0.066959

## Random Source Templates

  template | module          | case                                                             | random_repeat | source                            | params_json
  ---------+-----------------+------------------------------------------------------------------+---------------+-----------------------------------+------------
  S1       | fetch_amplifier | fetch_b64_d1_bp2_s16_r1_cold_128k_nstr_n16384_p32_np512_l2_sn8   | 35            | augmented_module_library.csv#450  |            
  S2       | hot_region_loop | hot_b64_bp3_r1_hot_4k_nstr_n512_p1_np512_l4_sn1                  | 13            | augmented_module_library.csv#109  |            
  S3       | hot_region_loop | hot_b64_bp3_r1_cold_128k_nstr_n16384_p32_np512_l2_sn16           | 80            | augmented_module_library.csv#136  |            
  S4       | hot_region_loop | hot_b64_bp3_r1_cold_128k_nstr_n16384_p32_np512_l4_sn1            | 32            | augmented_module_library.csv#141  |            
  S5       | fetch_amplifier | fetch_b128_d4_bp2_s16_r1_cold_512k_nstr_n65536_p128_np512_l2_sn1 | 18            | augmented_module_library.csv#2048 |            
  S6       | data_pressure   | dpress_a4096_r1_pstr_n8192_p8192_np1_sp65                        | 26            | augmented_module_library.csv#7675 |            

## Fitted Integer Templates

  template | module          | case                                                        | repeat_count | source                           
  ---------+-----------------+-------------------------------------------------------------+--------------+----------------------------------
  F1       | fetch_amplifier | fetch_b64_d4_bp1_s16_r1_dtlb_128m_rand_n32768_p32768_np1_l4 | 46           | augmented_module_library.csv#1049
  F2       | hot_region_loop | hot_b64_bp4_r1_cold_128k_nstr_n16384_p32_np512_l4_sn16      | 94           | augmented_module_library.csv#249 
  F3       | fetch_amplifier | fetch_b128_d1_bp2_s16_r1_cold_1m_rand_n131072_p256_np512_l4 | 18           | augmented_module_library.csv#1459
  F4       | data_pressure   | dpress_a4096_r1_pstr_n8192_p8192_np1_sp65                   | 20           | augmented_module_library.csv#7675

## Metrics

  metric             | original      | perturb | perturbed     | fitted        | fit_vs_perturbed
  -------------------+---------------+---------+---------------+---------------+-----------------
  instructions:u     | 381253.063350 | -8.58%  | 348523.785310 | 351027.900196 | +0.72%          
  br_retired:u       | 46171.817170  | -2.92%  | 44824.299652  | 45408.062751  | +1.30%          
  br_mis_pred:u      | 2739.442860   | +7.62%  | 2948.251125   | 2974.701723   | +0.90%          
  l1i_cache:u        | 79241.516650  | -5.27%  | 75063.358091  | 78686.541435  | +4.83%          
  l1i_cache_refill:u | 9.709970      | -1.98%  | 9.517638      | 9.914487      | +4.17%          
  l1i_tlb:u          | 79241.516650  | +8.60%  | 86053.885986  | 78686.541435  | -8.56%          
  l1i_tlb_refill:u   | 0.452430      | +7.33%  | 0.485608      | 0.453313      | -6.65%          
  l2i_cache:u        | 9.709950      | -8.13%  | 8.920132      | 9.914662      | +11.15%         
  l2i_cache_refill:u | 7.696370      | -4.05%  | 7.384568      | 7.799174      | +5.61%          
  l2i_tlb:u          | 0.914910      | -4.06%  | 0.877770      | 0.916305      | +4.39%          
  l2i_tlb_refill:u   | 0.411530      | +9.43%  | 0.450318      | 0.412375      | -8.43%          
  l1d_cache:u        | 156197.079050 | -7.62%  | 144293.508813 | 147205.778530 | +2.02%          
  l1d_cache_refill:u | 109688.033870 | -7.59%  | 101358.012391 | 105806.376715 | +4.39%          
  l1d_tlb:u          | 377365.820930 | -0.97%  | 373701.298323 | 353611.875587 | -5.38%          
  l1d_tlb_refill:u   | 107035.488090 | -5.84%  | 100787.641121 | 102736.731344 | +1.93%          
  l2d_cache:u        | 581086.478750 | +0.19%  | 582184.371801 | 595914.318224 | +2.36%          
  l2d_cache_refill:u | 216555.420210 | -2.44%  | 211280.927965 | 207390.743024 | -1.84%          
  l2d_tlb:u          | 107044.251100 | +6.67%  | 114179.036941 | 102772.683184 | -9.99%          
  l2d_tlb_refill:u   | 106559.007960 | +1.39%  | 108039.583224 | 93777.054759  | -13.20%         
  ll_cache:u         | 214278.164250 | -0.14%  | 213969.084376 | 204175.477566 | -4.58%          
  ll_cache_miss:u    | 60729.538190  | +6.31%  | 64560.410497  | 73083.161221  | +13.20%         
