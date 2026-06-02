# Trial 006

## Summary

- elapsed_seconds: 16.777
- fit_feasible_continuous: False
- fit_feasible_integer: False
- integer_max_box_violation: 0.898988
- fit_vs_perturbed_max_abs_rel_error: 0.998988
- fit_vs_perturbed_rms_rel_error: 0.655991

## Random Source Templates

  template | module          | case                                                            | random_repeat | source                            | params_json
  ---------+-----------------+-----------------------------------------------------------------+---------------+-----------------------------------+------------
  S1       | fetch_amplifier | fetch_b64_d4_bp2_s16_r1_cold_1m_nstr_n131072_p256_np512_l2_sn16 | 17            | augmented_module_library.csv#1131 |            
  S2       | fetch_amplifier | fetch_b64_d1_bp4_s16_r1_cold_1m_nstr_n131072_p256_np512_l2_sn1  | 32            | augmented_module_library.csv#603  |            
  S3       | itlb            | itlb_f1024_l2_r1_cold_128k_nstr_n16384_p32_np512_l0_sn8         | 30            | augmented_module_library.csv#7162 |            
  S4       | fetch_amplifier | fetch_b64_d1_bp4_s16_r1_dtlb_128m_pstr_n32768_p32768_np1_l1_sp1 | 65            | augmented_module_library.csv#621  |            

## Fitted Integer Templates

  template | module              | case                                                     | repeat_count | source                           
  ---------+---------------------+----------------------------------------------------------+--------------+----------------------------------
  F1       | cold_block_sequence | cold_b1000_d1_linear_dtlb_128m_rand_n32768_p32768_np1_l1 | 7            | augmented_module_library.csv#2306
  F2       | hot_region_loop     | hot_b64_bp4_r1_cold_512k_nstr_n65536_p128_np512_l1_sn8   | 89           | augmented_module_library.csv#261 

## Metrics

  metric             | original       | perturb | perturbed      | fitted        | fit_vs_perturbed
  -------------------+----------------+---------+----------------+---------------+-----------------
  instructions:u     | 1188025.406874 | +5.41%  | 1252269.658312 | 298157.013790 | -76.19%         
  br_retired:u       | 79521.597326   | -5.91%  | 74823.099189   | 45109.348503  | -39.71%         
  br_mis_pred:u      | 6134.679610    | +7.75%  | 6609.955786    | 7002.995661   | +5.95%          
  l1i_cache:u        | 214836.164174  | +0.76%  | 216463.459024  | 133216.838161 | -38.46%         
  l1i_cache_refill:u | 4078.173032    | +6.83%  | 4356.701271    | 7374.650304   | +69.27%         
  l1i_tlb:u          | 214836.164174  | -6.35%  | 201190.398047  | 133216.838161 | -33.79%         
  l1i_tlb_refill:u   | 1026.023894    | +2.71%  | 1053.869966    | 1.066452      | -99.90%         
  l2i_cache:u        | 4078.170501    | -1.56%  | 4014.407647    | 7374.641065   | +83.70%         
  l2i_cache_refill:u | 4078.070482    | +6.65%  | 4349.176709    | 411.929656    | -90.53%         
  l2i_tlb:u          | 1026.062898    | +0.79%  | 1034.152025    | 1.458251      | -99.86%         
  l2i_tlb_refill:u   | 9.545055       | -1.88%  | 9.365902       | 0.145348      | -98.45%         
  l1d_cache:u        | 46450.209835   | -3.61%  | 44773.527870   | 56651.691163  | +26.53%         
  l1d_cache_refill:u | 4874.863376    | -7.25%  | 4521.352053    | 7679.538777   | +69.85%         
  l1d_tlb:u          | 74795.127557   | -1.81%  | 73439.915613   | 87795.481777  | +19.55%         
  l1d_tlb_refill:u   | 4506.284813    | +6.36%  | 4792.858511    | 7204.971527   | +50.33%         
  l2d_cache:u        | 156444.200256  | -6.93%  | 145609.545108  | 71116.031696  | -51.16%         
  l2d_cache_refill:u | 135739.199880  | -0.89%  | 134526.725519  | 20732.583466  | -84.59%         
  l2d_tlb:u          | 4602.865575    | +7.17%  | 4932.861389    | 7225.479987   | +46.48%         
  l2d_tlb_refill:u   | 4173.692427    | +7.90%  | 4503.232679    | 7053.126393   | +56.62%         
  ll_cache:u         | 13792.120470   | +9.41%  | 15090.196417   | 18656.350821  | +23.63%         
  ll_cache_miss:u    | 9463.298571    | -6.17%  | 8879.619387    | 16033.635524  | +80.57%         
