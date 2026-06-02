# Trial 049

## Summary

- elapsed_seconds: 10.155
- fit_feasible_continuous: False
- fit_feasible_integer: False
- integer_max_box_violation: 0.820915
- fit_vs_perturbed_max_abs_rel_error: 2.074002
- fit_vs_perturbed_rms_rel_error: 0.627660

## Random Source Templates

  template | module              | case                                                             | random_repeat | source                            | params_json
  ---------+---------------------+------------------------------------------------------------------+---------------+-----------------------------------+------------
  S1       | fetch_amplifier     | fetch_b128_d2_bp1_s16_r1_cold_1m_nstr_n131072_p256_np512_l2_sn1  | 4             | augmented_module_library.csv#1653 |            
  S2       | cold_block_sequence | cold_b1000_d8_linear_cold_512k_nstr_n65536_p128_np512_l0_sn1     | 51            | augmented_module_library.csv#2565 |            
  S3       | fetch_amplifier     | fetch_b128_d4_bp1_s16_r1_cold_128k_nstr_n16384_p32_np512_l4_sn1  | 16            | augmented_module_library.csv#1926 |            
  S4       | fetch_amplifier     | fetch_b128_d2_bp4_s16_r1_cold_128k_nstr_n16384_p32_np512_l2_sn16 | 30            | augmented_module_library.csv#1816 |            
  S5       | fetch_amplifier     | fetch_b64_d1_bp4_s16_r1_cold_1m_rand_n131072_p256_np512_l1       | 43            | augmented_module_library.csv#616  |            
  S6       | fetch_amplifier     | fetch_b128_d2_bp2_s16_r1_cold_128k_nstr_n16384_p32_np512_l3_sn16 | 72            | augmented_module_library.csv#1715 |            
  S7       | data_pressure       | dpress_a16384_r1_rand_n512_p1_np512                              | 26            | augmented_module_library.csv#7688 |            
  S8       | hot_region_loop     | hot_b64_bp3_r1_cold_1m_nstr_n131072_p256_np512_l1_sn8            | 47            | augmented_module_library.csv#181  |            

## Fitted Integer Templates

  template | module              | case                                                             | repeat_count | source                           
  ---------+---------------------+------------------------------------------------------------------+--------------+----------------------------------
  F1       | fetch_amplifier     | fetch_b64_d1_bp2_s16_r1_cold_128k_nstr_n16384_p32_np512_l2_sn16  | 258          | augmented_module_library.csv#451 
  F2       | hot_region_loop     | hot_b64_bp2_r1_cold_128k_rand_n16384_p32_np512_l1                | 384          | augmented_module_library.csv#41  
  F3       | data_pressure       | dpress_a16384_r1_rand_n512_p1_np512                              | 16           | augmented_module_library.csv#7688
  F4       | cold_block_sequence | cold_b1000_d2_linear_hot_4k_rand_n512_p1_np512_l4                | 1            | augmented_module_library.csv#2319
  F5       | fetch_amplifier     | fetch_b128_d2_bp2_s16_r1_cold_128k_nstr_n16384_p32_np512_l2_sn16 | 16           | augmented_module_library.csv#1711
  F6       | hot_region_loop     | hot_b64_bp2_r1_hot_16k_rand_n1024_p2_np512_l4                    | 306          | augmented_module_library.csv#19  
  F7       | hot_region_loop     | hot_b64_bp2_r1_cold_512k_nstr_n65536_p128_np512_l3_sn16          | 22           | augmented_module_library.csv#60  

## Metrics

  metric             | original       | perturb | perturbed      | fitted         | fit_vs_perturbed
  -------------------+----------------+---------+----------------+----------------+-----------------
  instructions:u     | 1828280.061107 | -2.42%  | 1784072.288288 | 1704637.058448 | -4.45%          
  br_retired:u       | 161770.508971  | +9.41%  | 176985.585839  | 197098.922644  | +11.36%         
  br_mis_pred:u      | 16040.697827   | +8.04%  | 17330.193619   | 17126.661442   | -1.17%          
  l1i_cache:u        | 433417.139576  | -4.37%  | 414487.797901  | 405715.144694  | -2.12%          
  l1i_cache_refill:u | 1693.089491    | +1.05%  | 1710.812043    | 1780.043722    | +4.05%          
  l1i_tlb:u          | 433417.139576  | -2.26%  | 423633.124558  | 405715.144694  | -4.23%          
  l1i_tlb_refill:u   | 0.073332       | -1.75%  | 0.072051       | 0.221486       | +207.40%        
  l2i_cache:u        | 1693.088148    | +0.47%  | 1701.029574    | 1780.035478    | +4.64%          
  l2i_cache_refill:u | 1.750122       | -3.18%  | 1.694421       | 1.672507       | -1.29%          
  l2i_tlb:u          | 0.111632       | -4.93%  | 0.106130       | 0.260601       | +145.55%        
  l2i_tlb_refill:u   | 0.015782       | -7.82%  | 0.014548       | 0.013490       | -7.28%          
  l1d_cache:u        | 564425.337213  | +8.57%  | 612799.063182  | 522369.097924  | -14.76%         
  l1d_cache_refill:u | 22834.840615   | -6.53%  | 21343.426865   | 21441.021982   | +0.46%          
  l1d_tlb:u          | 578420.688072  | -6.88%  | 538627.450433  | 576537.744029  | +7.04%          
  l1d_tlb_refill:u   | 3406.389044    | -9.81%  | 3072.238254    | 3057.429180    | -0.48%          
  l2d_cache:u        | 186557.513744  | -2.30%  | 182260.878280  | 187553.080394  | +2.90%          
  l2d_cache_refill:u | 5900.382891    | +4.87%  | 6187.463083    | 6105.199998    | -1.33%          
  l2d_tlb:u          | 3415.662555    | -6.72%  | 3186.136753    | 3090.750239    | -2.99%          
  l2d_tlb_refill:u   | 0.527617       | -5.38%  | 0.499205       | 0.012717       | -97.45%         
  ll_cache:u         | 5850.007550    | +2.43%  | 5991.983224    | 6074.231849    | +1.37%          
  ll_cache_miss:u    | 314.058473     | -1.08%  | 310.669430     | 24.569299      | -92.09%         
