# Trial 008

## Summary

- elapsed_seconds: 3.886
- fit_feasible_continuous: False
- fit_feasible_integer: False
- integer_max_box_violation: 0.734818
- fit_vs_perturbed_max_abs_rel_error: 4.896939
- fit_vs_perturbed_rms_rel_error: 2.143407

## Random Source Templates

  template | module          | case                                                             | random_repeat | source                            | params_json
  ---------+-----------------+------------------------------------------------------------------+---------------+-----------------------------------+------------
  S1       | fetch_amplifier | fetch_b128_d2_bp4_s16_r1_cold_128k_nstr_n16384_p32_np512_l2_sn16 | 42            | augmented_module_library.csv#1816 |            
  S2       | fetch_amplifier | fetch_b64_d2_bp1_s16_r1_cold_512k_rand_n65536_p128_np512_l1      | 52            | augmented_module_library.csv#696  |            

## Fitted Integer Templates

  template | module          | case                                                             | repeat_count | source                           
  ---------+-----------------+------------------------------------------------------------------+--------------+----------------------------------
  F1       | fetch_amplifier | fetch_b128_d1_bp4_s16_r1_cold_512k_rand_n65536_p128_np512_l1     | 17           | augmented_module_library.csv#1536
  F2       | hot_region_loop | hot_b64_bp2_r1_cold_128k_nstr_n16384_p32_np512_l2_sn16           | 34           | augmented_module_library.csv#31  
  F3       | fetch_amplifier | fetch_b128_d2_bp4_s16_r1_cold_1m_nstr_n131072_p256_np512_l4_sn16 | 21           | augmented_module_library.csv#1874
  F4       | fetch_amplifier | fetch_b64_d4_bp2_s16_r1_cold_512k_nstr_n65536_p128_np512_l3_sn16 | 3            | augmented_module_library.csv#1110
  F5       | fetch_amplifier | fetch_b128_d2_bp4_s16_r1_cold_128k_nstr_n16384_p32_np512_l4_sn8  | 12           | augmented_module_library.csv#1823
  F6       | hot_region_loop | hot_b64_bp4_r1_cold_512k_rand_n65536_p128_np512_l3               | 7            | augmented_module_library.csv#278 

## Metrics

  metric             | original      | perturb | perturbed     | fitted        | fit_vs_perturbed
  -------------------+---------------+---------+---------------+---------------+-----------------
  instructions:u     | 205639.024418 | +5.86%  | 217690.845372 | 225289.301844 | +3.49%          
  br_retired:u       | 43274.982385  | +6.28%  | 45994.436840  | 48550.229058  | +5.56%          
  br_mis_pred:u      | 4165.685764   | -6.81%  | 3882.013448   | 4199.950399   | +8.19%          
  l1i_cache:u        | 81651.215298  | +6.16%  | 86682.558503  | 77628.019958  | -10.45%         
  l1i_cache_refill:u | 0.028640      | +5.61%  | 0.030247      | 0.128800      | +325.83%        
  l1i_tlb:u          | 81651.215298  | -7.61%  | 75437.935601  | 77628.019958  | +2.90%          
  l1i_tlb_refill:u   | 0.001048      | -4.04%  | 0.001006      | 0.003711      | +269.04%        
  l2i_cache:u        | 0.028629      | -4.65%  | 0.027298      | 0.128802      | +371.84%        
  l2i_cache_refill:u | 0.018775      | -0.22%  | 0.018734      | 0.103851      | +454.34%        
  l2i_tlb:u          | 0.001904      | +1.40%  | 0.001930      | 0.011382      | +489.69%        
  l2i_tlb_refill:u   | 0.000419      | +4.88%  | 0.000439      | 0.002346      | +433.93%        
  l1d_cache:u        | 37914.209300  | -0.09%  | 37881.756829  | 31229.374223  | -17.56%         
  l1d_cache_refill:u | 7189.260284   | +8.21%  | 7779.510230   | 7795.878953   | +0.21%          
  l1d_tlb:u          | 43017.425194  | +9.77%  | 47220.971350  | 41401.269763  | -12.32%         
  l1d_tlb_refill:u   | 3013.960024   | -5.82%  | 2838.408837   | 2961.535985   | +4.34%          
  l2d_cache:u        | 40043.452488  | -9.18%  | 36369.434649  | 40321.344425  | +10.87%         
  l2d_cache_refill:u | 1295.691598   | +9.34%  | 1416.650707   | 1436.517795   | +1.40%          
  l2d_tlb:u          | 3026.247727   | +2.98%  | 3116.358181   | 2980.963120   | -4.34%          
  l2d_tlb_refill:u   | 0.020287      | +2.96%  | 0.020888      | 0.005209      | -75.06%         
  ll_cache:u         | 1294.770986   | +9.25%  | 1414.548023   | 1435.591846   | +1.49%          
  ll_cache_miss:u    | 60.998980     | -5.34%  | 57.743728     | 9.538200      | -83.48%         
