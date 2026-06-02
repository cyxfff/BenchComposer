# Trial 048

## Summary

- elapsed_seconds: 9.240
- fit_feasible_continuous: False
- fit_feasible_integer: False
- integer_max_box_violation: 0.160805
- fit_vs_perturbed_max_abs_rel_error: 0.924352
- fit_vs_perturbed_rms_rel_error: 0.314289

## Random Source Templates

  template | module          | case                                                        | random_repeat | source                            | params_json
  ---------+-----------------+-------------------------------------------------------------+---------------+-----------------------------------+------------
  S1       | fetch_amplifier | fetch_b128_d1_bp4_s16_r1_hot_16k_nstr_n1024_p2_np512_l1_sn1 | 77            | augmented_module_library.csv#1481 |            
  S2       | fetch_amplifier | fetch_b128_d4_bp4_s16_r1_cold_1m_rand_n131072_p256_np512_l1 | 41            | augmented_module_library.csv#2191 |            
  S3       | fetch_amplifier | fetch_b64_d4_bp2_s16_r1_hot_16k_rand_n1024_p2_np512_l1      | 48            | augmented_module_library.csv#1066 |            

## Fitted Integer Templates

  template | module          | case                                                            | repeat_count | source                           
  ---------+-----------------+-----------------------------------------------------------------+--------------+----------------------------------
  F1       | fetch_amplifier | fetch_b64_d1_bp2_s16_r1_cold_512k_rand_n65536_p128_np512_l1     | 81           | augmented_module_library.csv#486 
  F2       | fetch_amplifier | fetch_b128_d4_bp4_s16_r1_hot_16k_nstr_n1024_p2_np512_l1_sn1     | 34           | augmented_module_library.csv#2111
  F3       | fetch_amplifier | fetch_b64_d4_bp4_s16_r1_cold_1m_nstr_n131072_p256_np512_l4_sn16 | 7            | augmented_module_library.csv#1244
  F4       | fetch_amplifier | fetch_b128_d1_bp1_s16_r1_hot_4k_nstr_n512_p1_np512_l2_sn1       | 51           | augmented_module_library.csv#1262
  F5       | hot_region_loop | hot_b64_bp4_r1_cold_128k_nstr_n16384_p32_np512_l0_sn8           | 51           | augmented_module_library.csv#232 

## Metrics

  metric             | original      | perturb | perturbed     | fitted        | fit_vs_perturbed
  -------------------+---------------+---------+---------------+---------------+-----------------
  instructions:u     | 448098.377660 | +6.85%  | 478812.903279 | 492810.318259 | +2.92%          
  br_retired:u       | 110435.637900 | +2.66%  | 113374.650540 | 93903.213736  | -17.17%         
  br_mis_pred:u      | 11317.652370  | +4.95%  | 11877.467011  | 12291.635800  | +3.49%          
  l1i_cache:u        | 176204.024080 | -5.38%  | 166724.270051 | 191913.753449 | +15.11%         
  l1i_cache_refill:u | 0.068500      | +8.32%  | 0.074196      | 0.058779      | -20.78%         
  l1i_tlb:u          | 176204.024080 | -1.08%  | 174308.192448 | 191913.753449 | +10.10%         
  l1i_tlb_refill:u   | 0.001650      | +3.20%  | 0.001703      | 0.002208      | +29.65%         
  l2i_cache:u        | 0.068500      | -9.52%  | 0.061976      | 0.058789      | -5.14%          
  l2i_cache_refill:u | 0.029720      | +9.62%  | 0.032579      | 0.037667      | +15.62%         
  l2i_tlb:u          | 0.055530      | -0.58%  | 0.055206      | 0.004176      | -92.44%         
  l2i_tlb_refill:u   | 0.001040      | +6.84%  | 0.001111      | 0.000773      | -30.39%         
  l1d_cache:u        | 80995.463420  | -2.28%  | 79148.508055  | 93408.390509  | +18.02%         
  l1d_cache_refill:u | 4751.696900   | -9.72%  | 4289.994178   | 4706.092649   | +9.70%          
  l1d_tlb:u          | 114755.475100 | -7.76%  | 105854.043609 | 132304.303857 | +24.99%         
  l1d_tlb_refill:u   | 4682.730720   | +2.18%  | 4784.630412   | 4162.070899   | -13.01%         
  l2d_cache:u        | 16981.147190  | -0.41%  | 16912.340504  | 19835.777823  | +17.29%         
  l2d_cache_refill:u | 6254.631680   | -5.56%  | 5907.017517   | 5117.955871   | -13.36%         
  l2d_tlb:u          | 4686.453790   | +4.49%  | 4897.033542   | 4171.501866   | -14.82%         
  l2d_tlb_refill:u   | 0.019660      | +5.66%  | 0.020773      | 0.004824      | -76.78%         
  ll_cache:u         | 6252.992550   | +7.30%  | 6709.300503   | 5115.789780   | -23.75%         
  ll_cache_miss:u    | 368.677110    | -0.13%  | 368.182299    | 464.206178    | +26.08%         
