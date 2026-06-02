# Trial 043

## Summary

- elapsed_seconds: 15.271
- fit_feasible_continuous: False
- fit_feasible_integer: False
- integer_max_box_violation: 0.885128
- fit_vs_perturbed_max_abs_rel_error: 0.985128
- fit_vs_perturbed_rms_rel_error: 0.666283

## Random Source Templates

  template | module              | case                                                             | random_repeat | source                            | params_json
  ---------+---------------------+------------------------------------------------------------------+---------------+-----------------------------------+------------
  S1       | fetch_amplifier     | fetch_b128_d4_bp4_s16_r1_cold_128k_rand_n16384_p32_np512_l1      | 70            | augmented_module_library.csv#2141 |            
  S2       | fetch_amplifier     | fetch_b64_d4_bp1_s16_r1_hot_4k_nstr_n512_p1_np512_l0_sn1         | 21            | augmented_module_library.csv#945  |            
  S3       | hot_region_loop     | hot_b64_bp3_r1_cold_1m_rand_n131072_p256_np512_l2                | 40            | augmented_module_library.csv#197  |            
  S4       | cold_block_sequence | cold_b16000_d8_linear_cold_128k_nstr_n16384_p32_np512_l0_sn16    | 51            | augmented_module_library.csv#6743 |            
  S5       | fetch_amplifier     | fetch_b128_d2_bp2_s16_r1_cold_128k_nstr_n16384_p32_np512_l2_sn16 | 57            | augmented_module_library.csv#1711 |            
  S6       | fetch_amplifier     | fetch_b64_d4_bp4_s16_r1_cold_128k_nstr_n16384_p32_np512_l3_sn1   | 49            | augmented_module_library.csv#1187 |            
  S7       | fetch_amplifier     | fetch_b64_d1_bp1_s16_r1_cold_1m_nstr_n131072_p256_np512_l3_sn4   | 8             | augmented_module_library.csv#398  |            

## Fitted Integer Templates

  template | module              | case                                                             | repeat_count | source                           
  ---------+---------------------+------------------------------------------------------------------+--------------+----------------------------------
  F1       | cold_block_sequence | cold_b4000_d1_linear_cold_128k_rand_n16384_p32_np512_l1          | 3            | augmented_module_library.csv#3086
  F2       | fetch_amplifier     | fetch_b128_d2_bp4_s16_r1_cold_1m_nstr_n131072_p256_np512_l4_sn16 | 455          | augmented_module_library.csv#1874

## Metrics

  metric             | original        | perturb | perturbed       | fitted         | fit_vs_perturbed
  -------------------+-----------------+---------+-----------------+----------------+-----------------
  instructions:u     | 14694226.948343 | +8.85%  | 15994650.408134 | 1842694.527649 | -88.48%         
  br_retired:u       | 1131913.575276  | +7.67%  | 1218743.002814  | 390487.479791  | -67.96%         
  br_mis_pred:u      | 109230.505227   | -3.34%  | 105580.292684   | 39820.896956   | -62.28%         
  l1i_cache:u        | 3988403.879311  | -1.50%  | 3928725.203923  | 741913.972393  | -81.12%         
  l1i_cache_refill:u | 31602.053099    | -8.99%  | 28762.592399    | 24384.290226   | -15.22%         
  l1i_tlb:u          | 3988403.879311  | +7.85%  | 4301614.936178  | 741913.972393  | -82.75%         
  l1i_tlb_refill:u   | 502.154469      | -8.18%  | 461.078480      | 131.257929     | -71.53%         
  l2i_cache:u        | 31602.036877    | +0.43%  | 31737.024452    | 24384.270377   | -23.17%         
  l2i_cache_refill:u | 31594.443986    | +5.94%  | 33471.437598    | 22053.969932   | -34.11%         
  l2i_tlb:u          | 502.456605      | -7.89%  | 462.833347      | 131.495049     | -71.59%         
  l2i_tlb_refill:u   | 0.254172        | +0.85%  | 0.256342        | 0.045969       | -82.07%         
  l1d_cache:u        | 81913.909700    | +4.72%  | 85783.526058    | 75150.155955   | -12.40%         
  l1d_cache_refill:u | 23436.087860    | +4.95%  | 24595.943231    | 13785.153119   | -43.95%         
  l1d_tlb:u          | 90977.979780    | +1.04%  | 91926.850206    | 111532.868620  | +21.33%         
  l1d_tlb_refill:u   | 5554.045090     | +0.98%  | 5608.266909     | 83.407372      | -98.51%         
  l2d_cache:u        | 61879.632250    | -6.24%  | 58018.374155    | 63837.343100   | +10.03%         
  l2d_cache_refill:u | 6823.266860     | +8.27%  | 7387.370585     | 8673.543478    | +17.41%         
  l2d_tlb:u          | 5557.839110     | -9.09%  | 5052.894868     | 106.309074     | -97.90%         
  l2d_tlb_refill:u   | 0.142410        | -7.56%  | 0.131645        | 0.022684       | -82.77%         
  ll_cache:u         | 6821.126360     | +6.83%  | 7286.929752     | 1353.657845    | -81.42%         
  ll_cache_miss:u    | 527.208280      | -8.10%  | 484.501773      | 28.711720      | -94.07%         
