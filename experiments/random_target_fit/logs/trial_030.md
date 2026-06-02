# Trial 030

## Summary

- elapsed_seconds: 14.432
- fit_feasible_continuous: False
- fit_feasible_integer: False
- integer_max_box_violation: 0.890703
- fit_vs_perturbed_max_abs_rel_error: 0.990703
- fit_vs_perturbed_rms_rel_error: 0.581295

## Random Source Templates

  template | module              | case                                                             | random_repeat | source                            | params_json
  ---------+---------------------+------------------------------------------------------------------+---------------+-----------------------------------+------------
  S1       | cold_block_sequence | cold_b1000_d1_linear_cold_128k_rand_n16384_p32_np512_l3          | 5             | augmented_module_library.csv#2248 |            
  S2       | hot_region_loop     | hot_b64_bp2_r1_hot_4k_nstr_n512_p1_np512_l3_sn1                  | 69            | augmented_module_library.csv#3    |            
  S3       | fetch_amplifier     | fetch_b64_d4_bp4_s16_r1_cold_512k_nstr_n65536_p128_np512_l1_sn16 | 52            | augmented_module_library.csv#1207 |            

## Fitted Integer Templates

  template | module              | case                                                            | repeat_count | source                           
  ---------+---------------------+-----------------------------------------------------------------+--------------+----------------------------------
  F1       | fetch_amplifier     | fetch_b64_d1_bp2_s16_r1_cold_128k_nstr_n16384_p32_np512_l2_sn16 | 50           | augmented_module_library.csv#451 
  F2       | cold_block_sequence | cold_b1000_d2_linear_cold_128k_rand_n16384_p32_np512_l4         | 1            | augmented_module_library.csv#2354
  F3       | hot_region_loop     | hot_b64_bp2_r1_hot_16k_nstr_n1024_p2_np512_l1_sn1               | 12           | augmented_module_library.csv#11  
  F4       | fetch_amplifier     | fetch_b128_d2_bp4_s16_r1_cold_128k_nstr_n16384_p32_np512_l4_sn4 | 81           | augmented_module_library.csv#1822
  F5       | hot_region_loop     | hot_b64_bp2_r1_cold_1m_nstr_n131072_p256_np512_l1_sn1           | 53           | augmented_module_library.csv#74  

## Metrics

  metric             | original      | perturb | perturbed     | fitted        | fit_vs_perturbed
  -------------------+---------------+---------+---------------+---------------+-----------------
  instructions:u     | 306183.654489 | +9.42%  | 335021.104260 | 463258.196018 | +38.28%         
  br_retired:u       | 43730.693625  | +4.48%  | 45691.183631  | 90891.990244  | +98.93%         
  br_mis_pred:u      | 5742.442480   | -9.83%  | 5177.931597   | 8540.298986   | +64.94%         
  l1i_cache:u        | 117018.039630 | +4.66%  | 122469.892108 | 164230.893814 | +34.10%         
  l1i_cache_refill:u | 1149.029197   | -6.22%  | 1077.615334   | 1180.674737   | +9.56%          
  l1i_tlb:u          | 117018.039630 | -8.71%  | 106822.053555 | 164230.893814 | +53.74%         
  l1i_tlb_refill:u   | 0.293781      | +3.43%  | 0.303870      | 0.222400      | -26.81%         
  l2i_cache:u        | 1149.028288   | -6.35%  | 1076.062975   | 1180.674562   | +9.72%          
  l2i_cache_refill:u | 186.120425    | -2.10%  | 182.204666    | 1.693980      | -99.07%         
  l2i_tlb:u          | 0.300132      | -4.80%  | 0.285734      | 0.228597      | -20.00%         
  l2i_tlb_refill:u   | 0.009156      | +8.36%  | 0.009922      | 0.001580      | -84.08%         
  l1d_cache:u        | 67172.361157  | -6.81%  | 62594.699476  | 104909.304721 | +67.60%         
  l1d_cache_refill:u | 9269.034502   | -4.58%  | 8844.611163   | 13226.660826  | +49.54%         
  l1d_tlb:u          | 80541.487078  | -8.54%  | 73662.724835  | 116945.843731 | +58.76%         
  l1d_tlb_refill:u   | 347.106754    | -2.48%  | 338.495440    | 567.518338    | +67.66%         
  l2d_cache:u        | 59332.574931  | -7.89%  | 54652.306254  | 70600.634838  | +29.18%         
  l2d_cache_refill:u | 1244.503532   | +6.52%  | 1325.687725   | 1180.018757   | -10.99%         
  l2d_tlb:u          | 369.739366    | +7.59%  | 397.801159    | 576.137224    | +44.83%         
  l2d_tlb_refill:u   | 0.015975      | +4.94%  | 0.016765      | 0.004045      | -75.87%         
  ll_cache:u         | 1240.943055   | -6.10%  | 1165.214089   | 1178.517828   | +1.14%          
  ll_cache_miss:u    | 19.587518     | +9.74%  | 21.495174     | 0.592135      | -97.25%         
