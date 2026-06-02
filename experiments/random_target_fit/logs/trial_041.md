# Trial 041

## Summary

- elapsed_seconds: 9.301
- fit_feasible_continuous: False
- fit_feasible_integer: False
- integer_max_box_violation: 0.851893
- fit_vs_perturbed_max_abs_rel_error: 54.061202
- fit_vs_perturbed_rms_rel_error: 20.537090

## Random Source Templates

  template | module          | case                                                  | random_repeat | source                            | params_json
  ---------+-----------------+-------------------------------------------------------+---------------+-----------------------------------+------------
  S1       | fetch_amplifier | fetch_b128_d2_bp2_s16_r1_hot_4k_rand_n512_p1_np512_l4 | 51            | augmented_module_library.csv#1689 |            
  S2       | hot_region_loop | hot_b64_bp2_r1_cold_128k_nstr_n16384_p32_np512_l1_sn1 | 31            | augmented_module_library.csv#24   |            

## Fitted Integer Templates

  template | module          | case                                                           | repeat_count | source                           
  ---------+-----------------+----------------------------------------------------------------+--------------+----------------------------------
  F1       | fetch_amplifier | fetch_b64_d1_bp1_s16_r1_cold_128k_nstr_n16384_p32_np512_l1_sn1 | 50           | augmented_module_library.csv#339 
  F2       | hot_region_loop | hot_b64_bp3_r1_hot_16k_nstr_n1024_p2_np512_l2_sn1              | 60           | augmented_module_library.csv#117 
  F3       | data_pressure   | dpress_a4096_r1_rand_n512_p1_np512                             | 1            | augmented_module_library.csv#7686
  F4       | fetch_amplifier | fetch_b128_d2_bp1_s16_r1_hot_4k_rand_n512_p1_np512_l1          | 11           | augmented_module_library.csv#1581

## Metrics

  metric             | original      | perturb | perturbed     | fitted        | fit_vs_perturbed
  -------------------+---------------+---------+---------------+---------------+-----------------
  instructions:u     | 204329.146350 | -5.11%  | 193886.022942 | 200788.306150 | +3.56%          
  br_retired:u       | 31075.809580  | -6.33%  | 29108.695848  | 30069.214720  | +3.30%          
  br_mis_pred:u      | 3111.296770   | +8.47%  | 3374.812137   | 3691.060730   | +9.37%          
  l1i_cache:u        | 66746.331620  | +7.19%  | 71546.634411  | 66321.899310  | -7.30%          
  l1i_cache_refill:u | 0.132190      | +8.18%  | 0.143006      | 0.860570      | +501.77%        
  l1i_tlb:u          | 66746.331620  | +1.86%  | 67987.147631  | 66321.899310  | -2.45%          
  l1i_tlb_refill:u   | 0.000950      | -5.77%  | 0.000895      | 0.049290      | +5406.12%       
  l2i_cache:u        | 0.132170      | +7.57%  | 0.142182      | 0.859550      | +504.54%        
  l2i_cache_refill:u | 0.018010      | -0.83%  | 0.017861      | 0.776890      | +4249.69%       
  l2i_tlb:u          | 0.001660      | +1.87%  | 0.001691      | 0.077380      | +4475.90%       
  l2i_tlb_refill:u   | 0.000290      | +6.52%  | 0.000309      | 0.014360      | +4548.71%       
  l1d_cache:u        | 46169.053260  | +0.83%  | 46552.583814  | 38586.465180  | -17.11%         
  l1d_cache_refill:u | 73.736100     | -8.64%  | 67.362577     | 3.755940      | -94.42%         
  l1d_tlb:u          | 46619.841640  | -6.43%  | 43624.330845  | 48014.941820  | +10.06%         
  l1d_tlb_refill:u   | 4.196030      | -7.98%  | 3.861028      | 0.193400      | -94.99%         
  l2d_cache:u        | 708.777650    | +3.88%  | 736.246053    | 720.222150    | -2.18%          
  l2d_cache_refill:u | 8.358020      | +8.11%  | 9.035487      | 1.178750      | -86.95%         
  l2d_tlb:u          | 4.212560      | +5.59%  | 4.448224      | 0.218080      | -95.10%         
  l2d_tlb_refill:u   | 0.022810      | -9.93%  | 0.020545      | 0.032250      | +56.98%         
  ll_cache:u         | 7.817950      | -3.23%  | 7.565407      | 0.363950      | -95.19%         
  ll_cache_miss:u    | 0.722890      | +2.89%  | 0.743798      | 0.082830      | -88.86%         
