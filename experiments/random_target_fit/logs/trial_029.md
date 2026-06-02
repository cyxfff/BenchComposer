# Trial 029

## Summary

- elapsed_seconds: 8.723
- fit_feasible_continuous: False
- fit_feasible_integer: False
- integer_max_box_violation: 0.850210
- fit_vs_perturbed_max_abs_rel_error: 30.243983
- fit_vs_perturbed_rms_rel_error: 12.290965

## Random Source Templates

  template | module          | case                                                             | random_repeat | source                            | params_json
  ---------+-----------------+------------------------------------------------------------------+---------------+-----------------------------------+------------
  S1       | fetch_amplifier | fetch_b128_d4_bp1_s16_r1_cold_128k_nstr_n16384_p32_np512_l1_sn16 | 64            | augmented_module_library.csv#1917 |            
  S2       | fetch_amplifier | fetch_b64_d1_bp2_s16_r1_cold_128k_nstr_n16384_p32_np512_l3_sn1   | 27            | augmented_module_library.csv#452  |            
  S3       | fetch_amplifier | fetch_b64_d4_bp2_s16_r1_hot_4k_nstr_n512_p1_np512_l3_sn1         | 42            | augmented_module_library.csv#1053 |            
  S4       | fetch_amplifier | fetch_b64_d4_bp2_s16_r1_hot_4k_nstr_n512_p1_np512_l1_sn1         | 26            | augmented_module_library.csv#1051 |            

## Fitted Integer Templates

  template | module          | case                                                             | repeat_count | source                           
  ---------+-----------------+------------------------------------------------------------------+--------------+----------------------------------
  F1       | fetch_amplifier | fetch_b64_d4_bp1_s16_r1_cold_128k_rand_n16384_p32_np512_l1       | 12           | augmented_module_library.csv#986 
  F2       | fetch_amplifier | fetch_b64_d1_bp2_s16_r1_hot_4k_rand_n512_p1_np512_l3             | 20           | augmented_module_library.csv#428 
  F3       | fetch_amplifier | fetch_b128_d4_bp1_s16_r1_cold_128k_nstr_n16384_p32_np512_l4_sn16 | 2            | augmented_module_library.csv#1929
  F4       | hot_region_loop | hot_b64_bp2_r1_cold_128k_nstr_n16384_p32_np512_l2_sn16           | 48           | augmented_module_library.csv#31  
  F5       | hot_region_loop | hot_b64_bp4_r1_hot_4k_rand_n512_p1_np512_l2                      | 20           | augmented_module_library.csv#217 
  F6       | fetch_amplifier | fetch_b64_d2_bp1_s16_r1_hot_4k_rand_n512_p1_np512_l0             | 113          | augmented_module_library.csv#635 
  F7       | data_pressure   | dpress_a4096_r1_rand_n512_p1_np512                               | 2            | augmented_module_library.csv#7686

## Metrics

  metric             | original      | perturb | perturbed     | fitted        | fit_vs_perturbed
  -------------------+---------------+---------+---------------+---------------+-----------------
  instructions:u     | 312441.113090 | -0.93%  | 309539.762093 | 309994.223390 | +0.15%          
  br_retired:u       | 46102.583960  | -5.04%  | 43781.316851  | 44065.159000  | +0.65%          
  br_mis_pred:u      | 4433.555800   | +0.47%  | 4454.498775   | 4584.574840   | +2.92%          
  l1i_cache:u        | 94648.527840  | +9.38%  | 103530.286994 | 98125.918280  | -5.22%          
  l1i_cache_refill:u | 0.038370      | +1.83%  | 0.039072      | 0.893190      | +2185.98%       
  l1i_tlb:u          | 94648.527840  | +3.41%  | 97875.338540  | 98125.918280  | +0.26%          
  l1i_tlb_refill:u   | 0.001920      | +8.22%  | 0.002078      | 0.050810      | +2345.44%       
  l2i_cache:u        | 0.038350      | +9.62%  | 0.042038      | 0.892190      | +2022.35%       
  l2i_cache_refill:u | 0.025060      | +1.66%  | 0.025475      | 0.795940      | +3024.40%       
  l2i_tlb:u          | 0.003630      | -9.95%  | 0.003269      | 0.082330      | +2418.52%       
  l2i_tlb_refill:u   | 0.000960      | -1.89%  | 0.000942      | 0.015340      | +1528.77%       
  l1d_cache:u        | 50315.565870  | +4.38%  | 52517.542759  | 51864.017670  | -1.24%          
  l1d_cache_refill:u | 7332.951890   | -8.79%  | 6688.494234   | 6784.238600   | +1.43%          
  l1d_tlb:u          | 56039.938020  | +0.91%  | 56548.291472  | 57492.125220  | +1.67%          
  l1d_tlb_refill:u   | 299.269990    | -3.95%  | 287.443909    | 301.366400    | +4.84%          
  l2d_cache:u        | 18844.227340  | -9.78%  | 17000.908747  | 15595.116960  | -8.27%          
  l2d_cache_refill:u | 3.820790      | +0.20%  | 3.828410      | 1.248460      | -67.39%         
  l2d_tlb:u          | 299.773470    | +1.98%  | 305.694629    | 301.467600    | -1.38%          
  l2d_tlb_refill:u   | 0.047660      | -4.05%  | 0.045729      | 0.033300      | -27.18%         
  ll_cache:u         | 2.699270      | +4.40%  | 2.818039      | 0.410080      | -85.45%         
  ll_cache_miss:u    | 1.428460      | -0.62%  | 1.419553      | 0.099760      | -92.97%         
