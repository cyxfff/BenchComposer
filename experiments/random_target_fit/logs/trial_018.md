# Trial 018

## Summary

- elapsed_seconds: 16.390
- fit_feasible_continuous: False
- fit_feasible_integer: False
- integer_max_box_violation: 0.854286
- fit_vs_perturbed_max_abs_rel_error: 4.845631
- fit_vs_perturbed_rms_rel_error: 1.210208

## Random Source Templates

  template | module              | case                                                             | random_repeat | source                            | params_json
  ---------+---------------------+------------------------------------------------------------------+---------------+-----------------------------------+------------
  S1       | fetch_amplifier     | fetch_b64_d4_bp1_s16_r1_cold_512k_nstr_n65536_p128_np512_l1_sn1  | 24            | augmented_module_library.csv#994  |            
  S2       | fetch_amplifier     | fetch_b64_d4_bp1_s16_r1_hot_4k_nstr_n512_p1_np512_l2_sn1         | 77            | augmented_module_library.csv#947  |            
  S3       | fetch_amplifier     | fetch_b64_d2_bp1_s16_r1_cold_512k_nstr_n65536_p128_np512_l2_sn1  | 62            | augmented_module_library.csv#683  |            
  S4       | fetch_amplifier     | fetch_b128_d4_bp2_s16_r1_cold_512k_nstr_n65536_p128_np512_l4_sn1 | 40            | augmented_module_library.csv#2056 |            
  S5       | cold_block_sequence | cold_b1000_d8_linear_hot_4k_rand_n512_p1_np512_l4                | 27            | augmented_module_library.csv#2529 |            
  S6       | hot_region_loop     | hot_b64_bp4_r1_hot_4k_nstr_n512_p1_np512_l2_sn1                  | 17            | augmented_module_library.csv#212  |            
  S7       | fetch_amplifier     | fetch_b64_d2_bp1_s16_r1_cold_512k_rand_n65536_p128_np512_l1      | 7             | augmented_module_library.csv#696  |            

## Fitted Integer Templates

  template | module              | case                                                             | repeat_count | source                           
  ---------+---------------------+------------------------------------------------------------------+--------------+----------------------------------
  F1       | fetch_amplifier     | fetch_b64_d4_bp1_s16_r1_cold_512k_nstr_n65536_p128_np512_l1_sn1  | 138          | augmented_module_library.csv#994 
  F2       | cold_block_sequence | cold_b1000_d2_linear_cold_128k_nstr_n16384_p32_np512_l3_sn8      | 2            | augmented_module_library.csv#2344
  F3       | fetch_amplifier     | fetch_b64_d2_bp1_s16_r1_cold_128k_nstr_n16384_p32_np512_l4_sn4   | 24           | augmented_module_library.csv#667 
  F4       | fetch_amplifier     | fetch_b64_d4_bp1_s16_r1_cold_1m_nstr_n131072_p256_np512_l1_sn1   | 174          | augmented_module_library.csv#1019
  F5       | fetch_amplifier     | fetch_b128_d4_bp1_s16_r1_cold_512k_nstr_n65536_p128_np512_l0_sn8 | 95           | augmented_module_library.csv#1937
  F6       | hot_region_loop     | hot_b64_bp2_r1_cold_128k_nstr_n16384_p32_np512_l3_sn1            | 23           | augmented_module_library.csv#32  

## Metrics

  metric             | original      | perturb | perturbed      | fitted        | fit_vs_perturbed
  -------------------+---------------+---------+----------------+---------------+-----------------
  instructions:u     | 961216.796040 | +6.58%  | 1024461.589509 | 758266.830737 | -25.98%         
  br_retired:u       | 88278.283673  | -5.30%  | 83600.485729   | 96581.665362  | +15.53%         
  br_mis_pred:u      | 8104.440674   | +7.02%  | 8673.320965    | 8859.697225   | +2.15%          
  l1i_cache:u        | 227476.741109 | -1.10%  | 224982.052958  | 219685.399651 | -2.35%          
  l1i_cache_refill:u | 2052.603430   | -5.10%  | 1947.869784    | 2386.988706   | +22.54%         
  l1i_tlb:u          | 227476.741109 | -3.48%  | 219561.518091  | 219685.399651 | +0.06%          
  l1i_tlb_refill:u   | 0.132863      | -2.48%  | 0.129574       | 0.193485      | +49.32%         
  l2i_cache:u        | 2052.601659   | +3.76%  | 2129.777463    | 2386.986033   | +12.08%         
  l2i_cache_refill:u | 0.149031      | +1.16%  | 0.150758       | 0.881276      | +484.56%        
  l2i_tlb:u          | 0.138838      | -8.56%  | 0.126953       | 0.199640      | +57.26%         
  l2i_tlb_refill:u   | 0.002793      | +1.52%  | 0.002835       | 0.007303      | +157.61%        
  l1d_cache:u        | 197752.097673 | +7.10%  | 211793.553445  | 93652.385135  | -55.78%         
  l1d_cache_refill:u | 1599.190679   | +7.22%  | 1714.730823    | 1769.717842   | +3.21%          
  l1d_tlb:u          | 200201.306958 | +6.47%  | 213157.159763  | 98515.603331  | -53.78%         
  l1d_tlb_refill:u   | 417.225500    | +9.68%  | 457.592196     | 42.859908     | -90.63%         
  l2d_cache:u        | 51139.762512  | +5.65%  | 54028.558225   | 54797.212872  | +1.42%          
  l2d_cache_refill:u | 1294.457917   | +9.67%  | 1419.594288    | 1435.432080   | +1.12%          
  l2d_tlb:u          | 418.143682    | -0.67%  | 415.348225     | 46.161395     | -88.89%         
  l2d_tlb_refill:u   | 0.166017      | +9.13%  | 0.181183       | 0.006092      | -96.64%         
  ll_cache:u         | 1285.928526   | +3.56%  | 1331.718673    | 1431.053562   | +7.46%          
  ll_cache_miss:u    | 17.354150     | -9.49%  | 15.706765      | 0.718022      | -95.43%         
