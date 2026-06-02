# Trial 017

## Summary

- elapsed_seconds: 14.343
- fit_feasible_continuous: False
- fit_feasible_integer: False
- integer_max_box_violation: 0.899768
- fit_vs_perturbed_max_abs_rel_error: 0.999768
- fit_vs_perturbed_rms_rel_error: 0.495683

## Random Source Templates

  template | module          | case                                                             | random_repeat | source                            | params_json
  ---------+-----------------+------------------------------------------------------------------+---------------+-----------------------------------+------------
  S1       | fetch_amplifier | fetch_b128_d4_bp4_s16_r1_cold_512k_nstr_n65536_p128_np512_l2_sn1 | 11            | augmented_module_library.csv#2153 |            
  S2       | hot_region_loop | hot_b64_bp2_r1_cold_512k_nstr_n65536_p128_np512_l2_sn1           | 36            | augmented_module_library.csv#53   |            
  S3       | hot_region_loop | hot_b64_bp4_r1_dtlb_128m_pstr_n32768_p32768_np1_l1_sp1           | 7             | augmented_module_library.csv#306  |            
  S4       | fetch_amplifier | fetch_b64_d1_bp4_s16_r1_cold_128k_nstr_n16384_p32_np512_l4_sn8   | 64            | augmented_module_library.csv#563  |            
  S5       | fetch_amplifier | fetch_b64_d4_bp2_s16_r1_hot_16k_rand_n1024_p2_np512_l1           | 45            | augmented_module_library.csv#1066 |            

## Fitted Integer Templates

  template | module          | case                                                        | repeat_count | source                           
  ---------+-----------------+-------------------------------------------------------------+--------------+----------------------------------
  F1       | fetch_amplifier | fetch_b128_d1_bp4_s16_r1_cold_128k_rand_n16384_p32_np512_l1 | 41           | augmented_module_library.csv#1511
  F2       | hot_region_loop | hot_b64_bp2_r1_cold_128k_nstr_n16384_p32_np512_l1_sn4       | 93           | augmented_module_library.csv#25  
  F3       | hot_region_loop | hot_b64_bp2_r1_cold_128k_nstr_n16384_p32_np512_l4_sn1       | 48           | augmented_module_library.csv#36  
  F4       | hot_region_loop | hot_b64_bp2_r1_cold_128k_nstr_n16384_p32_np512_l2_sn1       | 11           | augmented_module_library.csv#28  

## Metrics

  metric             | original      | perturb | perturbed     | fitted        | fit_vs_perturbed
  -------------------+---------------+---------+---------------+---------------+-----------------
  instructions:u     | 270216.252757 | +8.40%  | 292902.631700 | 332688.795360 | +13.58%         
  br_retired:u       | 54819.615404  | -5.09%  | 52031.598101  | 58772.917360  | +12.96%         
  br_mis_pred:u      | 4762.965561   | -1.39%  | 4696.618939   | 5125.943360   | +9.14%          
  l1i_cache:u        | 87915.876141  | -2.29%  | 85904.253424  | 94382.073020  | +9.87%          
  l1i_cache_refill:u | 0.089614      | -1.82%  | 0.087981      | 0.038120      | -56.67%         
  l1i_tlb:u          | 87915.876141  | +2.27%  | 89910.458104  | 94382.073020  | +4.97%          
  l1i_tlb_refill:u   | 0.002566      | +1.93%  | 0.002616      | 0.001940      | -25.83%         
  l2i_cache:u        | 0.089614      | +4.90%  | 0.094005      | 0.038090      | -59.48%         
  l2i_cache_refill:u | 0.038317      | -2.07%  | 0.037522      | 0.023240      | -38.06%         
  l2i_tlb:u          | 0.019757      | +7.30%  | 0.021199      | 0.004130      | -80.52%         
  l2i_tlb_refill:u   | 0.001716      | -7.28%  | 0.001591      | 0.001050      | -34.00%         
  l1d_cache:u        | 56274.344177  | +6.56%  | 59963.140940  | 55467.858920  | -7.50%          
  l1d_cache_refill:u | 3774.918643   | -9.41%  | 3419.881176   | 3518.751980   | +2.89%          
  l1d_tlb:u          | 69687.831103  | +1.27%  | 70571.909238  | 72015.074640  | +2.04%          
  l1d_tlb_refill:u   | 797.042996    | -3.94%  | 765.661263    | 563.595760    | -26.39%         
  l2d_cache:u        | 22188.800031  | +5.45%  | 23399.063013  | 28501.824640  | +21.81%         
  l2d_cache_refill:u | 1113.269708   | +4.81%  | 1166.825201   | 231.767910    | -80.14%         
  l2d_tlb:u          | 807.508330    | +2.88%  | 830.748382    | 577.030030    | -30.54%         
  l2d_tlb_refill:u   | 449.045270    | -4.79%  | 427.548394    | 0.099080      | -99.98%         
  ll_cache:u         | 1101.163682   | -3.04%  | 1067.739295   | 230.547060    | -78.41%         
  ll_cache_miss:u    | 851.397615    | -5.19%  | 807.252331    | 8.279090      | -98.97%         
