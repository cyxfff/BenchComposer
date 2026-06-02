# Trial 026

## Summary

- elapsed_seconds: 14.535
- fit_feasible_continuous: False
- fit_feasible_integer: False
- integer_max_box_violation: 0.899995
- fit_vs_perturbed_max_abs_rel_error: 0.999995
- fit_vs_perturbed_rms_rel_error: 0.756834

## Random Source Templates

  template | module              | case                                                             | random_repeat | source                            | params_json
  ---------+---------------------+------------------------------------------------------------------+---------------+-----------------------------------+------------
  S1       | fetch_amplifier     | fetch_b128_d4_bp2_s16_r1_cold_128k_nstr_n16384_p32_np512_l4_sn1  | 57            | augmented_module_library.csv#2031 |            
  S2       | hot_region_loop     | hot_b64_bp3_r1_dtlb_128m_pstr_n32768_p32768_np1_l1_sp1           | 54            | augmented_module_library.csv#201  |            
  S3       | hot_region_loop     | hot_b64_bp3_r1_cold_512k_nstr_n65536_p128_np512_l2_sn1           | 49            | augmented_module_library.csv#158  |            
  S4       | branch_pressure     | bpress_b64_bp2_a512_r1_lin_n512_p1_np512                         | 55            | augmented_module_library.csv#7689 |            
  S5       | fetch_amplifier     | fetch_b64_d1_bp4_s16_r1_cold_1m_nstr_n131072_p256_np512_l1_sn4   | 40            | augmented_module_library.csv#600  |            
  S6       | cold_block_sequence | cold_b16000_d8_linear_cold_128k_nstr_n16384_p32_np512_l1_sn4     | 60            | augmented_module_library.csv#6745 |            
  S7       | fetch_amplifier     | fetch_b64_d1_bp4_s16_r1_cold_128k_rand_n16384_p32_np512_l3       | 62            | augmented_module_library.csv#568  |            
  S8       | fetch_amplifier     | fetch_b128_d4_bp2_s16_r1_cold_512k_nstr_n65536_p128_np512_l4_sn1 | 74            | augmented_module_library.csv#2056 |            

## Fitted Integer Templates

  template | module              | case                                                             | repeat_count | source                           
  ---------+---------------------+------------------------------------------------------------------+--------------+----------------------------------
  F1       | cold_block_sequence | cold_b4000_d1_linear_hot_16k_rand_n1024_p2_np512_l4              | 2            | augmented_module_library.csv#3064
  F2       | fetch_amplifier     | fetch_b128_d2_bp4_s16_r1_cold_1m_nstr_n131072_p256_np512_l4_sn16 | 675          | augmented_module_library.csv#1874

## Metrics

  metric             | original        | perturb | perturbed       | fitted         | fit_vs_perturbed
  -------------------+-----------------+---------+-----------------+----------------+-----------------
  instructions:u     | 18435025.282072 | -5.77%  | 17371781.017200 | 2483072.305185 | -85.71%         
  br_retired:u       | 1336740.212596  | +2.49%  | 1370058.722932  | 549857.402207  | -59.87%         
  br_mis_pred:u      | 130294.540032   | -2.55%  | 126974.597184   | 49271.216821   | -61.20%         
  l1i_cache:u        | 4825520.928263  | -5.58%  | 4556119.292250  | 951730.814863  | -79.11%         
  l1i_cache_refill:u | 32573.227108    | +2.96%  | 33537.196624    | 17765.110408   | -47.03%         
  l1i_tlb:u          | 4825520.928263  | +5.99%  | 5114708.431410  | 951730.814863  | -81.39%         
  l1i_tlb_refill:u   | 517.432787      | -0.85%  | 513.043712      | 142.858803     | -72.15%         
  l2i_cache:u        | 32573.206727    | -6.45%  | 30471.928407    | 17765.107538   | -41.70%         
  l2i_cache_refill:u | 32564.777109    | +2.99%  | 33540.058501    | 14330.029955   | -57.27%         
  l2i_tlb:u          | 518.062606      | -8.99%  | 471.510574      | 142.907930     | -69.69%         
  l2i_tlb_refill:u   | 1.217948        | -6.46%  | 1.139282        | 0.020208       | -98.23%         
  l1d_cache:u        | 181551.888513   | -2.09%  | 177762.353493   | 73670.344333   | -58.56%         
  l1d_cache_refill:u | 12731.278914    | +1.75%  | 12953.490198    | 4191.366810    | -67.64%         
  l1d_tlb:u          | 211005.376638   | +3.81%  | 219050.800710   | 96414.954567   | -55.99%         
  l1d_tlb_refill:u   | 4818.740831     | -8.14%  | 4426.676095     | 43.337398      | -99.02%         
  l2d_cache:u        | 61034.381450    | -6.98%  | 56772.425651    | 29550.035868   | -47.95%         
  l2d_cache_refill:u | 9961.618617     | -9.03%  | 9061.639875     | 14968.605930   | +65.19%         
  l2d_tlb:u          | 4852.916723     | +3.76%  | 5035.507476     | 57.539216      | -98.86%         
  l2d_tlb_refill:u   | 3466.242871     | +6.21%  | 3681.440179     | 0.017217       | -100.00%        
  ll_cache:u         | 9833.378041     | -0.39%  | 9795.052573     | 698.834529     | -92.87%         
  ll_cache_miss:u    | 6558.478690     | +4.49%  | 6853.102478     | 35.043520      | -99.49%         
