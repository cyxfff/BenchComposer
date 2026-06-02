# Trial 025

## Summary

- elapsed_seconds: 6.585
- fit_feasible_continuous: False
- fit_feasible_integer: False
- integer_max_box_violation: 0.737644
- fit_vs_perturbed_max_abs_rel_error: 0.837644
- fit_vs_perturbed_rms_rel_error: 0.280827

## Random Source Templates

  template | module          | case                                                             | random_repeat | source                            | params_json
  ---------+-----------------+------------------------------------------------------------------+---------------+-----------------------------------+------------
  S1       | hot_region_loop | hot_b64_bp3_r1_dtlb_128m_rand_n32768_p32768_np1_l1               | 37            | augmented_module_library.csv#206  |            
  S2       | fetch_amplifier | fetch_b128_d2_bp4_s16_r1_dtlb_128m_rand_n32768_p32768_np1_l4     | 54            | augmented_module_library.csv#1889 |            
  S3       | fetch_amplifier | fetch_b128_d2_bp4_s16_r1_cold_512k_nstr_n65536_p128_np512_l3_sn1 | 17            | augmented_module_library.csv#1842 |            
  S4       | hot_region_loop | hot_b64_bp2_r1_hot_4k_nstr_n512_p1_np512_l0_sn1                  | 27            | augmented_module_library.csv#0    |            
  S5       | fetch_amplifier | fetch_b128_d4_bp2_s16_r1_cold_512k_nstr_n65536_p128_np512_l4_sn1 | 10            | augmented_module_library.csv#2056 |            
  S6       | fetch_pressure  | fpress_b128_d1_bp4_s16_a512_r1_lin_n512_p1_np512                 | 38            | augmented_module_library.csv#7698 |            
  S7       | hot_region_loop | hot_b64_bp2_r1_hot_4k_nstr_n512_p1_np512_l1_sn1                  | 45            | augmented_module_library.csv#1    |            

## Fitted Integer Templates

  template | module          | case                                                            | repeat_count | source                           
  ---------+-----------------+-----------------------------------------------------------------+--------------+----------------------------------
  F1       | fetch_amplifier | fetch_b64_d1_bp4_s16_r1_dtlb_128m_pstr_n32768_p32768_np1_l2_sp1 | 158          | augmented_module_library.csv#622 
  F2       | hot_region_loop | hot_b64_bp3_r1_dtlb_128m_rand_n32768_p32768_np1_l1              | 68           | augmented_module_library.csv#206 
  F3       | data_pressure   | dpress_a4096_r1_rand_n512_p1_np512                              | 1            | augmented_module_library.csv#7686
  F4       | fetch_amplifier | fetch_b64_d4_bp4_s16_r1_cold_128k_nstr_n16384_p32_np512_l4_sn4  | 7            | augmented_module_library.csv#1192
  F5       | fetch_amplifier | fetch_b64_d4_bp2_s16_r1_dtlb_128m_pstr_n32768_p32768_np1_l4_sp1 | 25           | augmented_module_library.csv#1149
  F6       | hot_region_loop | hot_b64_bp4_r1_hot_4k_nstr_n512_p1_np512_l4_sn1                 | 54           | augmented_module_library.csv#214 
  F7       | fetch_amplifier | fetch_b64_d2_bp1_s16_r1_hot_4k_nstr_n512_p1_np512_l4_sn1        | 10           | augmented_module_library.csv#634 

## Metrics

  metric             | original      | perturb | perturbed     | fitted        | fit_vs_perturbed
  -------------------+---------------+---------+---------------+---------------+-----------------
  instructions:u     | 537717.983618 | -4.63%  | 512848.397571 | 519677.783044 | +1.33%          
  br_retired:u       | 112146.989893 | -0.24%  | 111881.834310 | 111574.220730 | -0.27%          
  br_mis_pred:u      | 9537.892843   | +7.07%  | 10211.931372  | 10368.037538  | +1.53%          
  l1i_cache:u        | 180045.901698 | -3.48%  | 173771.646195 | 181081.539579 | +4.21%          
  l1i_cache_refill:u | 5.851927      | +5.51%  | 6.174559      | 1.002475      | -83.76%         
  l1i_tlb:u          | 180045.901698 | +7.64%  | 193803.912202 | 181081.539579 | -6.56%          
  l1i_tlb_refill:u   | 0.057499      | +1.16%  | 0.058164      | 0.052453      | -9.82%          
  l2i_cache:u        | 5.851181      | +0.97%  | 5.908142      | 1.001617      | -83.05%         
  l2i_cache_refill:u | 1.257451      | +3.72%  | 1.304290      | 0.853084      | -34.59%         
  l2i_tlb:u          | 0.110158      | +6.03%  | 0.116802      | 0.083855      | -28.21%         
  l2i_tlb_refill:u   | 0.020585      | +0.54%  | 0.020696      | 0.017229      | -16.75%         
  l1d_cache:u        | 118025.615445 | -2.39%  | 115201.462999 | 116047.852322 | +0.73%          
  l1d_cache_refill:u | 30502.617826  | -7.23%  | 28296.347325  | 31107.026755  | +9.93%          
  l1d_tlb:u          | 196764.033503 | +9.41%  | 215284.165925 | 211712.920286 | -1.66%          
  l1d_tlb_refill:u   | 30368.672764  | +8.40%  | 32918.538870  | 31692.194614  | -3.73%          
  l2d_cache:u        | 170842.159502 | +3.05%  | 176049.182674 | 174156.730298 | -1.07%          
  l2d_cache_refill:u | 73334.657668  | -5.58%  | 69240.806534  | 71588.337018  | +3.39%          
  l2d_tlb:u          | 30401.265356  | +9.19%  | 33196.625872  | 31709.429246  | -4.48%          
  l2d_tlb_refill:u   | 30099.246584  | +5.86%  | 31864.054571  | 31056.746439  | -2.53%          
  ll_cache:u         | 71828.586505  | -4.08%  | 68901.105662  | 70998.929357  | +3.04%          
  ll_cache_miss:u    | 65242.929543  | +7.38%  | 70056.331281  | 65124.974782  | -7.04%          
