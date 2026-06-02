# Trial 013

## Summary

- elapsed_seconds: 12.751
- fit_feasible_continuous: False
- fit_feasible_integer: False
- integer_max_box_violation: 0.887702
- fit_vs_perturbed_max_abs_rel_error: 0.987702
- fit_vs_perturbed_rms_rel_error: 0.377465

## Random Source Templates

  template | module          | case                                                   | random_repeat | source                            | params_json
  ---------+-----------------+--------------------------------------------------------+---------------+-----------------------------------+------------
  S1       | branch_pressure | bpress_b64_bp2_a2048_r1_lin_n512_p1_np512              | 73            | augmented_module_library.csv#7691 |            
  S2       | hot_region_loop | hot_b64_bp4_r1_hot_4k_nstr_n512_p1_np512_l4_sn1        | 15            | augmented_module_library.csv#214  |            
  S3       | hot_region_loop | hot_b64_bp3_r1_cold_512k_nstr_n65536_p128_np512_l2_sn1 | 39            | augmented_module_library.csv#158  |            

## Fitted Integer Templates

  template | module          | case                                                            | repeat_count | source                           
  ---------+-----------------+-----------------------------------------------------------------+--------------+----------------------------------
  F1       | hot_region_loop | hot_b64_bp2_r1_hot_16k_nstr_n1024_p2_np512_l4_sn1               | 136          | augmented_module_library.csv#14  
  F2       | fetch_amplifier | fetch_b128_d4_bp1_s16_r1_cold_1m_nstr_n131072_p256_np512_l4_sn4 | 1            | augmented_module_library.csv#1977
  F3       | data_pressure   | dpress_a4096_r1_rand_n512_p1_np512                              | 28           | augmented_module_library.csv#7686
  F4       | hot_region_loop | hot_b64_bp4_r1_cold_128k_nstr_n16384_p32_np512_l3_sn4           | 3            | augmented_module_library.csv#243 

## Metrics

  metric             | original      | perturb | perturbed     | fitted        | fit_vs_perturbed
  -------------------+---------------+---------+---------------+---------------+-----------------
  instructions:u     | 295874.987630 | +7.97%  | 319459.762570 | 304822.216707 | -4.58%          
  br_retired:u       | 22524.267690  | +1.76%  | 22920.477155  | 20818.654099  | -9.17%          
  br_mis_pred:u      | 29.475570     | +2.76%  | 30.288961     | 30.697413     | +1.35%          
  l1i_cache:u        | 38481.367290  | -4.37%  | 36797.960597  | 40871.016816  | +11.07%         
  l1i_cache_refill:u | 0.754020      | -1.86%  | 0.739983      | 0.879419      | +18.84%         
  l1i_tlb:u          | 38481.367290  | -2.94%  | 37348.839489  | 40871.016816  | +9.43%          
  l1i_tlb_refill:u   | 0.055870      | -2.13%  | 0.054678      | 0.050044      | -8.47%          
  l2i_cache:u        | 0.753010      | +5.31%  | 0.793023      | 0.878419      | +10.77%         
  l2i_cache_refill:u | 0.722740      | +9.33%  | 0.790185      | 0.800253      | +1.27%          
  l2i_tlb:u          | 0.109690      | +7.00%  | 0.117368      | 0.078836      | -32.83%         
  l2i_tlb_refill:u   | 0.044520      | +2.51%  | 0.045640      | 0.015644      | -65.72%         
  l1d_cache:u        | 161116.523520 | +9.65%  | 176665.402332 | 154351.236043 | -12.63%         
  l1d_cache_refill:u | 185.578070    | +6.24%  | 197.157173    | 181.950710    | -7.71%          
  l1d_tlb:u          | 161276.842260 | +1.61%  | 163865.967418 | 154583.392367 | -5.66%          
  l1d_tlb_refill:u   | 14.870050     | -9.88%  | 13.401280     | 7.341077      | -45.22%         
  l2d_cache:u        | 1895.649110   | -7.54%  | 1752.671459   | 1902.937732   | +8.57%          
  l2d_cache_refill:u | 241.857050    | +1.00%  | 244.265935    | 281.248766    | +15.14%         
  l2d_tlb:u          | 16.122510     | -8.61%  | 14.734465     | 7.375423      | -49.94%         
  l2d_tlb_refill:u   | 2.545150      | +8.16%  | 2.752755      | 0.033852      | -98.77%         
  ll_cache:u         | 185.410930    | -3.19%  | 179.500435    | 258.254514    | +43.87%         
  ll_cache_miss:u    | 18.655990     | -6.06%  | 17.526134     | 2.981462      | -82.99%         
