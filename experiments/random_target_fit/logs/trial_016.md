# Trial 016

## Summary

- elapsed_seconds: 9.610
- fit_feasible_continuous: False
- fit_feasible_integer: False
- integer_max_box_violation: 0.899821
- fit_vs_perturbed_max_abs_rel_error: 0.999821
- fit_vs_perturbed_rms_rel_error: 0.522279

## Random Source Templates

  template | module          | case                                                             | random_repeat | source                            | params_json
  ---------+-----------------+------------------------------------------------------------------+---------------+-----------------------------------+------------
  S1       | data_pressure   | dpress_a1024_r1_pstr_n512_p512_np1_sp65                          | 38            | augmented_module_library.csv#7667 |            
  S2       | fetch_amplifier | fetch_b64_d4_bp1_s16_r1_cold_128k_nstr_n16384_p32_np512_l1_sn1   | 46            | augmented_module_library.csv#969  |            
  S3       | branch_pressure | bpress_b64_bp4_a512_r1_lin_n512_p1_np512                         | 68            | augmented_module_library.csv#7693 |            
  S4       | fetch_amplifier | fetch_b128_d4_bp4_s16_r1_cold_1m_rand_n131072_p256_np512_l1      | 18            | augmented_module_library.csv#2191 |            
  S5       | fetch_amplifier | fetch_b64_d1_bp4_s16_r1_cold_512k_nstr_n65536_p128_np512_l1_sn16 | 12            | augmented_module_library.csv#577  |            
  S6       | fetch_amplifier | fetch_b128_d2_bp4_s16_r1_cold_128k_nstr_n16384_p32_np512_l2_sn16 | 77            | augmented_module_library.csv#1816 |            
  S7       | fetch_amplifier | fetch_b64_d2_bp1_s16_r1_cold_1m_nstr_n131072_p256_np512_l1_sn1   | 13            | augmented_module_library.csv#704  |            
  S8       | fetch_amplifier | fetch_b64_d4_bp2_s16_r1_cold_1m_nstr_n131072_p256_np512_l2_sn16  | 66            | augmented_module_library.csv#1131 |            

## Fitted Integer Templates

  template | module          | case                                                       | repeat_count | source                           
  ---------+-----------------+------------------------------------------------------------+--------------+----------------------------------
  F1       | fetch_amplifier | fetch_b64_d2_bp4_s16_r1_cold_1m_rand_n131072_p256_np512_l3 | 257          | augmented_module_library.csv#933 
  F2       | hot_region_loop | hot_b64_bp3_r1_cold_1m_nstr_n131072_p256_np512_l4_sn16     | 110          | augmented_module_library.csv#194 
  F3       | data_pressure   | dpress_a4096_r1_lin_n512_p1_np512                          | 7            | augmented_module_library.csv#7685

## Metrics

  metric             | original      | perturb | perturbed     | fitted        | fit_vs_perturbed
  -------------------+---------------+---------+---------------+---------------+-----------------
  instructions:u     | 625566.387333 | +4.45%  | 653393.683649 | 591119.492340 | -9.53%          
  br_retired:u       | 123645.463962 | -3.35%  | 119506.881701 | 124269.675380 | +3.99%          
  br_mis_pred:u      | 8139.227797   | +3.00%  | 8383.048561   | 7716.383820   | -7.95%          
  l1i_cache:u        | 186378.154839 | +9.02%  | 203194.853387 | 182866.756440 | -10.00%         
  l1i_cache_refill:u | 6.253010      | -3.04%  | 6.063083      | 0.897700      | -85.19%         
  l1i_tlb:u          | 186378.154839 | -7.38%  | 172620.424188 | 182866.756440 | +5.94%          
  l1i_tlb_refill:u   | 0.524108      | +0.26%  | 0.525474      | 0.051870      | -90.13%         
  l2i_cache:u        | 6.242999      | -7.22%  | 5.792146      | 0.896670      | -84.52%         
  l2i_cache_refill:u | 6.047595      | +1.96%  | 6.166342      | 0.755870      | -87.74%         
  l2i_tlb:u          | 1.034174      | +4.44%  | 1.080098      | 0.091140      | -91.56%         
  l2i_tlb_refill:u   | 0.443499      | +1.94%  | 0.452089      | 0.043550      | -90.37%         
  l1d_cache:u        | 159111.478377 | -0.21%  | 158778.301973 | 155711.265290 | -1.93%          
  l1d_cache_refill:u | 51529.228451  | -0.14%  | 51459.502068  | 50353.192800  | -2.15%          
  l1d_tlb:u          | 207489.149699 | -6.06%  | 194922.764871 | 209833.351650 | +7.65%          
  l1d_tlb_refill:u   | 42083.052970  | -0.12%  | 42033.212765  | 45056.850200  | +7.19%          
  l2d_cache:u        | 262823.690181 | -2.24%  | 256933.801874 | 275438.813540 | +7.20%          
  l2d_cache_refill:u | 94447.277472  | +4.31%  | 98517.937797  | 96408.957260  | -2.14%          
  l2d_tlb:u          | 42112.915619  | +3.60%  | 43627.775571  | 45089.814750  | +3.35%          
  l2d_tlb_refill:u   | 211.336899    | +3.85%  | 219.477503    | 0.039290      | -99.98%         
  ll_cache:u         | 94138.864847  | +5.66%  | 99471.133458  | 96393.376720  | -3.09%          
  ll_cache_miss:u    | 2744.141820   | -3.08%  | 2659.522806   | 2566.684170   | -3.49%          
