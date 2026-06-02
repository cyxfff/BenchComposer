# Trial 014

## Summary

- elapsed_seconds: 14.990
- fit_feasible_continuous: False
- fit_feasible_integer: False
- integer_max_box_violation: 0.900000
- fit_vs_perturbed_max_abs_rel_error: 1.000000
- fit_vs_perturbed_rms_rel_error: 0.823623

## Random Source Templates

  template | module          | case                                                             | random_repeat | source                            | params_json
  ---------+-----------------+------------------------------------------------------------------+---------------+-----------------------------------+------------
  S1       | fetch_amplifier | fetch_b64_d4_bp1_s16_r1_cold_128k_nstr_n16384_p32_np512_l3_sn1   | 67            | augmented_module_library.csv#977  |            
  S2       | itlb            | itlb_f512_l1_r1_dtlb_128m_pstr_n32768_p32768_np1_l3_sp1          | 79            | augmented_module_library.csv#6923 |            
  S3       | hot_region_loop | hot_b64_bp4_r1_cold_512k_nstr_n65536_p128_np512_l4_sn1           | 56            | augmented_module_library.csv#271  |            
  S4       | fetch_amplifier | fetch_b128_d2_bp1_s16_r1_cold_128k_nstr_n16384_p32_np512_l3_sn1  | 73            | augmented_module_library.csv#1607 |            
  S5       | itlb            | itlb_f512_l2_r1_hot_4k_rand_n512_p1_np512_l3                     | 77            | augmented_module_library.csv#6938 |            
  S6       | hot_region_loop | hot_b64_bp2_r1_cold_128k_rand_n16384_p32_np512_l4                | 75            | augmented_module_library.csv#44   |            
  S7       | fetch_amplifier | fetch_b128_d1_bp2_s16_r1_cold_128k_nstr_n16384_p32_np512_l1_sn16 | 19            | augmented_module_library.csv#1392 |            

## Fitted Integer Templates

  template | module          | case                                                        | repeat_count | source                           
  ---------+-----------------+-------------------------------------------------------------+--------------+----------------------------------
  F1       | fetch_amplifier | fetch_b128_d4_bp2_s16_r1_cold_128k_rand_n16384_p32_np512_l1 | 157          | augmented_module_library.csv#2036

## Metrics

  metric             | original       | perturb | perturbed      | fitted        | fit_vs_perturbed
  -------------------+----------------+---------+----------------+---------------+-----------------
  instructions:u     | 2848455.427607 | -6.27%  | 2669792.314089 | 404286.586952 | -84.86%         
  br_retired:u       | 160362.718806  | -9.74%  | 144738.085179  | 72065.272579  | -50.21%         
  br_mis_pred:u      | 7905.001284    | +8.88%  | 8606.731012    | 4848.176919   | -43.67%         
  l1i_cache:u        | 456881.742688  | +1.23%  | 462504.508005  | 114404.059531 | -75.26%         
  l1i_cache_refill:u | 3480.922296    | -0.78%  | 3453.826976    | 2.350313      | -99.93%         
  l1i_tlb:u          | 456881.742688  | -9.85%  | 411862.189319  | 114404.059531 | -72.22%         
  l1i_tlb_refill:u   | 1034.022043    | -3.92%  | 993.469364     | 0.000684      | -100.00%        
  l2i_cache:u        | 3480.922885    | -1.29%  | 3436.186585    | 2.352599      | -99.93%         
  l2i_cache_refill:u | 3427.507447    | +1.71%  | 3486.249209    | 1.742158      | -99.95%         
  l2i_tlb:u          | 1034.620743    | -1.61%  | 1017.991712    | 0.001354      | -100.00%        
  l2i_tlb_refill:u   | 475.130125     | +6.20%  | 504.610992     | 0.000204      | -100.00%        
  l1d_cache:u        | 123663.480969  | -7.51%  | 114371.833337  | 48201.119397  | -57.86%         
  l1d_cache_refill:u | 12302.297621   | +2.05%  | 12554.255277   | 9579.912742   | -23.69%         
  l1d_tlb:u          | 134154.895622  | -5.09%  | 127320.956144  | 50888.757288  | -60.03%         
  l1d_tlb_refill:u   | 1313.025226    | -6.36%  | 1229.504893    | 7.839289      | -99.36%         
  l2d_cache:u        | 41968.271593   | +5.37%  | 44222.947940   | 22122.118494  | -49.98%         
  l2d_cache_refill:u | 595.439730     | +4.47%  | 622.049407     | 0.051245      | -99.99%         
  l2d_tlb:u          | 1316.755302    | +7.94%  | 1421.307428    | 1231.003917   | -13.39%         
  l2d_tlb_refill:u   | 0.235597       | +4.46%  | 0.246114       | 0.000204      | -99.92%         
  ll_cache:u         | 593.249089     | +1.97%  | 604.964793     | 0.039231      | -99.99%         
  ll_cache_miss:u    | 7.811320       | +5.51%  | 8.241860       | 0.024975      | -99.70%         
