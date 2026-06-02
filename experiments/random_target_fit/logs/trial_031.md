# Trial 031

## Summary

- elapsed_seconds: 3.674
- fit_feasible_continuous: False
- fit_feasible_integer: False
- integer_max_box_violation: 0.881696
- fit_vs_perturbed_max_abs_rel_error: 48.682877
- fit_vs_perturbed_rms_rel_error: 22.193020

## Random Source Templates

  template | module          | case                                                           | random_repeat | source                           | params_json
  ---------+-----------------+----------------------------------------------------------------+---------------+----------------------------------+------------
  S1       | fetch_amplifier | fetch_b64_d1_bp1_s16_r1_cold_1m_nstr_n131072_p256_np512_l3_sn4 | 66            | augmented_module_library.csv#398 |            
  S2       | hot_region_loop | hot_b64_bp2_r1_hot_4k_nstr_n512_p1_np512_l3_sn1                | 10            | augmented_module_library.csv#3   |            

## Fitted Integer Templates

  template | module          | case                                                           | repeat_count | source                           
  ---------+-----------------+----------------------------------------------------------------+--------------+----------------------------------
  F1       | fetch_amplifier | fetch_b64_d1_bp1_s16_r1_cold_1m_nstr_n131072_p256_np512_l3_sn4 | 63           | augmented_module_library.csv#398 
  F2       | hot_region_loop | hot_b64_bp4_r1_cold_128k_nstr_n16384_p32_np512_l4_sn4          | 1            | augmented_module_library.csv#247 
  F3       | data_pressure   | dpress_a4096_r1_rand_n512_p1_np512                             | 1            | augmented_module_library.csv#7686
  F4       | fetch_amplifier | fetch_b64_d4_bp4_s16_r1_cold_128k_nstr_n16384_p32_np512_l4_sn4 | 4            | augmented_module_library.csv#1192

## Metrics

  metric             | original      | perturb | perturbed     | fitted        | fit_vs_perturbed
  -------------------+---------------+---------+---------------+---------------+-----------------
  instructions:u     | 142545.828920 | -8.07%  | 131045.402327 | 135427.569710 | +3.34%          
  br_retired:u       | 19042.748940  | +2.21%  | 19462.691332  | 18556.678760  | -4.66%          
  br_mis_pred:u      | 3988.500180   | -3.57%  | 3845.928046   | 3861.096280   | +0.39%          
  l1i_cache:u        | 60090.254180  | +0.99%  | 60687.606405  | 57973.500600  | -4.47%          
  l1i_cache_refill:u | 0.017370      | +0.34%  | 0.017429      | 0.861110      | +4840.65%       
  l1i_tlb:u          | 60090.254180  | -1.56%  | 59152.782873  | 57973.500600  | -1.99%          
  l1i_tlb_refill:u   | 0.000950      | +9.66%  | 0.001042      | 0.049470      | +4648.73%       
  l2i_cache:u        | 0.017360      | +6.84%  | 0.018548      | 0.860100      | +4537.10%       
  l2i_cache_refill:u | 0.014690      | +7.38%  | 0.015774      | 0.783710      | +4868.29%       
  l2i_tlb:u          | 0.002760      | -4.35%  | 0.002640      | 0.078710      | +2881.52%       
  l2i_tlb_refill:u   | 0.000580      | +1.87%  | 0.000591      | 0.014800      | +2404.96%       
  l1d_cache:u        | 37642.058800  | +9.49%  | 41215.269207  | 39709.925750  | -3.65%          
  l1d_cache_refill:u | 879.003340    | +8.56%  | 954.232650    | 914.581520    | -4.16%          
  l1d_tlb:u          | 50104.930000  | -3.17%  | 48516.051777  | 51651.805330  | +6.46%          
  l1d_tlb_refill:u   | 136.216020    | -8.41%  | 124.754842    | 143.352950    | +14.91%         
  l2d_cache:u        | 36670.613420  | +9.38%  | 40109.003147  | 38785.626030  | -3.30%          
  l2d_cache_refill:u | 6356.146080   | +1.20%  | 6432.154408   | 6068.515480   | -5.65%          
  l2d_tlb:u          | 141.836040    | +8.68%  | 154.150589    | 148.741050    | -3.51%          
  l2d_tlb_refill:u   | 0.183420      | -8.24%  | 0.168304      | 0.036040      | -78.59%         
  ll_cache:u         | 6354.601980   | -8.42%  | 5819.480608   | 6066.253660   | +4.24%          
  ll_cache_miss:u    | 31.012980     | -0.57%  | 30.835324     | 0.564420      | -98.17%         
