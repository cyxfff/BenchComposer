# Trial 037

## Summary

- elapsed_seconds: 12.859
- fit_feasible_continuous: False
- fit_feasible_integer: False
- integer_max_box_violation: 0.899632
- fit_vs_perturbed_max_abs_rel_error: 3.111105
- fit_vs_perturbed_rms_rel_error: 1.082879

## Random Source Templates

  template | module          | case                                                           | random_repeat | source                            | params_json
  ---------+-----------------+----------------------------------------------------------------+---------------+-----------------------------------+------------
  S1       | fetch_amplifier | fetch_b64_d4_bp4_s16_r1_cold_128k_nstr_n16384_p32_np512_l3_sn1 | 9             | augmented_module_library.csv#1187 |            
  S2       | hot_region_loop | hot_b64_bp4_r1_hot_4k_nstr_n512_p1_np512_l2_sn1                | 55            | augmented_module_library.csv#212  |            
  S3       | hot_region_loop | hot_b64_bp2_r1_hot_4k_nstr_n512_p1_np512_l0_sn1                | 55            | augmented_module_library.csv#0    |            

## Fitted Integer Templates

  template | module          | case                                                             | repeat_count | source                           
  ---------+-----------------+------------------------------------------------------------------+--------------+----------------------------------
  F1       | hot_region_loop | hot_b64_bp3_r1_hot_16k_rand_n1024_p2_np512_l1                    | 120          | augmented_module_library.csv#121 
  F2       | fetch_amplifier | fetch_b128_d2_bp4_s16_r1_cold_1m_nstr_n131072_p256_np512_l4_sn16 | 2            | augmented_module_library.csv#1874
  F3       | hot_region_loop | hot_b64_bp2_r1_dtlb_128m_rand_n32768_p32768_np1_l0               | 1            | augmented_module_library.csv#100 

## Metrics

  metric             | original      | perturb | perturbed     | fitted        | fit_vs_perturbed
  -------------------+---------------+---------+---------------+---------------+-----------------
  instructions:u     | 137697.042820 | +6.83%  | 147099.360629 | 144968.302419 | -1.45%          
  br_retired:u       | 25708.184050  | -3.93%  | 24697.524385  | 26417.230980  | +6.96%          
  br_mis_pred:u      | 181.636830    | -1.34%  | 179.204890    | 170.759419    | -4.71%          
  l1i_cache:u        | 20761.661160  | -1.43%  | 20464.016425  | 21642.084178  | +5.76%          
  l1i_cache_refill:u | 0.022510      | -5.20%  | 0.021339      | 0.060935      | +185.55%        
  l1i_tlb:u          | 20761.661160  | +5.94%  | 21994.678087  | 21642.084178  | -1.60%          
  l1i_tlb_refill:u   | 0.001470      | -4.57%  | 0.001403      | 0.001710      | +21.89%         
  l2i_cache:u        | 0.022470      | -5.61%  | 0.021210      | 0.060935      | +187.29%        
  l2i_cache_refill:u | 0.015570      | -9.01%  | 0.014166      | 0.058240      | +311.11%        
  l2i_tlb:u          | 0.002920      | +5.73%  | 0.003087      | 0.003285      | +6.40%          
  l2i_tlb_refill:u   | 0.001010      | +3.76%  | 0.001048      | 0.000860      | -17.93%         
  l1d_cache:u        | 11602.887170  | -9.88%  | 10456.637894  | 10191.979300  | -2.53%          
  l1d_cache_refill:u | 95.067110     | +5.85%  | 100.631261    | 0.319450      | -99.68%         
  l1d_tlb:u          | 11757.217430  | -8.29%  | 10782.063823  | 10385.395030  | -3.68%          
  l1d_tlb_refill:u   | 3.673320      | +3.52%  | 3.802639      | 0.001400      | -99.96%         
  l2d_cache:u        | 582.492480    | +3.41%  | 602.363712    | 3.521920      | -99.42%         
  l2d_cache_refill:u | 1.427820      | -5.41%  | 1.350511      | 0.015730      | -98.84%         
  l2d_tlb:u          | 3.696540      | +0.39%  | 3.710777      | 0.001920      | -99.95%         
  l2d_tlb_refill:u   | 0.026020      | -4.09%  | 0.024956      | 0.000300      | -98.80%         
  ll_cache:u         | 0.720580      | -3.92%  | 0.692365      | 0.004620      | -99.33%         
  ll_cache_miss:u    | 0.281480      | +1.93%  | 0.286915      | 0.003080      | -98.93%         
