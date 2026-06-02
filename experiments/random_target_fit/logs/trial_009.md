# Trial 009

## Summary

- elapsed_seconds: 4.352
- fit_feasible_continuous: False
- fit_feasible_integer: False
- integer_max_box_violation: 0.027986
- fit_vs_perturbed_max_abs_rel_error: 0.686244
- fit_vs_perturbed_rms_rel_error: 0.168989

## Random Source Templates

  template | module          | case                                                            | random_repeat | source                            | params_json
  ---------+-----------------+-----------------------------------------------------------------+---------------+-----------------------------------+------------
  S1       | fetch_amplifier | fetch_b64_d1_bp4_s16_r1_dtlb_128m_pstr_n32768_p32768_np1_l1_sp1 | 50            | augmented_module_library.csv#621  |            
  S2       | data_pressure   | dpress_a4096_r1_lin_n512_p1_np512                               | 22            | augmented_module_library.csv#7685 |            
  S3       | fetch_amplifier | fetch_b64_d1_bp1_s16_r1_cold_512k_nstr_n65536_p128_np512_l1_sn4 | 11            | augmented_module_library.csv#365  |            
  S4       | hot_region_loop | hot_b64_bp2_r1_cold_128k_nstr_n16384_p32_np512_l2_sn1           | 78            | augmented_module_library.csv#28   |            
  S5       | fetch_amplifier | fetch_b64_d1_bp2_s16_r1_cold_512k_nstr_n65536_p128_np512_l1_sn8 | 23            | augmented_module_library.csv#471  |            

## Fitted Integer Templates

  template | module          | case                                                            | repeat_count | source                           
  ---------+-----------------+-----------------------------------------------------------------+--------------+----------------------------------
  F1       | fetch_amplifier | fetch_b64_d1_bp4_s16_r1_dtlb_128m_pstr_n32768_p32768_np1_l1_sp1 | 51           | augmented_module_library.csv#621 
  F2       | hot_region_loop | hot_b64_bp2_r1_hot_16k_rand_n1024_p2_np512_l4                   | 68           | augmented_module_library.csv#19  
  F3       | fetch_amplifier | fetch_b64_d1_bp2_s16_r1_cold_128k_nstr_n16384_p32_np512_l4_sn4  | 17           | augmented_module_library.csv#457 
  F4       | data_pressure   | dpress_a4096_r1_rand_n512_p1_np512                              | 20           | augmented_module_library.csv#7686
  F5       | fetch_amplifier | fetch_b64_d1_bp2_s16_r1_hot_16k_rand_n1024_p2_np512_l4          | 10           | augmented_module_library.csv#439 

## Metrics

  metric             | original      | perturb | perturbed     | fitted        | fit_vs_perturbed
  -------------------+---------------+---------+---------------+---------------+-----------------
  instructions:u     | 340121.769151 | -7.23%  | 315524.669633 | 322584.665379 | +2.24%          
  br_retired:u       | 44863.877856  | -6.71%  | 41853.006791  | 42263.699556  | +0.98%          
  br_mis_pred:u      | 5114.927456   | -8.36%  | 4687.151751   | 4764.455272   | +1.65%          
  l1i_cache:u        | 97605.062278  | +7.05%  | 104485.652769 | 91781.146254  | -12.16%         
  l1i_cache_refill:u | 0.925541      | -8.16%  | 0.849997      | 0.887781      | +4.45%          
  l1i_tlb:u          | 97605.062278  | -9.13%  | 88688.913079  | 91781.146254  | +3.49%          
  l1i_tlb_refill:u   | 0.053135      | -7.06%  | 0.049384      | 0.049985      | +1.22%          
  l2i_cache:u        | 0.924531      | +4.46%  | 0.965781      | 0.886771      | -8.18%          
  l2i_cache_refill:u | 0.765114      | -0.64%  | 0.760256      | 0.786304      | +3.43%          
  l2i_tlb:u          | 0.108985      | +2.57%  | 0.111787      | 0.078455      | -29.82%         
  l2i_tlb_refill:u   | 0.044278      | +7.81%  | 0.047737      | 0.014978      | -68.62%         
  l1d_cache:u        | 136859.291457 | +4.15%  | 142536.999294 | 138642.415617 | -2.73%          
  l1d_cache_refill:u | 3671.858082   | -7.78%  | 3386.131283   | 3511.610314   | +3.71%          
  l1d_tlb:u          | 160333.062219 | -2.49%  | 156341.696497 | 161111.511551 | +3.05%          
  l1d_tlb_refill:u   | 3457.367991   | +5.05%  | 3632.119917   | 3514.451680   | -3.24%          
  l2d_cache:u        | 30383.733848  | +8.85%  | 33073.326178  | 32710.882829  | -1.10%          
  l2d_cache_refill:u | 8583.782257   | -0.15%  | 8571.286169   | 8192.138999   | -4.42%          
  l2d_tlb:u          | 3531.924307   | +4.10%  | 3676.673733   | 3598.756306   | -2.12%          
  l2d_tlb_refill:u   | 3210.948535   | +7.09%  | 3438.702317   | 3274.999477   | -4.76%          
  ll_cache:u         | 8448.889993   | -9.12%  | 7678.293818   | 8057.270141   | +4.94%          
  ll_cache_miss:u    | 7021.027567   | -2.27%  | 6861.554370   | 7142.218746   | +4.09%          
