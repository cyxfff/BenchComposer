# Trial 004

## Summary

- elapsed_seconds: 4.525
- fit_feasible_continuous: False
- fit_feasible_integer: False
- integer_max_box_violation: 0.118240
- fit_vs_perturbed_max_abs_rel_error: 2.723178
- fit_vs_perturbed_rms_rel_error: 1.044128

## Random Source Templates

  template | module          | case                                                             | random_repeat | source                            | params_json
  ---------+-----------------+------------------------------------------------------------------+---------------+-----------------------------------+------------
  S1       | fetch_amplifier | fetch_b64_d1_bp4_s16_r1_cold_512k_rand_n65536_p128_np512_l1      | 20            | augmented_module_library.csv#591  |            
  S2       | hot_region_loop | hot_b64_bp2_r1_hot_4k_nstr_n512_p1_np512_l1_sn1                  | 47            | augmented_module_library.csv#1    |            
  S3       | fetch_amplifier | fetch_b64_d4_bp4_s16_r1_cold_512k_nstr_n65536_p128_np512_l1_sn16 | 19            | augmented_module_library.csv#1207 |            
  S4       | hot_region_loop | hot_b64_bp2_r1_cold_1m_nstr_n131072_p256_np512_l3_sn16           | 26            | augmented_module_library.csv#85   |            
  S5       | hot_region_loop | hot_b64_bp2_r1_cold_128k_nstr_n16384_p32_np512_l1_sn1            | 77            | augmented_module_library.csv#24   |            
  S6       | hot_region_loop | hot_b64_bp4_r1_cold_128k_nstr_n16384_p32_np512_l1_sn8            | 7             | augmented_module_library.csv#236  |            

## Fitted Integer Templates

  template | module          | case                                                             | repeat_count | source                           
  ---------+-----------------+------------------------------------------------------------------+--------------+----------------------------------
  F1       | fetch_amplifier | fetch_b64_d4_bp2_s16_r1_cold_512k_nstr_n65536_p128_np512_l1_sn16 | 30           | augmented_module_library.csv#1102
  F2       | hot_region_loop | hot_b64_bp3_r1_cold_1m_rand_n131072_p256_np512_l1                | 19           | augmented_module_library.csv#196 
  F3       | hot_region_loop | hot_b64_bp3_r1_hot_4k_rand_n512_p1_np512_l4                      | 60           | augmented_module_library.csv#114 
  F4       | fetch_amplifier | fetch_b128_d4_bp2_s16_r1_cold_1m_nstr_n131072_p256_np512_l4_sn16 | 6            | augmented_module_library.csv#2084
  F5       | fetch_amplifier | fetch_b128_d2_bp4_s16_r1_cold_1m_nstr_n131072_p256_np512_l4_sn16 | 14           | augmented_module_library.csv#1874
  F6       | hot_region_loop | hot_b64_bp2_r1_cold_1m_nstr_n131072_p256_np512_l1_sn4            | 25           | augmented_module_library.csv#75  

## Metrics

  metric             | original      | perturb | perturbed     | fitted        | fit_vs_perturbed
  -------------------+---------------+---------+---------------+---------------+-----------------
  instructions:u     | 244634.976320 | +3.05%  | 252084.603792 | 233943.520782 | -7.20%          
  br_retired:u       | 39268.949340  | -1.10%  | 38835.175666  | 40535.860414  | +4.38%          
  br_mis_pred:u      | 1491.195770   | +4.12%  | 1552.674519   | 1478.705791   | -4.76%          
  l1i_cache:u        | 49231.855550  | +9.63%  | 53971.459606  | 50584.283755  | -6.28%          
  l1i_cache_refill:u | 0.049690      | -9.29%  | 0.045075      | 0.167822      | +272.32%        
  l1i_tlb:u          | 49231.855550  | -7.28%  | 45645.701420  | 50584.283755  | +10.82%         
  l1i_tlb_refill:u   | 0.003020      | -8.40%  | 0.002766      | 0.005188      | +87.56%         
  l2i_cache:u        | 0.049670      | +3.71%  | 0.051513      | 0.167921      | +225.98%        
  l2i_cache_refill:u | 0.041980      | +2.38%  | 0.042978      | 0.156776      | +264.78%        
  l2i_tlb:u          | 0.007220      | +4.10%  | 0.007516      | 0.014761      | +96.39%         
  l2i_tlb_refill:u   | 0.001810      | -7.60%  | 0.001672      | 0.003112      | +86.09%         
  l1d_cache:u        | 27856.217870  | +3.89%  | 28940.646944  | 29304.964461  | +1.26%          
  l1d_cache_refill:u | 2641.627600   | -9.28%  | 2396.522010   | 2320.648192   | -3.17%          
  l1d_tlb:u          | 33482.398830  | -3.33%  | 32367.643749  | 31280.003127  | -3.36%          
  l1d_tlb_refill:u   | 1275.399120   | -2.58%  | 1242.504393   | 1301.333780   | +4.73%          
  l2d_cache:u        | 31232.229780  | -8.52%  | 28571.904559  | 29361.295704  | +2.76%          
  l2d_cache_refill:u | 7697.467880   | +4.30%  | 8028.643763   | 7586.779587   | -5.50%          
  l2d_tlb:u          | 1297.991390   | +5.35%  | 1367.436129   | 1302.762541   | -4.73%          
  l2d_tlb_refill:u   | 0.138000      | -1.65%  | 0.135727      | 0.008142      | -94.00%         
  ll_cache:u         | 7694.725440   | -7.04%  | 7152.999926   | 7583.908667   | +6.02%          
  ll_cache_miss:u    | 1234.638100   | +3.69%  | 1280.173453   | 1232.891794   | -3.69%          
