# Trial 012

## Summary

- elapsed_seconds: 3.643
- fit_feasible_continuous: False
- fit_feasible_integer: False
- integer_max_box_violation: 0.188762
- fit_vs_perturbed_max_abs_rel_error: 0.408624
- fit_vs_perturbed_rms_rel_error: 0.154913

## Random Source Templates

  template | module          | case                                                            | random_repeat | source                            | params_json
  ---------+-----------------+-----------------------------------------------------------------+---------------+-----------------------------------+------------
  S1       | data_pressure   | dpress_a1024_r1_rand_n512_p1_np512                              | 52            | augmented_module_library.csv#7684 |            
  S2       | hot_region_loop | hot_b64_bp2_r1_dtlb_128m_pstr_n32768_p32768_np1_l2_sp1          | 46            | augmented_module_library.csv#97   |            
  S3       | fetch_amplifier | fetch_b128_d4_bp4_s16_r1_cold_128k_nstr_n16384_p32_np512_l2_sn1 | 41            | augmented_module_library.csv#2128 |            

## Fitted Integer Templates

  template | module          | case                                                        | repeat_count | source                           
  ---------+-----------------+-------------------------------------------------------------+--------------+----------------------------------
  F1       | fetch_amplifier | fetch_b64_d4_bp4_s16_r1_dtlb_128m_rand_n32768_p32768_np1_l1 | 83           | augmented_module_library.csv#1256
  F2       | data_pressure   | dpress_a4096_r1_rand_n512_p1_np512                          | 15           | augmented_module_library.csv#7686
  F3       | hot_region_loop | hot_b64_bp2_r1_cold_128k_nstr_n16384_p32_np512_l1_sn16      | 33           | augmented_module_library.csv#27  

## Metrics

  metric             | original      | perturb | perturbed     | fitted        | fit_vs_perturbed
  -------------------+---------------+---------+---------------+---------------+-----------------
  instructions:u     | 222728.776674 | -5.57%  | 210313.851659 | 208898.978298 | -0.67%          
  br_retired:u       | 36525.795363  | -9.12%  | 33194.860139  | 35011.464171  | +5.47%          
  br_mis_pred:u      | 1284.694543   | -4.68%  | 1224.520195   | 1213.736118   | -0.88%          
  l1i_cache:u        | 45375.937588  | -4.44%  | 43361.049304  | 45074.415713  | +3.95%          
  l1i_cache_refill:u | 0.655418      | -4.42%  | 0.626468      | 0.862549      | +37.68%         
  l1i_tlb:u          | 45375.937588  | +6.00%  | 48097.320470  | 45074.415713  | -6.28%          
  l1i_tlb_refill:u   | 0.050268      | -5.41%  | 0.047547      | 0.049023      | +3.10%          
  l2i_cache:u        | 0.654457      | -6.54%  | 0.611625      | 0.861549      | +40.86%         
  l2i_cache_refill:u | 0.610226      | -2.57%  | 0.594571      | 0.780307      | +31.24%         
  l2i_tlb:u          | 0.090426      | -0.34%  | 0.090116      | 0.076957      | -14.60%         
  l2i_tlb_refill:u   | 0.016909      | +0.54%  | 0.017000      | 0.014702      | -13.52%         
  l1d_cache:u        | 79040.196504  | +9.45%  | 86511.488553  | 78132.792257  | -9.69%          
  l1d_cache_refill:u | 6461.460130   | +7.01%  | 6914.413209   | 6795.635386   | -1.72%          
  l1d_tlb:u          | 91898.287103  | -9.10%  | 83539.653963  | 90838.938858  | +8.74%          
  l1d_tlb_refill:u   | 6051.609194   | +2.24%  | 6186.997712   | 5719.662534   | -7.55%          
  l2d_cache:u        | 32852.050634  | +8.90%  | 35776.827742  | 35269.971798  | -1.42%          
  l2d_cache_refill:u | 12435.212821  | +5.43%  | 13110.752509  | 13507.329195  | +3.02%          
  l2d_tlb:u          | 6053.367441   | -7.10%  | 5623.284019   | 5720.385362   | +1.73%          
  l2d_tlb_refill:u   | 5904.533759   | +5.54%  | 6231.814462   | 5327.085246   | -14.52%         
  ll_cache:u         | 12244.846096  | +3.07%  | 12621.000990  | 13197.531477  | +4.57%          
  ll_cache_miss:u    | 11395.702769  | -0.16%  | 11378.014340  | 11658.398876  | +2.46%          
