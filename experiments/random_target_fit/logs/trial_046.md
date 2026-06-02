# Trial 046

## Summary

- elapsed_seconds: 15.316
- fit_feasible_continuous: False
- fit_feasible_integer: False
- integer_max_box_violation: 0.900000
- fit_vs_perturbed_max_abs_rel_error: 1.000000
- fit_vs_perturbed_rms_rel_error: 0.927813

## Random Source Templates

  template | module              | case                                                             | random_repeat | source                            | params_json
  ---------+---------------------+------------------------------------------------------------------+---------------+-----------------------------------+------------
  S1       | fetch_amplifier     | fetch_b64_d1_bp4_s16_r1_cold_512k_nstr_n65536_p128_np512_l3_sn1  | 9             | augmented_module_library.csv#582  |            
  S2       | fetch_amplifier     | fetch_b64_d2_bp4_s16_r1_cold_128k_nstr_n16384_p32_np512_l1_sn16  | 34            | augmented_module_library.csv#867  |            
  S3       | fetch_amplifier     | fetch_b64_d2_bp4_s16_r1_cold_128k_nstr_n16384_p32_np512_l4_sn8   | 22            | augmented_module_library.csv#878  |            
  S4       | fetch_pressure      | fpress_b128_d1_bp2_s16_a512_r1_lin_n512_p1_np512                 | 61            | augmented_module_library.csv#7697 |            
  S5       | fetch_amplifier     | fetch_b128_d2_bp4_s16_r1_cold_128k_nstr_n16384_p32_np512_l2_sn16 | 27            | augmented_module_library.csv#1816 |            
  S6       | cold_block_sequence | cold_b16000_d8_linear_cold_128k_nstr_n16384_p32_np512_l1_sn4     | 40            | augmented_module_library.csv#6745 |            
  S7       | fetch_amplifier     | fetch_b128_d2_bp1_s16_r1_cold_512k_nstr_n65536_p128_np512_l3_sn1 | 67            | augmented_module_library.csv#1632 |            

## Fitted Integer Templates

  template | module          | case                                                             | repeat_count | source                           
  ---------+-----------------+------------------------------------------------------------------+--------------+----------------------------------
  F1       | fetch_amplifier | fetch_b128_d2_bp4_s16_r1_cold_1m_nstr_n131072_p256_np512_l4_sn16 | 760          | augmented_module_library.csv#1874

## Metrics

  metric             | original        | perturb | perturbed       | fitted         | fit_vs_perturbed
  -------------------+-----------------+---------+-----------------+----------------+-----------------
  instructions:u     | 12408220.680895 | -0.13%  | 12392224.770276 | 2516417.318913 | -79.69%         
  br_retired:u       | 913993.978078   | +1.97%  | 932027.890604   | 592051.183344  | -36.48%         
  br_mis_pred:u      | 95759.122277    | +2.08%  | 97751.523732    | 46460.000300   | -52.47%         
  l1i_cache:u        | 3333910.725999  | +0.70%  | 3357376.417873  | 936473.682632  | -72.11%         
  l1i_cache_refill:u | 32573.347063    | -9.55%  | 29462.777821    | 36.400018      | -99.88%         
  l1i_tlb:u          | 3333910.725999  | +1.30%  | 3377167.677873  | 936473.682632  | -72.27%         
  l1i_tlb_refill:u   | 517.431072      | +9.69%  | 567.545507      | 0.000840       | -100.00%        
  l2i_cache:u        | 32573.327661    | -6.98%  | 30298.546522    | 36.400018      | -99.88%         
  l2i_cache_refill:u | 32564.909817    | +2.83%  | 33487.196330    | 36.251819      | -99.89%         
  l2i_tlb:u          | 518.035033      | -0.99%  | 512.912566      | 0.001665       | -100.00%        
  l2i_tlb_refill:u   | 1.185014        | -7.81%  | 1.092485        | 0.000600       | -99.95%         
  l1d_cache:u        | 159708.215406   | -3.00%  | 154909.749636   | 0.000000       | -100.00%        
  l1d_cache_refill:u | 5248.293177     | -8.80%  | 4786.576106     | 0.000000       | -100.00%        
  l1d_tlb:u          | 187691.769308   | +7.02%  | 200874.061624   | 0.000000       | -100.00%        
  l1d_tlb_refill:u   | 489.010671      | +9.86%  | 537.205400      | 0.000000       | -100.00%        
  l2d_cache:u        | 43094.584191    | -0.40%  | 42923.237690    | 0.000000       | -100.00%        
  l2d_cache_refill:u | 1062.159987     | +7.47%  | 1141.466827     | 0.000000       | -100.00%        
  l2d_tlb:u          | 494.594654      | -9.48%  | 447.701569      | 0.000000       | -100.00%        
  l2d_tlb_refill:u   | 0.346880        | +5.27%  | 0.365168        | 0.000000       | -100.00%        
  ll_cache:u         | 1009.821267     | +1.60%  | 1025.969308     | 0.000000       | -100.00%        
  ll_cache_miss:u    | 12.389764       | +5.04%  | 13.014243       | 0.000000       | -100.00%        
