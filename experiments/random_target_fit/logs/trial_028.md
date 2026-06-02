# Trial 028

## Summary

- elapsed_seconds: 14.684
- fit_feasible_continuous: False
- fit_feasible_integer: False
- integer_max_box_violation: 0.899953
- fit_vs_perturbed_max_abs_rel_error: 0.999953
- fit_vs_perturbed_rms_rel_error: 0.730792

## Random Source Templates

  template | module              | case                                                            | random_repeat | source                            | params_json
  ---------+---------------------+-----------------------------------------------------------------+---------------+-----------------------------------+------------
  S1       | fetch_amplifier     | fetch_b128_d2_bp4_s16_r1_cold_128k_nstr_n16384_p32_np512_l3_sn4 | 16            | augmented_module_library.csv#1818 |            
  S2       | fetch_amplifier     | fetch_b64_d1_bp1_s16_r1_cold_128k_nstr_n16384_p32_np512_l1_sn1  | 40            | augmented_module_library.csv#339  |            
  S3       | hot_region_loop     | hot_b64_bp4_r1_cold_128k_nstr_n16384_p32_np512_l4_sn1           | 27            | augmented_module_library.csv#246  |            
  S4       | cold_block_sequence | cold_b16000_d8_linear_cold_128k_nstr_n16384_p32_np512_l1_sn4    | 18            | augmented_module_library.csv#6745 |            

## Fitted Integer Templates

  template | module              | case                                                             | repeat_count | source                           
  ---------+---------------------+------------------------------------------------------------------+--------------+----------------------------------
  F1       | cold_block_sequence | cold_b1000_d2_linear_cold_512k_nstr_n65536_p128_np512_l0_sn16    | 14           | augmented_module_library.csv#2358
  F2       | fetch_amplifier     | fetch_b128_d2_bp4_s16_r1_cold_1m_nstr_n131072_p256_np512_l4_sn16 | 460          | augmented_module_library.csv#1874

## Metrics

  metric             | original       | perturb | perturbed      | fitted         | fit_vs_perturbed
  -------------------+----------------+---------+----------------+----------------+-----------------
  instructions:u     | 5453482.558858 | -4.78%  | 5193010.181597 | 1824486.659890 | -64.87%         
  br_retired:u       | 390646.972125  | -8.97%  | 355608.116356  | 386447.510878  | +8.67%          
  br_mis_pred:u      | 39424.959561   | +3.19%  | 40682.541301   | 35065.470876   | -13.81%         
  l1i_cache:u        | 1440524.176691 | +9.41%  | 1576117.103380 | 699333.958869  | -55.63%         
  l1i_cache_refill:u | 32572.548893   | +8.70%  | 35405.878106   | 18659.375574   | -47.30%         
  l1i_tlb:u          | 1440524.176691 | -3.79%  | 1385871.289883 | 699333.958869  | -49.54%         
  l1i_tlb_refill:u   | 517.379934     | +9.92%  | 568.719161     | 0.037526       | -99.99%         
  l2i_cache:u        | 32572.530543   | -5.06%  | 30922.988534   | 18659.364529   | -39.66%         
  l2i_cache_refill:u | 32564.135092   | +9.41%  | 35627.486913   | 29.590805      | -99.92%         
  l2i_tlb:u          | 517.952919     | -7.72%  | 477.950616     | 0.047030       | -99.99%         
  l2i_tlb_refill:u   | 1.172365       | +2.20%  | 1.198196       | 0.012829       | -98.93%         
  l1d_cache:u        | 35383.323440   | -9.22%  | 32121.785511   | 35175.461144   | +9.51%          
  l1d_cache_refill:u | 1651.446030    | +6.23%  | 1754.349386    | 0.081657       | -100.00%        
  l1d_tlb:u          | 43136.496330   | -6.24%  | 40442.653790   | 46026.543590   | +13.81%         
  l1d_tlb_refill:u   | 83.398830      | +0.22%  | 83.584907      | 0.033728       | -99.96%         
  l2d_cache:u        | 10890.398040   | +4.23%  | 11351.170759   | 15216.635897   | +34.05%         
  l2d_cache_refill:u | 11.994070      | +3.73%  | 12.441312      | 0.728402       | -94.15%         
  l2d_tlb:u          | 83.420120      | -8.32%  | 76.480995      | 0.679882       | -99.11%         
  l2d_tlb_refill:u   | 0.008830       | -3.42%  | 0.008528       | 0.007101       | -16.74%         
  ll_cache:u         | 11.502100      | -3.64%  | 11.083873      | 0.154043       | -98.61%         
  ll_cache_miss:u    | 0.996940       | +5.17%  | 1.048515       | 0.085799       | -91.82%         
