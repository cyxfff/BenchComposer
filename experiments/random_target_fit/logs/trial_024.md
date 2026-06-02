# Trial 024

## Summary

- elapsed_seconds: 16.328
- fit_feasible_continuous: False
- fit_feasible_integer: False
- integer_max_box_violation: 0.899110
- fit_vs_perturbed_max_abs_rel_error: 0.999110
- fit_vs_perturbed_rms_rel_error: 0.471078

## Random Source Templates

  template | module              | case                                                            | random_repeat | source                            | params_json
  ---------+---------------------+-----------------------------------------------------------------+---------------+-----------------------------------+------------
  S1       | fetch_amplifier     | fetch_b64_d2_bp4_s16_r1_cold_512k_nstr_n65536_p128_np512_l1_sn8 | 72            | augmented_module_library.csv#891  |            
  S2       | fetch_amplifier     | fetch_b64_d1_bp4_s16_r1_cold_128k_nstr_n16384_p32_np512_l3_sn1  | 72            | augmented_module_library.csv#557  |            
  S3       | itlb                | itlb_f512_l2_r1_cold_128k_nstr_n16384_p32_np512_l0_sn8          | 63            | augmented_module_library.csv#6952 |            
  S4       | hot_region_loop     | hot_b64_bp3_r1_dtlb_128m_rand_n32768_p32768_np1_l1              | 41            | augmented_module_library.csv#206  |            
  S5       | cold_block_sequence | cold_b4000_d8_linear_cold_128k_rand_n16384_p32_np512_l0         | 15            | augmented_module_library.csv#3400 |            
  S6       | hot_region_loop     | hot_b64_bp4_r1_cold_128k_rand_n16384_p32_np512_l2               | 52            | augmented_module_library.csv#252  |            
  S7       | hot_region_loop     | hot_b64_bp4_r1_hot_4k_nstr_n512_p1_np512_l4_sn1                 | 77            | augmented_module_library.csv#214  |            
  S8       | itlb                | itlb_f1024_l1_r1_cold_1m_rand_n131072_p256_np512_l1             | 78            | augmented_module_library.csv#7126 |            

## Fitted Integer Templates

  template | module              | case                                                    | repeat_count | source                           
  ---------+---------------------+---------------------------------------------------------+--------------+----------------------------------
  F1       | cold_block_sequence | cold_b1000_d1_linear_cold_1m_rand_n131072_p256_np512_l4 | 13           | augmented_module_library.csv#2299
  F2       | hot_region_loop     | hot_b64_bp2_r1_cold_512k_nstr_n65536_p128_np512_l1_sn8  | 1118         | augmented_module_library.csv#51  
  F3       | data_pressure       | dpress_a4096_r1_rand_n8192_p8192_np1                    | 2            | augmented_module_library.csv#7676
  F4       | hot_region_loop     | hot_b64_bp2_r1_cold_128k_nstr_n16384_p32_np512_l1_sn8   | 227          | augmented_module_library.csv#26  

## Metrics

  metric             | original       | perturb | perturbed      | fitted         | fit_vs_perturbed
  -------------------+----------------+---------+----------------+----------------+-----------------
  instructions:u     | 3901088.819212 | -6.60%  | 3643499.505618 | 1950769.643337 | -46.46%         
  br_retired:u       | 293599.688751  | -1.77%  | 288401.439934  | 230192.095833  | -20.18%         
  br_mis_pred:u      | 14067.882917   | -6.14%  | 13204.757273   | 12992.996376   | -1.60%          
  l1i_cache:u        | 675692.238654  | -5.39%  | 639239.537456  | 431759.883149  | -32.46%         
  l1i_cache_refill:u | 12514.713987   | -1.67%  | 12305.133592   | 15422.155889   | +25.33%         
  l1i_tlb:u          | 675692.238654  | -6.38%  | 632599.214877  | 431759.883149  | -31.75%         
  l1i_tlb_refill:u   | 1669.038965    | -8.07%  | 1534.403340    | 1.365716       | -99.91%         
  l2i_cache:u        | 12514.706441   | -2.93%  | 12147.620737   | 15422.229277   | +26.96%         
  l2i_cache_refill:u | 7805.663393    | -0.90%  | 7735.107167    | 7717.262991    | -0.23%          
  l2i_tlb:u          | 1669.345417    | -5.45%  | 1578.400001    | 1.915158       | -99.88%         
  l2i_tlb_refill:u   | 414.597018     | +2.20%  | 423.729497     | 0.505487       | -99.88%         
  l1d_cache:u        | 208917.580210  | +7.78%  | 225178.642273  | 249959.157346  | +11.00%         
  l1d_cache_refill:u | 81235.140640   | +1.79%  | 82687.340330   | 66209.404824   | -19.93%         
  l1d_tlb:u          | 310614.206134  | +0.47%  | 312079.964846  | 351250.435291  | +12.55%         
  l1d_tlb_refill:u   | 73622.811316   | -0.23%  | 73451.590271   | 55520.064627   | -24.41%         
  l2d_cache:u        | 798758.231784  | -1.87%  | 783809.710156  | 594456.452813  | -24.16%         
  l2d_cache_refill:u | 492748.573316  | -4.01%  | 472967.791742  | 121051.392075  | -74.41%         
  l2d_tlb:u          | 73633.222055   | -5.95%  | 69252.791881   | 55626.740405   | -19.68%         
  l2d_tlb_refill:u   | 10848.239127   | +0.40%  | 10892.060059   | 8194.883081    | -24.76%         
  ll_cache:u         | 96599.838170   | +2.22%  | 98742.705852   | 112764.626237  | +14.20%         
  ll_cache_miss:u    | 5471.748151    | +6.20%  | 5810.824984    | 8458.568193    | +45.57%         
