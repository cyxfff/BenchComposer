# Trial 021

## Summary

- elapsed_seconds: 15.936
- fit_feasible_continuous: False
- fit_feasible_integer: False
- integer_max_box_violation: 0.899412
- fit_vs_perturbed_max_abs_rel_error: 1.788116
- fit_vs_perturbed_rms_rel_error: 0.749197

## Random Source Templates

  template | module              | case                                                            | random_repeat | source                            | params_json
  ---------+---------------------+-----------------------------------------------------------------+---------------+-----------------------------------+------------
  S1       | fetch_amplifier     | fetch_b64_d2_bp2_s16_r1_cold_512k_nstr_n65536_p128_np512_l4_sn4 | 15            | augmented_module_library.csv#797  |            
  S2       | cold_block_sequence | cold_b1000_d4_linear_cold_128k_nstr_n16384_p32_np512_l2_sn16    | 47            | augmented_module_library.csv#2446 |            

## Fitted Integer Templates

  template | module              | case                                                           | repeat_count | source                           
  ---------+---------------------+----------------------------------------------------------------+--------------+----------------------------------
  F1       | cold_block_sequence | cold_b1000_d1_linear_cold_128k_rand_n16384_p32_np512_l4        | 1            | augmented_module_library.csv#2249
  F2       | hot_region_loop     | hot_b64_bp2_r1_cold_128k_nstr_n16384_p32_np512_l2_sn16         | 49           | augmented_module_library.csv#31  
  F3       | fetch_amplifier     | fetch_b64_d4_bp1_s16_r1_cold_128k_nstr_n16384_p32_np512_l4_sn4 | 255          | augmented_module_library.csv#982 

## Metrics

  metric             | original       | perturb | perturbed      | fitted        | fit_vs_perturbed
  -------------------+----------------+---------+----------------+---------------+-----------------
  instructions:u     | 1002671.788873 | +3.68%  | 1039542.147469 | 473519.813041 | -54.45%         
  br_retired:u       | 75027.442583   | -0.79%  | 74431.434138   | 53577.098118  | -28.02%         
  br_mis_pred:u      | 12155.831134   | +7.10%  | 13019.478895   | 4662.256552   | -64.19%         
  l1i_cache:u        | 304507.035419  | -0.54%  | 302852.927738  | 125518.160543 | -58.55%         
  l1i_cache_refill:u | 1228.348809    | -8.65%  | 1122.048025    | 1198.468619   | +6.81%          
  l1i_tlb:u          | 304507.035419  | +3.69%  | 315741.655252  | 125518.160543 | -60.25%         
  l1i_tlb_refill:u   | 0.115220       | +4.43%  | 0.120329       | 0.335492      | +178.81%        
  l2i_cache:u        | 1228.348225    | +7.19%  | 1316.727638    | 1198.467302   | -8.98%          
  l2i_cache_refill:u | 441.469275     | -3.35%  | 426.680276     | 242.179709    | -43.24%         
  l2i_tlb:u          | 0.151042       | -3.37%  | 0.145954       | 0.340495      | +133.29%        
  l2i_tlb_refill:u   | 0.001975       | +3.50%  | 0.002044       | 0.001589      | -22.25%         
  l1d_cache:u        | 160551.269121  | +8.16%  | 173650.679447  | 106885.929178 | -38.45%         
  l1d_cache_refill:u | 15290.410613   | +6.11%  | 16225.379978   | 11806.112547  | -27.24%         
  l1d_tlb:u          | 166578.090673  | +9.32%  | 182106.609139  | 113101.044194 | -37.89%         
  l1d_tlb_refill:u   | 1964.224212    | +2.34%  | 2010.277158    | 943.412913    | -53.07%         
  l2d_cache:u        | 475120.627243  | -5.56%  | 448682.543163  | 224168.533444 | -50.04%         
  l2d_cache_refill:u | 13377.082360   | -1.62%  | 13159.929153   | 149.436740    | -98.86%         
  l2d_tlb:u          | 1965.916621    | -2.03%  | 1926.102876    | 950.858199    | -50.63%         
  l2d_tlb_refill:u   | 0.077400       | +9.31%  | 0.084607       | 0.001133      | -98.66%         
  ll_cache:u         | 802.592914     | -8.94%  | 730.847513     | 11.942005     | -98.37%         
  ll_cache_miss:u    | 79.523316      | +7.21%  | 85.256737      | 0.050173      | -99.94%         
