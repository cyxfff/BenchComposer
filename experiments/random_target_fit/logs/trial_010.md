# Trial 010

## Summary

- elapsed_seconds: 5.473
- fit_feasible_continuous: False
- fit_feasible_integer: False
- integer_max_box_violation: 0.813547
- fit_vs_perturbed_max_abs_rel_error: 1.197117
- fit_vs_perturbed_rms_rel_error: 0.675544

## Random Source Templates

  template | module          | case                                                            | random_repeat | source                            | params_json
  ---------+-----------------+-----------------------------------------------------------------+---------------+-----------------------------------+------------
  S1       | hot_region_loop | hot_b64_bp4_r1_hot_4k_nstr_n512_p1_np512_l1_sn1                 | 64            | augmented_module_library.csv#211  |            
  S2       | fetch_amplifier | fetch_b128_d4_bp2_s16_r1_cold_128k_nstr_n16384_p32_np512_l2_sn1 | 18            | augmented_module_library.csv#2023 |            
  S3       | fetch_amplifier | fetch_b128_d2_bp4_s16_r1_cold_128k_nstr_n16384_p32_np512_l3_sn1 | 7             | augmented_module_library.csv#1817 |            

## Fitted Integer Templates

  template | module          | case                                                            | repeat_count | source                           
  ---------+-----------------+-----------------------------------------------------------------+--------------+----------------------------------
  F1       | fetch_amplifier | fetch_b64_d4_bp4_s16_r1_cold_128k_nstr_n16384_p32_np512_l1_sn1  | 41           | augmented_module_library.csv#1179
  F2       | hot_region_loop | hot_b64_bp4_r1_cold_128k_nstr_n16384_p32_np512_l3_sn4           | 4            | augmented_module_library.csv#243 
  F3       | hot_region_loop | hot_b64_bp2_r1_hot_16k_rand_n1024_p2_np512_l4                   | 19           | augmented_module_library.csv#19  
  F4       | hot_region_loop | hot_b64_bp3_r1_cold_128k_nstr_n16384_p32_np512_l1_sn4           | 5            | augmented_module_library.csv#130 
  F5       | hot_region_loop | hot_b64_bp2_r1_cold_1m_nstr_n131072_p256_np512_l0_sn1           | 11           | augmented_module_library.csv#70  
  F6       | fetch_amplifier | fetch_b128_d1_bp1_s16_r1_cold_1m_nstr_n131072_p256_np512_l0_sn8 | 4            | augmented_module_library.csv#1332
  F7       | hot_region_loop | hot_b64_bp4_r1_cold_128k_nstr_n16384_p32_np512_l0_sn8           | 27           | augmented_module_library.csv#232 

## Metrics

  metric             | original      | perturb | perturbed     | fitted        | fit_vs_perturbed
  -------------------+---------------+---------+---------------+---------------+-----------------
  instructions:u     | 144155.518000 | +1.33%  | 146074.185098 | 144160.635910 | -1.31%          
  br_retired:u       | 30995.885140  | -1.27%  | 30602.793213  | 30468.104140  | -0.44%          
  br_mis_pred:u      | 1021.305200   | +9.94%  | 1122.780737   | 1123.230620   | +0.04%          
  l1i_cache:u        | 32095.399000  | -5.73%  | 30256.858337  | 32574.575170  | +7.66%          
  l1i_cache_refill:u | 0.035970      | -6.24%  | 0.033726      | 0.054600      | +61.89%         
  l1i_tlb:u          | 32095.399000  | +6.98%  | 34336.586603  | 32574.575170  | -5.13%          
  l1i_tlb_refill:u   | 0.001450      | -3.32%  | 0.001402      | 0.003080      | +119.71%        
  l2i_cache:u        | 0.035960      | +3.85%  | 0.037346      | 0.054580      | +46.15%         
  l2i_cache_refill:u | 0.018110      | -4.48%  | 0.017298      | 0.036300      | +109.85%        
  l2i_tlb:u          | 0.002690      | +7.60%  | 0.002894      | 0.005860      | +102.46%        
  l2i_tlb_refill:u   | 0.000630      | +9.61%  | 0.000691      | 0.001300      | +88.25%         
  l1d_cache:u        | 18422.850970  | -7.09%  | 17116.413870  | 16374.523870  | -4.33%          
  l1d_cache_refill:u | 339.236860    | +2.44%  | 347.504649    | 326.158180    | -6.14%          
  l1d_tlb:u          | 18661.317320  | -6.36%  | 17474.779481  | 18324.629600  | +4.86%          
  l1d_tlb_refill:u   | 15.234390     | +2.79%  | 15.659155     | 2.797730      | -82.13%         
  l2d_cache:u        | 2096.828300   | +8.07%  | 2266.113698   | 2294.511560   | +1.25%          
  l2d_cache_refill:u | 2.955430      | +5.00%  | 3.103083      | 0.268270      | -91.35%         
  l2d_tlb:u          | 15.257160     | -9.65%  | 13.785216     | 2.799370      | -79.69%         
  l2d_tlb_refill:u   | 0.010190      | -0.42%  | 0.010147      | 0.002140      | -78.91%         
  ll_cache:u         | 2.530160      | -3.15%  | 2.450520      | 0.228590      | -90.67%         
  ll_cache_miss:u    | 0.558730      | +4.25%  | 0.582472      | 0.025870      | -95.56%         
