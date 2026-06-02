# Trial 003

## Summary

- elapsed_seconds: 14.977
- fit_feasible_continuous: False
- fit_feasible_integer: False
- integer_max_box_violation: 0.900000
- fit_vs_perturbed_max_abs_rel_error: 1.000000
- fit_vs_perturbed_rms_rel_error: 0.952741

## Random Source Templates

  template | module              | case                                                             | random_repeat | source                            | params_json
  ---------+---------------------+------------------------------------------------------------------+---------------+-----------------------------------+------------
  S1       | hot_region_loop     | hot_b64_bp4_r1_hot_4k_nstr_n512_p1_np512_l4_sn1                  | 23            | augmented_module_library.csv#214  |            
  S2       | itlb                | itlb_f512_l1_r1_cold_512k_nstr_n65536_p128_np512_l0_sn4          | 15            | augmented_module_library.csv#6871 |            
  S3       | fetch_amplifier     | fetch_b64_d1_bp2_s16_r1_cold_512k_nstr_n65536_p128_np512_l1_sn16 | 27            | augmented_module_library.csv#472  |            
  S4       | fetch_amplifier     | fetch_b64_d2_bp4_s16_r1_cold_1m_nstr_n131072_p256_np512_l3_sn1   | 27            | augmented_module_library.csv#922  |            
  S5       | cold_block_sequence | cold_b5500_d8_linear_cold_512k_nstr_n65536_p128_np512_l0_sn4     | 26            | augmented_module_library.csv#3826 |            
  S6       | fetch_amplifier     | fetch_b128_d1_bp1_s16_r1_hot_4k_rand_n512_p1_np512_l2            | 6             | augmented_module_library.csv#1267 |            

## Fitted Integer Templates

  template | module          | case                                                             | repeat_count | source                           
  ---------+-----------------+------------------------------------------------------------------+--------------+----------------------------------
  F1       | fetch_amplifier | fetch_b128_d2_bp4_s16_r1_cold_1m_nstr_n131072_p256_np512_l4_sn16 | 100          | augmented_module_library.csv#1874

## Metrics

  metric             | original       | perturb | perturbed      | fitted        | fit_vs_perturbed
  -------------------+----------------+---------+----------------+---------------+-----------------
  instructions:u     | 2755487.203580 | +2.52%  | 2824836.066348 | 331107.541962 | -88.28%         
  br_retired:u       | 215731.264527  | +5.06%  | 226648.323356  | 77901.471493  | -65.63%         
  br_mis_pred:u      | 21096.288750   | -1.09%  | 20865.613125   | 6113.157934   | -70.70%         
  l1i_cache:u        | 696654.663343  | -1.69%  | 684891.180414  | 123220.221399 | -82.01%         
  l1i_cache_refill:u | 11749.842266   | -8.42%  | 10760.120017   | 4.789476      | -99.96%         
  l1i_tlb:u          | 696654.663343  | +7.14%  | 746399.511919  | 123220.221399 | -83.49%         
  l1i_tlb_refill:u   | 688.096010     | -9.55%  | 622.416286     | 0.000840      | -100.00%        
  l2i_cache:u        | 11749.835155   | +6.88%  | 12558.418945   | 4.789476      | -99.96%         
  l2i_cache_refill:u | 9494.751734    | +7.79%  | 10234.854203   | 4.769976      | -99.95%         
  l2i_tlb:u          | 688.355384     | -1.99%  | 674.675376     | 0.001665      | -100.00%        
  l2i_tlb_refill:u   | 0.073173       | +9.53%  | 0.080150       | 0.000600      | -99.25%         
  l1d_cache:u        | 33235.126825   | +8.15%  | 35944.348374   | 0.000000      | -100.00%        
  l1d_cache_refill:u | 607.827242     | +0.09%  | 608.358520     | 0.000000      | -100.00%        
  l1d_tlb:u          | 41035.312587   | -2.24%  | 40114.964849   | 0.000000      | -100.00%        
  l1d_tlb_refill:u   | 74.337835      | +7.49%  | 79.904191      | 0.000000      | -100.00%        
  l2d_cache:u        | 29567.412250   | -5.92%  | 27815.839601   | 0.000000      | -100.00%        
  l2d_cache_refill:u | 19682.236123   | -7.52%  | 18202.913485   | 0.000000      | -100.00%        
  l2d_tlb:u          | 74.817161      | +4.42%  | 78.123502      | 0.000000      | -100.00%        
  l2d_tlb_refill:u   | 0.073834       | -1.46%  | 0.072755       | 0.000000      | -100.00%        
  ll_cache:u         | 1339.561976    | -5.04%  | 1272.073321    | 0.000000      | -100.00%        
  ll_cache_miss:u    | 243.682608     | -6.22%  | 228.534324     | 0.000000      | -100.00%        
