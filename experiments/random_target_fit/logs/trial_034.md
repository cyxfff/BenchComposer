# Trial 034

## Summary

- elapsed_seconds: 18.275
- fit_feasible_continuous: False
- fit_feasible_integer: False
- integer_max_box_violation: 0.898885
- fit_vs_perturbed_max_abs_rel_error: 0.998885
- fit_vs_perturbed_rms_rel_error: 0.456759

## Random Source Templates

  template | module          | case                                                              | random_repeat | source                            | params_json
  ---------+-----------------+-------------------------------------------------------------------+---------------+-----------------------------------+------------
  S1       | itlb            | itlb_f512_l2_r1_hot_4k_rand_n512_p1_np512_l1                      | 74            | augmented_module_library.csv#6936 |            
  S2       | fetch_amplifier | fetch_b128_d2_bp2_s16_r1_hot_4k_rand_n512_p1_np512_l4             | 79            | augmented_module_library.csv#1689 |            
  S3       | fetch_amplifier | fetch_b128_d2_bp1_s16_r1_cold_128k_nstr_n16384_p32_np512_l4_sn1   | 11            | augmented_module_library.csv#1611 |            
  S4       | fetch_amplifier | fetch_b64_d1_bp1_s16_r1_cold_1m_nstr_n131072_p256_np512_l1_sn16   | 58            | augmented_module_library.csv#392  |            
  S5       | fetch_amplifier | fetch_b128_d2_bp2_s16_r1_cold_512k_nstr_n65536_p128_np512_l4_sn16 | 45            | augmented_module_library.csv#1744 |            
  S6       | fetch_amplifier | fetch_b64_d2_bp2_s16_r1_cold_512k_rand_n65536_p128_np512_l3       | 33            | augmented_module_library.csv#803  |            
  S7       | hot_region_loop | hot_b64_bp4_r1_cold_128k_nstr_n16384_p32_np512_l1_sn8             | 37            | augmented_module_library.csv#236  |            
  S8       | data_pressure   | dpress_a1024_r1_pstr_n512_p512_np1_sp65                           | 62            | augmented_module_library.csv#7667 |            

## Fitted Integer Templates

  template | module              | case                                                            | repeat_count | source                           
  ---------+---------------------+-----------------------------------------------------------------+--------------+----------------------------------
  F1       | fetch_amplifier     | fetch_b64_d4_bp1_s16_r1_cold_1m_rand_n131072_p256_np512_l1      | 544          | augmented_module_library.csv#1036
  F2       | data_pressure       | dpress_a4096_r1_pstr_n512_p512_np1_sp65                         | 8            | augmented_module_library.csv#7669
  F3       | cold_block_sequence | cold_b1000_d2_linear_cold_1m_nstr_n131072_p256_np512_l4_sn1     | 2            | augmented_module_library.csv#2396
  F4       | fetch_amplifier     | fetch_b64_d4_bp1_s16_r1_cold_1m_nstr_n131072_p256_np512_l4_sn16 | 43           | augmented_module_library.csv#1034
  F5       | fetch_amplifier     | fetch_b64_d2_bp1_s16_r1_cold_1m_nstr_n131072_p256_np512_l4_sn8  | 144          | augmented_module_library.csv#718 
  F6       | hot_region_loop     | hot_b64_bp2_r1_cold_1m_nstr_n131072_p256_np512_l0_sn1           | 238          | augmented_module_library.csv#70  
  F7       | data_pressure       | dpress_a4096_r1_rand_n512_p1_np512                              | 2            | augmented_module_library.csv#7686

## Metrics

  metric             | original       | perturb | perturbed      | fitted         | fit_vs_perturbed
  -------------------+----------------+---------+----------------+----------------+-----------------
  instructions:u     | 2011740.667979 | -2.68%  | 1957838.547512 | 1364933.757906 | -30.28%         
  br_retired:u       | 143711.102388  | -5.39%  | 135968.168738  | 166687.391806  | +22.59%         
  br_mis_pred:u      | 12969.226524   | +7.63%  | 13958.397339   | 14030.857580   | +0.52%          
  l1i_cache:u        | 415409.369380  | +2.98%  | 427803.225895  | 372470.305096  | -12.93%         
  l1i_cache_refill:u | 1981.101841    | -4.99%  | 1882.331340    | 2475.481609    | +31.51%         
  l1i_tlb:u          | 415409.369380  | -3.43%  | 401162.140350  | 372470.305096  | -7.15%          
  l1i_tlb_refill:u   | 516.476505     | +9.52%  | 565.655451     | 0.630439       | -99.89%         
  l2i_cache:u        | 1981.090726    | -4.42%  | 1893.502445    | 2475.477894    | +30.74%         
  l2i_cache_refill:u | 1980.491655    | -9.85%  | 1785.481110    | 72.792660      | -95.92%         
  l2i_tlb:u          | 516.933208     | -3.60%  | 498.335605     | 1.049087       | -99.79%         
  l2i_tlb_refill:u   | 0.419822       | -9.06%  | 0.381800       | 0.246758       | -35.37%         
  l1d_cache:u        | 220848.866549  | +3.43%  | 228427.437064  | 224084.063354  | -1.90%          
  l1d_cache_refill:u | 74274.346477   | -5.04%  | 70529.184400   | 70824.460203   | +0.42%          
  l1d_tlb:u          | 306092.714110  | -8.58%  | 279836.413437  | 304317.736335  | +8.75%          
  l1d_tlb_refill:u   | 69472.699180   | -5.21%  | 65855.773046   | 65593.676257   | -0.40%          
  l2d_cache:u        | 395824.692026  | +4.31%  | 412873.602243  | 442026.057647  | +7.06%          
  l2d_cache_refill:u | 148833.750022  | +4.53%  | 155573.109798  | 154899.550787  | -0.43%          
  l2d_tlb:u          | 69509.890737   | -8.51%  | 63594.469603   | 65657.595722   | +3.24%          
  l2d_tlb_refill:u   | 340.774562     | -1.63%  | 335.214486     | 5.487074       | -98.36%         
  ll_cache:u         | 148403.959955  | +9.67%  | 162760.156240  | 154804.999252  | -4.89%          
  ll_cache_miss:u    | 6475.713083    | -9.74%  | 5845.182718    | 5837.217213    | -0.14%          
