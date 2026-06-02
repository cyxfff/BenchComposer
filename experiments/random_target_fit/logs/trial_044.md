# Trial 044

## Summary

- elapsed_seconds: 3.813
- fit_feasible_continuous: False
- fit_feasible_integer: False
- integer_max_box_violation: 0.841680
- fit_vs_perturbed_max_abs_rel_error: 0.978811
- fit_vs_perturbed_rms_rel_error: 0.406916

## Random Source Templates

  template | module          | case                                                           | random_repeat | source                           | params_json
  ---------+-----------------+----------------------------------------------------------------+---------------+----------------------------------+------------
  S1       | hot_region_loop | hot_b64_bp4_r1_cold_512k_nstr_n65536_p128_np512_l4_sn1         | 71            | augmented_module_library.csv#271 |            
  S2       | fetch_amplifier | fetch_b64_d2_bp4_s16_r1_cold_1m_nstr_n131072_p256_np512_l3_sn1 | 75            | augmented_module_library.csv#922 |            
  S3       | fetch_amplifier | fetch_b64_d4_bp1_s16_r1_hot_4k_nstr_n512_p1_np512_l2_sn1       | 17            | augmented_module_library.csv#947 |            
  S4       | fetch_amplifier | fetch_b64_d2_bp4_s16_r1_cold_128k_nstr_n16384_p32_np512_l2_sn8 | 30            | augmented_module_library.csv#870 |            
  S5       | fetch_amplifier | fetch_b64_d1_bp1_s16_r1_cold_128k_nstr_n16384_p32_np512_l1_sn1 | 50            | augmented_module_library.csv#339 |            

## Fitted Integer Templates

  template | module          | case                                                            | repeat_count | source                           
  ---------+-----------------+-----------------------------------------------------------------+--------------+----------------------------------
  F1       | fetch_amplifier | fetch_b64_d4_bp2_s16_r1_cold_512k_nstr_n65536_p128_np512_l3_sn1 | 218          | augmented_module_library.csv#1107
  F2       | fetch_amplifier | fetch_b128_d2_bp4_s16_r1_cold_1m_nstr_n131072_p256_np512_l1_sn8 | 11           | augmented_module_library.csv#1861
  F3       | fetch_amplifier | fetch_b64_d1_bp1_s16_r1_cold_1m_nstr_n131072_p256_np512_l1_sn16 | 7            | augmented_module_library.csv#392 
  F4       | fetch_amplifier | fetch_b64_d1_bp2_s16_r1_cold_128k_rand_n16384_p32_np512_l1      | 13           | augmented_module_library.csv#461 
  F5       | fetch_amplifier | fetch_b64_d1_bp2_s16_r1_hot_4k_rand_n512_p1_np512_l4            | 13           | augmented_module_library.csv#429 
  F6       | fetch_amplifier | fetch_b64_d2_bp1_s16_r1_cold_128k_nstr_n16384_p32_np512_l4_sn4  | 1            | augmented_module_library.csv#667 

## Metrics

  metric             | original      | perturb | perturbed     | fitted        | fit_vs_perturbed
  -------------------+---------------+---------+---------------+---------------+-----------------
  instructions:u     | 377848.358190 | -0.77%  | 374920.650627 | 410774.362300 | +9.56%          
  br_retired:u       | 76904.418740  | -5.59%  | 72603.002174  | 70479.616390  | -2.92%          
  br_mis_pred:u      | 6379.289840   | -9.87%  | 5749.547817   | 5870.823710   | +2.11%          
  l1i_cache:u        | 125907.446380 | +8.50%  | 136613.690032 | 127762.533960 | -6.48%          
  l1i_cache_refill:u | 0.042180      | +3.79%  | 0.043778      | 0.059890      | +36.80%         
  l1i_tlb:u          | 125907.446380 | +3.28%  | 130031.663765 | 127762.533960 | -1.75%          
  l1i_tlb_refill:u   | 0.002520      | -6.28%  | 0.002362      | 0.002990      | +26.60%         
  l2i_cache:u        | 0.042170      | -3.16%  | 0.040838      | 0.059890      | +46.65%         
  l2i_cache_refill:u | 0.032750      | -0.07%  | 0.032725      | 0.046280      | +41.42%         
  l2i_tlb:u          | 0.004750      | -6.59%  | 0.004437      | 0.005980      | +34.78%         
  l2i_tlb_refill:u   | 0.001720      | -9.64%  | 0.001554      | 0.001760      | +13.24%         
  l1d_cache:u        | 81144.985730  | +0.94%  | 81910.347262  | 79662.716170  | -2.74%          
  l1d_cache_refill:u | 2232.300970   | -1.04%  | 2208.977141   | 2203.856600   | -0.23%          
  l1d_tlb:u          | 92427.503720  | -6.71%  | 86222.721879  | 87500.715530  | +1.48%          
  l1d_tlb_refill:u   | 150.950850    | +8.92%  | 164.408851    | 9.588290      | -94.17%         
  l2d_cache:u        | 17512.384890  | +2.47%  | 17945.637674  | 17610.349420  | -1.87%          
  l2d_cache_refill:u | 2082.977240   | -6.98%  | 1937.488861   | 1985.916000   | +2.50%          
  l2d_tlb:u          | 152.055480    | +3.80%  | 157.827294    | 9.758940      | -93.82%         
  l2d_tlb_refill:u   | 0.184690      | +5.02%  | 0.193968      | 0.004110      | -97.88%         
  ll_cache:u         | 2081.258650   | -1.71%  | 2045.621065   | 1983.903880   | -3.02%          
  ll_cache_miss:u    | 15.790790     | +1.26%  | 15.990120     | 15.623580     | -2.29%          
