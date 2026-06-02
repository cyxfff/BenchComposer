# Trial 002

## Summary

- elapsed_seconds: 3.531
- fit_feasible_continuous: False
- fit_feasible_integer: False
- integer_max_box_violation: 0.022951
- fit_vs_perturbed_max_abs_rel_error: 0.907646
- fit_vs_perturbed_rms_rel_error: 0.317758

## Random Source Templates

  template | module          | case                                                            | random_repeat | source                            | params_json
  ---------+-----------------+-----------------------------------------------------------------+---------------+-----------------------------------+------------
  S1       | fetch_amplifier | fetch_b128_d1_bp2_s16_r1_cold_128k_nstr_n16384_p32_np512_l1_sn8 | 42            | augmented_module_library.csv#1391 |            
  S2       | hot_region_loop | hot_b64_bp2_r1_dtlb_128m_pstr_n32768_p32768_np1_l1_sp1          | 70            | augmented_module_library.csv#96   |            
  S3       | fetch_amplifier | fetch_b64_d2_bp4_s16_r1_cold_1m_nstr_n131072_p256_np512_l1_sn4  | 11            | augmented_module_library.csv#915  |            

## Fitted Integer Templates

  template | module          | case                                                             | repeat_count | source                           
  ---------+-----------------+------------------------------------------------------------------+--------------+----------------------------------
  F1       | fetch_amplifier | fetch_b64_d1_bp4_s16_r1_dtlb_128m_pstr_n32768_p32768_np1_l1_sp1  | 16           | augmented_module_library.csv#621 
  F2       | fetch_amplifier | fetch_b128_d4_bp1_s16_r1_cold_128k_nstr_n16384_p32_np512_l1_sn4  | 38           | augmented_module_library.csv#1915
  F3       | hot_region_loop | hot_b64_bp2_r1_dtlb_128m_rand_n32768_p32768_np1_l1               | 54           | augmented_module_library.csv#101 
  F4       | fetch_amplifier | fetch_b128_d1_bp1_s16_r1_cold_512k_nstr_n65536_p128_np512_l1_sn1 | 23           | augmented_module_library.csv#1309

## Metrics

  metric             | original      | perturb | perturbed     | fitted        | fit_vs_perturbed
  -------------------+---------------+---------+---------------+---------------+-----------------
  instructions:u     | 248945.537291 | +8.98%  | 271297.601571 | 272570.229134 | +0.47%          
  br_retired:u       | 41628.276293  | -7.36%  | 38563.461659  | 39620.414725  | +2.74%          
  br_mis_pred:u      | 5581.429609   | -7.61%  | 5156.617038   | 4997.761315   | -3.08%          
  l1i_cache:u        | 88865.002435  | +5.20%  | 93486.097931  | 88889.577322  | -4.92%          
  l1i_cache_refill:u | 0.046891      | +1.76%  | 0.047718      | 0.075440      | +58.10%         
  l1i_tlb:u          | 88865.002435  | +2.48%  | 91068.685561  | 88889.577322  | -2.39%          
  l1i_tlb_refill:u   | 0.001470      | +5.08%  | 0.001545      | 0.002084      | +34.93%         
  l2i_cache:u        | 0.046891      | +5.63%  | 0.049531      | 0.075434      | +52.30%         
  l2i_cache_refill:u | 0.024678      | +2.50%  | 0.025295      | 0.039584      | +56.49%         
  l2i_tlb:u          | 0.002708      | +6.42%  | 0.002882      | 0.004201      | +45.77%         
  l2i_tlb_refill:u   | 0.000864      | -6.62%  | 0.000807      | 0.001540      | +90.76%         
  l1d_cache:u        | 41941.097729  | -6.89%  | 39051.577244  | 41146.798860  | +5.37%          
  l1d_cache_refill:u | 5537.992760   | +8.16%  | 5989.859705   | 5657.889631   | -5.54%          
  l1d_tlb:u          | 68331.941748  | -4.44%  | 65295.334208  | 63371.680587  | -2.95%          
  l1d_tlb_refill:u   | 4801.233958   | -3.46%  | 4634.883522   | 4764.648809   | +2.80%          
  l2d_cache:u        | 30138.359115  | +6.56%  | 32115.590757  | 31963.702960  | -0.47%          
  l2d_cache_refill:u | 9320.181282   | +4.73%  | 9760.726294   | 9693.487931   | -0.69%          
  l2d_tlb:u          | 4808.399614   | +6.13%  | 5103.263955   | 4788.703301   | -6.16%          
  l2d_tlb_refill:u   | 4489.403999   | -6.32%  | 4205.788722   | 4490.248297   | +6.76%          
  ll_cache:u         | 9295.937028   | -8.11%  | 8541.811427   | 9540.743350   | +11.69%         
  ll_cache_miss:u    | 8456.444792   | +1.71%  | 8600.833282   | 8790.144602   | +2.20%          
