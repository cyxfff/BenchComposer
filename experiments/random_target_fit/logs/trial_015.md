# Trial 015

## Summary

- elapsed_seconds: 8.817
- fit_feasible_continuous: False
- fit_feasible_integer: False
- integer_max_box_violation: 0.864889
- fit_vs_perturbed_max_abs_rel_error: 1.630964
- fit_vs_perturbed_rms_rel_error: 0.837028

## Random Source Templates

  template | module          | case                                                             | random_repeat | source                            | params_json
  ---------+-----------------+------------------------------------------------------------------+---------------+-----------------------------------+------------
  S1       | fetch_amplifier | fetch_b128_d4_bp2_s16_r1_cold_128k_nstr_n16384_p32_np512_l1_sn16 | 23            | augmented_module_library.csv#2022 |            
  S2       | hot_region_loop | hot_b64_bp2_r1_cold_128k_rand_n16384_p32_np512_l4                | 73            | augmented_module_library.csv#44   |            

## Fitted Integer Templates

  template | module          | case                                                            | repeat_count | source                           
  ---------+-----------------+-----------------------------------------------------------------+--------------+----------------------------------
  F1       | fetch_amplifier | fetch_b64_d4_bp2_s16_r1_cold_128k_rand_n16384_p32_np512_l4      | 24           | augmented_module_library.csv#1094
  F2       | hot_region_loop | hot_b64_bp2_r1_cold_128k_rand_n16384_p32_np512_l1               | 32           | augmented_module_library.csv#41  
  F3       | hot_region_loop | hot_b64_bp2_r1_cold_128k_rand_n16384_p32_np512_l4               | 48           | augmented_module_library.csv#44  
  F4       | hot_region_loop | hot_b64_bp2_r1_cold_128k_nstr_n16384_p32_np512_l3_sn8           | 5            | augmented_module_library.csv#34  
  F5       | fetch_amplifier | fetch_b128_d2_bp1_s16_r1_cold_1m_nstr_n131072_p256_np512_l0_sn8 | 6            | augmented_module_library.csv#1647

## Metrics

  metric             | original      | perturb | perturbed     | fitted        | fit_vs_perturbed
  -------------------+---------------+---------+---------------+---------------+-----------------
  instructions:u     | 156757.891050 | +1.81%  | 159592.655246 | 159847.877530 | +0.16%          
  br_retired:u       | 20923.957850  | -4.61%  | 19959.601147  | 20057.148400  | +0.49%          
  br_mis_pred:u      | 711.104070    | +1.82%  | 724.011530    | 713.032930    | -1.52%          
  l1i_cache:u        | 29688.581340  | +3.42%  | 30703.209728  | 30639.769860  | -0.21%          
  l1i_cache_refill:u | 0.021600      | +7.27%  | 0.023170      | 0.060690      | +161.94%        
  l1i_tlb:u          | 29688.581340  | +3.78%  | 30812.209812  | 30639.769860  | -0.56%          
  l1i_tlb_refill:u   | 0.001060      | -3.82%  | 0.001019      | 0.002470      | +142.28%        
  l2i_cache:u        | 0.021610      | +6.69%  | 0.023056      | 0.060660      | +163.10%        
  l2i_cache_refill:u | 0.014890      | +8.89%  | 0.016214      | 0.028470      | +75.59%         
  l2i_tlb:u          | 0.002030      | +7.61%  | 0.002185      | 0.004550      | +108.28%        
  l2i_tlb_refill:u   | 0.000440      | +7.56%  | 0.000473      | 0.001130      | +138.76%        
  l1d_cache:u        | 27183.566760  | -0.01%  | 27180.760694  | 27473.444760  | +1.08%          
  l1d_cache_refill:u | 9300.843190   | +2.06%  | 9492.119692   | 9496.005880   | +0.04%          
  l1d_tlb:u          | 29131.880010  | -0.64%  | 28945.729543  | 29547.831020  | +2.08%          
  l1d_tlb_refill:u   | 1177.478020   | +3.04%  | 1213.329221   | 1202.606560   | -0.88%          
  l2d_cache:u        | 28794.627570  | -7.42%  | 26657.604982  | 26833.711780  | +0.66%          
  l2d_cache_refill:u | 2.713090      | -5.14%  | 2.573758      | 0.096490      | -96.25%         
  l2d_tlb:u          | 1177.684750   | +2.10%  | 1202.418922   | 1202.819710   | +0.03%          
  l2d_tlb_refill:u   | 0.051480      | +3.90%  | 0.053486      | 0.001390      | -97.40%         
  ll_cache:u         | 2.030480      | -8.62%  | 1.855476      | 0.066330      | -96.43%         
  ll_cache_miss:u    | 1.263010      | -1.86%  | 1.239485      | 0.043520      | -96.49%         
