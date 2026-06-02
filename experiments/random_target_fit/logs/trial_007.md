# Trial 007

## Summary

- elapsed_seconds: 7.237
- fit_feasible_continuous: False
- fit_feasible_integer: False
- integer_max_box_violation: 0.899066
- fit_vs_perturbed_max_abs_rel_error: 0.999066
- fit_vs_perturbed_rms_rel_error: 0.461752

## Random Source Templates

  template | module              | case                                                             | random_repeat | source                            | params_json
  ---------+---------------------+------------------------------------------------------------------+---------------+-----------------------------------+------------
  S1       | hot_region_loop     | hot_b64_bp4_r1_cold_128k_nstr_n16384_p32_np512_l1_sn1            | 59            | augmented_module_library.csv#234  |            
  S2       | cold_block_sequence | cold_b1000_d1_linear_cold_128k_rand_n16384_p32_np512_l3          | 69            | augmented_module_library.csv#2248 |            
  S3       | fetch_amplifier     | fetch_b64_d1_bp1_s16_r1_cold_512k_nstr_n65536_p128_np512_l1_sn4  | 57            | augmented_module_library.csv#365  |            
  S4       | hot_region_loop     | hot_b64_bp2_r1_hot_4k_nstr_n512_p1_np512_l4_sn1                  | 28            | augmented_module_library.csv#4    |            
  S5       | fetch_amplifier     | fetch_b64_d1_bp2_s16_r1_cold_512k_nstr_n65536_p128_np512_l1_sn16 | 36            | augmented_module_library.csv#472  |            
  S6       | fetch_amplifier     | fetch_b64_d2_bp4_s16_r1_cold_1m_nstr_n131072_p256_np512_l1_sn8   | 32            | augmented_module_library.csv#916  |            
  S7       | hot_region_loop     | hot_b64_bp2_r1_cold_1m_nstr_n131072_p256_np512_l1_sn1            | 30            | augmented_module_library.csv#74   |            
  S8       | hot_region_loop     | hot_b64_bp2_r1_cold_512k_nstr_n65536_p128_np512_l3_sn1           | 67            | augmented_module_library.csv#57   |            

## Fitted Integer Templates

  template | module              | case                                                             | repeat_count | source                           
  ---------+---------------------+------------------------------------------------------------------+--------------+----------------------------------
  F1       | cold_block_sequence | cold_b1000_d1_linear_cold_128k_rand_n16384_p32_np512_l2          | 19           | augmented_module_library.csv#2247
  F2       | fetch_amplifier     | fetch_b128_d4_bp1_s16_r1_cold_512k_nstr_n65536_p128_np512_l4_sn1 | 131          | augmented_module_library.csv#1951
  F3       | fetch_amplifier     | fetch_b64_d4_bp1_s16_r1_cold_128k_nstr_n16384_p32_np512_l4_sn16  | 235          | augmented_module_library.csv#984 
  F4       | fetch_amplifier     | fetch_b128_d1_bp1_s16_r1_hot_16k_rand_n1024_p2_np512_l3          | 257          | augmented_module_library.csv#1278
  F5       | fetch_amplifier     | fetch_b128_d2_bp1_s16_r1_cold_128k_nstr_n16384_p32_np512_l4_sn4  | 201          | augmented_module_library.csv#1612

## Metrics

  metric             | original       | perturb | perturbed      | fitted         | fit_vs_perturbed
  -------------------+----------------+---------+----------------+----------------+-----------------
  instructions:u     | 2516352.347646 | -1.91%  | 2468270.095992 | 2957244.016834 | +19.81%         
  br_retired:u       | 281223.850995  | +7.76%  | 303058.646496  | 354570.168129  | +17.00%         
  br_mis_pred:u      | 75274.536784   | +6.27%  | 79995.418937   | 70277.054276   | -12.15%         
  l1i_cache:u        | 1312048.500173 | +2.01%  | 1338373.382702 | 1204623.031314 | -9.99%          
  l1i_cache_refill:u | 1149.071977    | -7.41%  | 1063.962463    | 1086.833236    | +2.15%          
  l1i_tlb:u          | 1312048.500173 | +7.06%  | 1404672.230785 | 1204623.031314 | -14.24%         
  l1i_tlb_refill:u   | 0.296031       | -1.05%  | 0.292914       | 0.114719       | -60.84%         
  l2i_cache:u        | 1149.071108    | -8.91%  | 1046.675172    | 1086.831895    | +3.84%          
  l2i_cache_refill:u | 186.160055     | -6.04%  | 174.919992     | 0.268480       | -99.85%         
  l2i_tlb:u          | 0.306112       | -2.41%  | 0.298741       | 0.182545       | -38.90%         
  l2i_tlb_refill:u   | 0.010256       | -2.67%  | 0.009982       | 0.001447       | -85.51%         
  l1d_cache:u        | 683213.303319  | +4.23%  | 712100.964979  | 759129.524265  | +6.60%          
  l1d_cache_refill:u | 118955.702994  | +7.14%  | 127448.114203  | 92015.202883   | -27.80%         
  l1d_tlb:u          | 877444.503588  | +3.72%  | 910116.321873  | 914536.307080  | +0.49%          
  l1d_tlb_refill:u   | 3366.546540    | -3.94%  | 3233.950239    | 3871.538939    | +19.72%         
  l2d_cache:u        | 634043.487889  | -8.78%  | 578371.019660  | 522310.310393  | -9.69%          
  l2d_cache_refill:u | 3984.763278    | +3.34%  | 4118.011660    | 4004.494709    | -2.76%          
  l2d_tlb:u          | 3675.327604    | +7.50%  | 3950.922634    | 4009.245338    | +1.48%          
  l2d_tlb_refill:u   | 0.313894       | +2.13%  | 0.320573       | 0.002609       | -99.19%         
  ll_cache:u         | 3942.565632    | -5.15%  | 3739.621417    | 3695.462830    | -1.18%          
  ll_cache_miss:u    | 404.440450     | +4.07%  | 420.901100     | 0.393035       | -99.91%         
