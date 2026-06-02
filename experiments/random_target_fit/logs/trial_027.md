# Trial 027

## Summary

- elapsed_seconds: 3.478
- fit_feasible_continuous: False
- fit_feasible_integer: False
- integer_max_box_violation: 0.161340
- fit_vs_perturbed_max_abs_rel_error: 9.585852
- fit_vs_perturbed_rms_rel_error: 2.762476

## Random Source Templates

  template | module          | case                                                   | random_repeat | source                           | params_json
  ---------+-----------------+--------------------------------------------------------+---------------+----------------------------------+------------
  S1       | hot_region_loop | hot_b64_bp3_r1_dtlb_128m_pstr_n32768_p32768_np1_l1_sp1 | 34            | augmented_module_library.csv#201 |            
  S2       | fetch_amplifier | fetch_b64_d1_bp4_s16_r1_hot_4k_rand_n512_p1_np512_l4   | 41            | augmented_module_library.csv#534 |            

## Fitted Integer Templates

  template | module          | case                                                             | repeat_count | source                           
  ---------+-----------------+------------------------------------------------------------------+--------------+----------------------------------
  F1       | fetch_amplifier | fetch_b64_d1_bp4_s16_r1_dtlb_128m_pstr_n32768_p32768_np1_l1_sp1  | 12           | augmented_module_library.csv#621 
  F2       | hot_region_loop | hot_b64_bp3_r1_hot_16k_rand_n1024_p2_np512_l3                    | 41           | augmented_module_library.csv#123 
  F3       | fetch_amplifier | fetch_b128_d1_bp1_s16_r1_dtlb_128m_pstr_n32768_p32768_np1_l0_sp1 | 13           | augmented_module_library.csv#1355
  F4       | hot_region_loop | hot_b64_bp4_r1_dtlb_128m_pstr_n32768_p32768_np1_l1_sp1           | 20           | augmented_module_library.csv#306 

## Metrics

  metric             | original      | perturb | perturbed     | fitted        | fit_vs_perturbed
  -------------------+---------------+---------+---------------+---------------+-----------------
  instructions:u     | 122170.881519 | +9.09%  | 133281.172804 | 142383.446488 | +6.83%          
  br_retired:u       | 25823.754842  | +5.46%  | 27233.082861  | 26101.870398  | -4.15%          
  br_mis_pred:u      | 2421.612097   | +0.42%  | 2431.723103   | 2322.040195   | -4.51%          
  l1i_cache:u        | 41266.225656  | -5.98%  | 38800.305566  | 42030.787349  | +8.33%          
  l1i_cache_refill:u | 0.029814      | -3.54%  | 0.028759      | 0.192975      | +571.01%        
  l1i_tlb:u          | 41266.225656  | +4.46%  | 43107.517831  | 42030.787349  | -2.50%          
  l1i_tlb_refill:u   | 0.000963      | -3.82%  | 0.000926      | 0.001961      | +111.81%        
  l2i_cache:u        | 0.029804      | -3.40%  | 0.028792      | 0.192945      | +570.14%        
  l2i_cache_refill:u | 0.015007      | -9.38%  | 0.013600      | 0.028272      | +107.88%        
  l2i_tlb:u          | 0.001887      | -7.48%  | 0.001746      | 0.018482      | +958.59%        
  l2i_tlb_refill:u   | 0.000652      | +4.58%  | 0.000682      | 0.001294      | +89.60%         
  l1d_cache:u        | 27391.437377  | -7.67%  | 25291.177225  | 23891.500546  | -5.53%          
  l1d_cache_refill:u | 2175.780227   | -8.91%  | 1982.002937   | 2054.337290   | +3.65%          
  l1d_tlb:u          | 39639.957718  | -6.76%  | 36961.348242  | 35651.416376  | -3.54%          
  l1d_tlb_refill:u   | 2276.736576   | -3.33%  | 2200.868489   | 2147.003476   | -2.45%          
  l2d_cache:u        | 11038.437795  | +1.40%  | 11192.433770  | 10896.057638  | -2.65%          
  l2d_cache_refill:u | 4409.132334   | -7.39%  | 4083.138050   | 4515.069029   | +10.58%         
  l2d_tlb:u          | 2278.032740   | -3.30%  | 2202.964257   | 2165.852343   | -1.68%          
  l2d_tlb_refill:u   | 2181.106289   | -1.04%  | 2158.477711   | 2053.236178   | -4.88%          
  ll_cache:u         | 4352.608969   | -3.44%  | 4202.935505   | 4454.974129   | +6.00%          
  ll_cache_miss:u    | 4101.088200   | -0.12%  | 4096.300278   | 4103.004732   | +0.16%          
