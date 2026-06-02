# Trial 032

## Summary

- elapsed_seconds: 14.528
- fit_feasible_continuous: False
- fit_feasible_integer: False
- integer_max_box_violation: 0.894619
- fit_vs_perturbed_max_abs_rel_error: 0.994619
- fit_vs_perturbed_rms_rel_error: 0.424540

## Random Source Templates

  template | module              | case                                                            | random_repeat | source                            | params_json
  ---------+---------------------+-----------------------------------------------------------------+---------------+-----------------------------------+------------
  S1       | fetch_amplifier     | fetch_b64_d1_bp2_s16_r1_cold_128k_nstr_n16384_p32_np512_l2_sn16 | 37            | augmented_module_library.csv#451  |            
  S2       | fetch_amplifier     | fetch_b128_d2_bp4_s16_r1_cold_128k_nstr_n16384_p32_np512_l4_sn1 | 37            | augmented_module_library.csv#1821 |            
  S3       | fetch_amplifier     | fetch_b64_d1_bp4_s16_r1_dtlb_128m_rand_n32768_p32768_np1_l1     | 12            | augmented_module_library.csv#626  |            
  S4       | fetch_amplifier     | fetch_b64_d4_bp4_s16_r1_cold_128k_nstr_n16384_p32_np512_l2_sn16 | 23            | augmented_module_library.csv#1186 |            
  S5       | cold_block_sequence | cold_b2500_d1_linear_dtlb_128m_pstr_n32768_p32768_np1_l1_sp1    | 60            | augmented_module_library.csv#2721 |            

## Fitted Integer Templates

  template | module              | case                                                             | repeat_count | source                           
  ---------+---------------------+------------------------------------------------------------------+--------------+----------------------------------
  F1       | fetch_amplifier     | fetch_b128_d1_bp1_s16_r1_dtlb_128m_rand_n32768_p32768_np1_l1     | 436          | augmented_module_library.csv#1361
  F2       | cold_block_sequence | cold_b1000_d1_linear_cold_1m_nstr_n131072_p256_np512_l4_sn16     | 4            | augmented_module_library.csv#2294
  F3       | fetch_amplifier     | fetch_b128_d4_bp1_s16_r1_cold_128k_nstr_n16384_p32_np512_l4_sn16 | 182          | augmented_module_library.csv#1929
  F4       | data_pressure       | dpress_a4096_r1_pstr_n32768_p32768_np1_sp65                      | 22           | augmented_module_library.csv#7681
  F5       | fetch_amplifier     | fetch_b64_d1_bp1_s16_r1_cold_1m_nstr_n131072_p256_np512_l1_sn16  | 220          | augmented_module_library.csv#392 
  F6       | fetch_amplifier     | fetch_b128_d1_bp1_s16_r1_cold_1m_nstr_n131072_p256_np512_l1_sn4  | 469          | augmented_module_library.csv#1335

## Metrics

  metric             | original       | perturb | perturbed      | fitted         | fit_vs_perturbed
  -------------------+----------------+---------+----------------+----------------+-----------------
  instructions:u     | 4449596.268342 | -8.93%  | 4052450.224295 | 4445887.943848 | +9.71%          
  br_retired:u       | 505619.274478  | +9.64%  | 554347.506298  | 604846.526122  | +9.11%          
  br_mis_pred:u      | 156219.374919  | -3.81%  | 150274.800271  | 135684.120749  | -9.71%          
  l1i_cache:u        | 2243049.504946 | -5.85%  | 2111802.758104 | 1961159.562761 | -7.13%          
  l1i_cache_refill:u | 4824.278607    | -9.97%  | 4343.365269    | 5022.529242    | +15.64%         
  l1i_tlb:u          | 2243049.504946 | -2.52%  | 2186435.939320 | 1961159.562761 | -10.30%         
  l1i_tlb_refill:u   | 82.070859      | -1.49%  | 80.848007      | 1.126731       | -98.61%         
  l2i_cache:u        | 4824.276455    | -0.86%  | 4782.619945    | 5022.734244    | +5.02%          
  l2i_cache_refill:u | 1868.940168    | +6.04%  | 1981.861154    | 328.026923     | -83.45%         
  l2i_tlb:u          | 151.819660     | -4.81%  | 144.517696     | 1.755643       | -98.79%         
  l2i_tlb_refill:u   | 82.059449      | +9.90%  | 90.185528      | 0.485295       | -99.46%         
  l1d_cache:u        | 1024008.329631 | +2.27%  | 1047286.734875 | 1069006.223058 | +2.07%          
  l1d_cache_refill:u | 186525.280103  | +9.27%  | 203821.136229  | 203727.461162  | -0.05%          
  l1d_tlb:u          | 1798333.403891 | -3.93%  | 1727586.104958 | 1773318.301398 | +2.65%          
  l1d_tlb_refill:u   | 152815.960871  | -8.78%  | 139398.507179  | 152741.853568  | +9.57%          
  l2d_cache:u        | 1342355.448069 | +3.11%  | 1384100.052572 | 1286558.243854 | -7.05%          
  l2d_cache_refill:u | 453775.788070  | +3.56%  | 469936.478032  | 398942.317407  | -15.11%         
  l2d_tlb:u          | 154033.782179  | +4.54%  | 161032.764398  | 153243.376840  | -4.84%          
  l2d_tlb_refill:u   | 152336.542001  | -0.30%  | 151882.790153  | 146113.285352  | -3.80%          
  ll_cache:u         | 343165.249958  | -6.26%  | 321684.505885  | 382091.142997  | +18.78%         
  ll_cache_miss:u    | 310110.914434  | +2.03%  | 316390.926143  | 296001.230434  | -6.44%          
