# Trial 036

## Summary

- elapsed_seconds: 3.442
- fit_feasible_continuous: False
- fit_feasible_integer: False
- integer_max_box_violation: 0.728479
- fit_vs_perturbed_max_abs_rel_error: 0.828479
- fit_vs_perturbed_rms_rel_error: 0.353726

## Random Source Templates

  template | module          | case                                                            | random_repeat | source                            | params_json
  ---------+-----------------+-----------------------------------------------------------------+---------------+-----------------------------------+------------
  S1       | branch_pressure | bpress_b64_bp2_a2048_r1_pstr_n8192_p8192_np1_sp65               | 71            | augmented_module_library.csv#7692 |            
  S2       | fetch_amplifier | fetch_b64_d1_bp2_s16_r1_cold_128k_nstr_n16384_p32_np512_l4_sn16 | 12            | augmented_module_library.csv#459  |            
  S3       | fetch_amplifier | fetch_b64_d4_bp2_s16_r1_cold_1m_nstr_n131072_p256_np512_l4_sn1  | 8             | augmented_module_library.csv#1136 |            
  S4       | branch_pressure | bpress_b64_bp4_a512_r1_lin_n512_p1_np512                        | 33            | augmented_module_library.csv#7693 |            
  S5       | fetch_amplifier | fetch_b128_d2_bp4_s16_r1_cold_128k_nstr_n16384_p32_np512_l3_sn4 | 26            | augmented_module_library.csv#1818 |            

## Fitted Integer Templates

  template | module          | case                                                       | repeat_count | source                           
  ---------+-----------------+------------------------------------------------------------+--------------+----------------------------------
  F1       | hot_region_loop | hot_b64_bp2_r1_dtlb_128m_rand_n32768_p32768_np1_l4         | 145          | augmented_module_library.csv#104 
  F2       | fetch_amplifier | fetch_b64_d1_bp1_s16_r1_cold_1m_rand_n131072_p256_np512_l4 | 38           | augmented_module_library.csv#409 
  F3       | data_pressure   | dpress_a4096_r1_rand_n8192_p8192_np1                       | 23           | augmented_module_library.csv#7676
  F4       | hot_region_loop | hot_b64_bp2_r1_cold_1m_rand_n131072_p256_np512_l4          | 74           | augmented_module_library.csv#94  

## Metrics

  metric             | original      | perturb | perturbed     | fitted        | fit_vs_perturbed
  -------------------+---------------+---------+---------------+---------------+-----------------
  instructions:u     | 395751.865200 | +8.15%  | 427994.232515 | 466421.366060 | +8.98%          
  br_retired:u       | 45487.353400  | +0.29%  | 45619.970271  | 41758.191963  | -8.47%          
  br_mis_pred:u      | 2592.427220   | -4.11%  | 2485.849555   | 2384.857114   | -4.06%          
  l1i_cache:u        | 82222.741260  | +6.84%  | 87846.849401  | 86187.932261  | -1.89%          
  l1i_cache_refill:u | 5.808200      | -6.65%  | 5.422204      | 9.699072      | +78.88%         
  l1i_tlb:u          | 82222.741260  | -2.76%  | 79954.659240  | 86187.932261  | +7.80%          
  l1i_tlb_refill:u   | 0.322220      | +2.81%  | 0.331287      | 0.523576      | +58.04%         
  l2i_cache:u        | 5.803190      | +9.67%  | 6.364290      | 9.709139      | +52.56%         
  l2i_cache_refill:u | 4.528640      | -7.60%  | 4.184390      | 7.651069      | +82.85%         
  l2i_tlb:u          | 0.682430      | +2.91%  | 0.702299      | 1.068636      | +52.16%         
  l2i_tlb_refill:u   | 0.297500      | +6.32%  | 0.316291      | 0.503076      | +59.05%         
  l1d_cache:u        | 194253.906480 | +9.02%  | 211776.696320 | 178513.638944 | -15.71%         
  l1d_cache_refill:u | 148365.578140 | +0.55%  | 149185.218261 | 157462.235738 | +5.55%          
  l1d_tlb:u          | 490251.880920 | +8.07%  | 529791.879210 | 477690.502582 | -9.83%          
  l1d_tlb_refill:u   | 145908.696240 | +7.33%  | 156609.738407 | 157148.648160 | +0.34%          
  l2d_cache:u        | 761236.692720 | -3.00%  | 738406.724658 | 759108.662242 | +2.80%          
  l2d_cache_refill:u | 295974.644520 | -0.20%  | 295378.861235 | 302222.471357 | +2.32%          
  l2d_tlb:u          | 145933.256200 | +2.58%  | 149692.885368 | 157203.248616 | +5.02%          
  l2d_tlb_refill:u   | 145586.458600 | -0.83%  | 144384.609686 | 131423.891490 | -8.98%          
  ll_cache:u         | 292933.603560 | +3.92%  | 304423.880526 | 297563.313820 | -2.25%          
  ll_cache_miss:u    | 102086.662260 | +8.34%  | 110599.472935 | 122677.760993 | +10.92%         
