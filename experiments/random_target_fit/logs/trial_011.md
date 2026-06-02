# Trial 011

## Summary

- elapsed_seconds: 3.944
- fit_feasible_continuous: False
- fit_feasible_integer: False
- integer_max_box_violation: 0.789576
- fit_vs_perturbed_max_abs_rel_error: 1.622011
- fit_vs_perturbed_rms_rel_error: 0.721971

## Random Source Templates

  template | module          | case                                                             | random_repeat | source                            | params_json
  ---------+-----------------+------------------------------------------------------------------+---------------+-----------------------------------+------------
  S1       | fetch_amplifier | fetch_b128_d1_bp4_s16_r1_cold_128k_nstr_n16384_p32_np512_l1_sn16 | 8             | augmented_module_library.csv#1497 |            
  S2       | fetch_amplifier | fetch_b128_d1_bp4_s16_r1_cold_128k_nstr_n16384_p32_np512_l4_sn4  | 70            | augmented_module_library.csv#1507 |            

## Fitted Integer Templates

  template | module          | case                                                            | repeat_count | source                           
  ---------+-----------------+-----------------------------------------------------------------+--------------+----------------------------------
  F1       | fetch_amplifier | fetch_b128_d1_bp4_s16_r1_cold_128k_nstr_n16384_p32_np512_l4_sn4 | 54           | augmented_module_library.csv#1507
  F2       | fetch_amplifier | fetch_b64_d1_bp4_s16_r1_hot_4k_rand_n512_p1_np512_l4            | 32           | augmented_module_library.csv#534 
  F3       | fetch_amplifier | fetch_b64_d4_bp4_s16_r1_cold_128k_nstr_n16384_p32_np512_l3_sn16 | 9            | augmented_module_library.csv#1190
  F4       | fetch_amplifier | fetch_b128_d2_bp4_s16_r1_cold_128k_nstr_n16384_p32_np512_l4_sn8 | 1            | augmented_module_library.csv#1823
  F5       | fetch_amplifier | fetch_b128_d2_bp4_s16_r1_cold_128k_rand_n16384_p32_np512_l3     | 3            | augmented_module_library.csv#1828

## Metrics

  metric             | original      | perturb | perturbed     | fitted        | fit_vs_perturbed
  -------------------+---------------+---------+---------------+---------------+-----------------
  instructions:u     | 310101.926000 | -8.72%  | 283047.458720 | 307618.040804 | +8.68%          
  br_retired:u       | 70746.767520  | +4.11%  | 73651.166899  | 70049.983138  | -4.89%          
  br_mis_pred:u      | 9704.939200   | -7.06%  | 9020.232389   | 8986.517085   | -0.37%          
  l1i_cache:u        | 136324.671340 | -4.74%  | 129862.674495 | 131122.274733 | +0.97%          
  l1i_cache_refill:u | 0.048810      | -1.23%  | 0.048209      | 0.097539      | +102.32%        
  l1i_tlb:u          | 136324.671340 | -1.01%  | 134951.403066 | 131122.274733 | -2.84%          
  l1i_tlb_refill:u   | 0.001070      | -7.30%  | 0.000992      | 0.002601      | +162.20%        
  l2i_cache:u        | 0.048800      | +1.96%  | 0.049758      | 0.097518      | +95.99%         
  l2i_cache_refill:u | 0.016420      | -0.51%  | 0.016336      | 0.033504      | +105.09%        
  l2i_tlb:u          | 0.002320      | -2.86%  | 0.002254      | 0.004788      | +112.45%        
  l2i_tlb_refill:u   | 0.000760      | +3.81%  | 0.000789      | 0.001529      | +93.85%         
  l1d_cache:u        | 88826.169240  | +4.09%  | 92463.506209  | 88406.400387  | -4.39%          
  l1d_cache_refill:u | 9288.547320   | -7.98%  | 8547.291852   | 8482.033289   | -0.76%          
  l1d_tlb:u          | 118902.207860 | -4.86%  | 113119.482630 | 115224.383211 | +1.86%          
  l1d_tlb_refill:u   | 422.344300    | +9.50%  | 462.470250    | 418.825905    | -9.44%          
  l2d_cache:u        | 37928.837300  | -6.47%  | 35474.745454  | 34964.373174  | -1.44%          
  l2d_cache_refill:u | 1.222100      | -6.96%  | 1.136982      | 0.125550      | -88.96%         
  l2d_tlb:u          | 435.215940    | -8.70%  | 397.340162    | 428.007628    | +7.72%          
  l2d_tlb_refill:u   | 0.010600      | +7.68%  | 0.011414      | 0.001036      | -90.92%         
  ll_cache:u         | 0.748480      | -0.49%  | 0.744823      | 0.089462      | -87.99%         
  ll_cache_miss:u    | 0.299020      | +3.42%  | 0.309261      | 0.054909      | -82.25%         
