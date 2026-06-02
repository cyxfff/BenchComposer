# Trial 042

## Summary

- elapsed_seconds: 14.123
- fit_feasible_continuous: False
- fit_feasible_integer: False
- integer_max_box_violation: 0.899998
- fit_vs_perturbed_max_abs_rel_error: 0.999998
- fit_vs_perturbed_rms_rel_error: 0.795142

## Random Source Templates

  template | module          | case                                                             | random_repeat | source                            | params_json
  ---------+-----------------+------------------------------------------------------------------+---------------+-----------------------------------+------------
  S1       | itlb            | itlb_f1024_l2_r1_cold_128k_nstr_n16384_p32_np512_l0_sn8          | 61            | augmented_module_library.csv#7162 |            
  S2       | fetch_amplifier | fetch_b128_d2_bp4_s16_r1_cold_512k_nstr_n65536_p128_np512_l1_sn4 | 73            | augmented_module_library.csv#1835 |            
  S3       | fetch_amplifier | fetch_b128_d1_bp1_s16_r1_cold_128k_nstr_n16384_p32_np512_l1_sn8  | 63            | augmented_module_library.csv#1286 |            

## Fitted Integer Templates

  template | module          | case                                                              | repeat_count | source                           
  ---------+-----------------+-------------------------------------------------------------------+--------------+----------------------------------
  F1       | fetch_amplifier | fetch_b128_d4_bp1_s16_r1_cold_512k_nstr_n65536_p128_np512_l1_sn8  | 48           | augmented_module_library.csv#1941
  F2       | fetch_amplifier | fetch_b128_d4_bp2_s16_r1_cold_128k_nstr_n16384_p32_np512_l1_sn4   | 162          | augmented_module_library.csv#2020
  F3       | fetch_amplifier | fetch_b128_d4_bp2_s16_r1_cold_512k_nstr_n65536_p128_np512_l1_sn16 | 1            | augmented_module_library.csv#2047

## Metrics

  metric             | original       | perturb | perturbed      | fitted        | fit_vs_perturbed
  -------------------+----------------+---------+----------------+---------------+-----------------
  instructions:u     | 2443664.413434 | -2.98%  | 2370765.023562 | 543335.803788 | -77.08%         
  br_retired:u       | 152855.520488  | -2.48%  | 149071.238124  | 90707.106989  | -39.15%         
  br_mis_pred:u      | 12409.052518   | -7.05%  | 11534.666066   | 6387.301772   | -44.63%         
  l1i_cache:u        | 444629.252994  | -1.91%  | 436151.568825  | 152277.603840 | -65.09%         
  l1i_cache_refill:u | 4078.157151    | +1.81%  | 4152.060230    | 2.439555      | -99.94%         
  l1i_tlb:u          | 444629.252994  | -9.25%  | 403485.924831  | 152277.603840 | -62.26%         
  l1i_tlb_refill:u   | 1026.023179    | -4.03%  | 984.648482     | 0.001594      | -100.00%        
  l2i_cache:u        | 4078.154620    | +5.95%  | 4320.900308    | 2.438419      | -99.94%         
  l2i_cache_refill:u | 4078.061517    | -6.98%  | 3793.443546    | 1.913445      | -99.95%         
  l2i_tlb:u          | 1026.061404    | +9.93%  | 1127.947415    | 0.003099      | -100.00%        
  l2i_tlb_refill:u   | 9.544007       | +1.01%  | 9.640163       | 0.001103      | -99.99%         
  l1d_cache:u        | 85213.471537   | -1.83%  | 83658.139539   | 64769.255658  | -22.58%         
  l1d_cache_refill:u | 1464.664922    | -7.74%  | 1351.287788    | 1861.574173   | +37.76%         
  l1d_tlb:u          | 109985.877831  | +3.04%  | 113327.530175  | 66750.648238  | -41.10%         
  l1d_tlb_refill:u   | 257.730346     | +0.83%  | 259.861770     | 8.346764      | -96.79%         
  l2d_cache:u        | 300409.636370  | -9.86%  | 270787.532260  | 92159.704740  | -65.97%         
  l2d_cache_refill:u | 249611.290990  | -5.14%  | 236777.782186  | 1424.952541   | -99.40%         
  l2d_tlb:u          | 263.731391     | +9.47%  | 288.708643     | 8.349845      | -97.11%         
  l2d_tlb_refill:u   | 0.859728       | +9.78%  | 0.943819       | 0.000952      | -99.90%         
  ll_cache:u         | 1959.909597    | +4.28%  | 2043.801640    | 1422.761125   | -30.39%         
  ll_cache_miss:u    | 81.919723      | +1.42%  | 83.083480      | 10.308922     | -87.59%         
