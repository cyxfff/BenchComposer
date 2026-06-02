# Trial 040

## Summary

- elapsed_seconds: 3.505
- fit_feasible_continuous: False
- fit_feasible_integer: False
- integer_max_box_violation: 0.870184
- fit_vs_perturbed_max_abs_rel_error: 0.973460
- fit_vs_perturbed_rms_rel_error: 0.407855

## Random Source Templates

  template | module          | case                                                             | random_repeat | source                            | params_json
  ---------+-----------------+------------------------------------------------------------------+---------------+-----------------------------------+------------
  S1       | fetch_amplifier | fetch_b128_d1_bp4_s16_r1_cold_512k_nstr_n65536_p128_np512_l1_sn4 | 71            | augmented_module_library.csv#1520 |            
  S2       | fetch_amplifier | fetch_b128_d2_bp1_s16_r1_cold_128k_rand_n16384_p32_np512_l2      | 69            | augmented_module_library.csv#1617 |            
  S3       | fetch_amplifier | fetch_b64_d1_bp4_s16_r1_hot_4k_rand_n512_p1_np512_l4             | 76            | augmented_module_library.csv#534  |            
  S4       | fetch_amplifier | fetch_b128_d1_bp4_s16_r1_hot_16k_nstr_n1024_p2_np512_l1_sn1      | 5             | augmented_module_library.csv#1481 |            

## Fitted Integer Templates

  template | module          | case                                                             | repeat_count | source                           
  ---------+-----------------+------------------------------------------------------------------+--------------+----------------------------------
  F1       | fetch_amplifier | fetch_b128_d1_bp4_s16_r1_cold_128k_rand_n16384_p32_np512_l1      | 112          | augmented_module_library.csv#1511
  F2       | fetch_amplifier | fetch_b128_d4_bp1_s16_r1_cold_512k_nstr_n65536_p128_np512_l4_sn4 | 16           | augmented_module_library.csv#1952
  F3       | fetch_amplifier | fetch_b128_d2_bp1_s16_r1_hot_16k_rand_n1024_p2_np512_l4          | 48           | augmented_module_library.csv#1594
  F4       | fetch_amplifier | fetch_b128_d2_bp2_s16_r1_cold_128k_nstr_n16384_p32_np512_l3_sn16 | 8            | augmented_module_library.csv#1715

## Metrics

  metric             | original      | perturb | perturbed     | fitted        | fit_vs_perturbed
  -------------------+---------------+---------+---------------+---------------+-----------------
  instructions:u     | 641118.236580 | +7.80%  | 691135.048749 | 638417.865711 | -7.63%          
  br_retired:u       | 131073.188460 | -6.75%  | 122232.043964 | 130025.925578 | +6.38%          
  br_mis_pred:u      | 18222.148750  | +8.62%  | 19792.136804  | 17917.441969  | -9.47%          
  l1i_cache:u        | 278780.407060 | +3.70%  | 289083.922698 | 271696.584963 | -6.01%          
  l1i_cache_refill:u | 0.054390      | -4.96%  | 0.051695      | 0.080835      | +56.37%         
  l1i_tlb:u          | 278780.407060 | -9.78%  | 251516.974663 | 271696.584963 | +8.02%          
  l1i_tlb_refill:u   | 0.001850      | +5.91%  | 0.001959      | 0.002188      | +11.66%         
  l2i_cache:u        | 0.054380      | -6.96%  | 0.050596      | 0.080808      | +59.71%         
  l2i_cache_refill:u | 0.033580      | -0.83%  | 0.033302      | 0.039032      | +17.21%         
  l2i_tlb:u          | 0.052410      | -9.25%  | 0.047563      | 0.004367      | -90.82%         
  l2i_tlb_refill:u   | 0.000830      | +4.63%  | 0.000868      | 0.000809      | -6.86%          
  l1d_cache:u        | 147228.179730 | +5.41%  | 155198.901762 | 147240.792761 | -5.13%          
  l1d_cache_refill:u | 8932.679400   | +5.24%  | 9400.571494   | 9527.280631   | +1.35%          
  l1d_tlb:u          | 192284.899070 | -9.70%  | 173636.301025 | 192456.508525 | +10.84%         
  l1d_tlb_refill:u   | 1436.427090   | +8.95%  | 1564.930621   | 1435.993343   | -8.24%          
  l2d_cache:u        | 49591.334360  | +0.81%  | 49994.889974  | 49659.646157  | -0.67%          
  l2d_cache_refill:u | 1691.667160   | -4.34%  | 1618.321111   | 1656.616278   | +2.37%          
  l2d_tlb:u          | 1437.451670   | -2.76%  | 1397.736743   | 1472.619797   | +5.36%          
  l2d_tlb_refill:u   | 0.123330      | -9.26%  | 0.111910      | 0.002970      | -97.35%         
  ll_cache:u         | 1689.347070   | +4.22%  | 1760.641299   | 1655.017525   | -6.00%          
  ll_cache_miss:u    | 52.746100     | +4.12%  | 54.919034     | 1.637458      | -97.02%         
