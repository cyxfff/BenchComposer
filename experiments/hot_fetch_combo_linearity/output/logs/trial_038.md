# Trial 038

## Summary

- status: ok
- elapsed_seconds: 2.990
- max_abs_rel_error: 2019.437649
- mean_abs_rel_error: 160.681521
- stable_max_abs_rel_error: 0.527168
- stable_mean_abs_rel_error: 0.132037
- stable_metric_min_predicted: 1000.0
- raw_output: `experiments/hot_fetch_combo_linearity/output/raw/trial_038.txt`

## Modules

  idx | module          | case                                                            | repeat_count | source                           
  ----+-----------------+-----------------------------------------------------------------+--------------+----------------------------------
  1   | fetch_pressure  | fpress_b128_d1_bp4_s16_a512_r1_lin_n512_p1_np512                | 100          | augmented_module_library.csv#7698
  2   | fetch_amplifier | fetch_b128_d1_bp4_s16_r1_cold_1m_nstr_n131072_p256_np512_l4_sn8 | 100          | augmented_module_library.csv#1558
  3   | fetch_amplifier | fetch_b64_d2_bp4_s16_r1_hot_4k_rand_n512_p1_np512_l2            | 100          | augmented_module_library.csv#847 
  4   | hot_region_loop | hot_b64_bp2_r1_cold_128k_nstr_n16384_p32_np512_l2_sn16          | 100          | augmented_module_library.csv#31  

## Predicted Sum vs Measured Combo

  metric             | predicted_sum  | measured       | delta        | rel_error  
  -------------------+----------------+----------------+--------------+------------
  instructions:u     | 1079428.631587 | 1089254.000000 | 9825.368413  | +0.91%     
  br_retired:u       | 235203.347786  | 236850.000000  | 1646.652214  | +0.70%     
  br_mis_pred:u      | 27863.684931   | 29599.000000   | 1735.315069  | +6.23%     
  l1i_cache:u        | 427194.950295  | 470298.000000  | 43103.049705 | +10.09%    
  l1i_cache_refill:u | 0.833483       | 1684.000000    | 1683.166517  | +201943.76%
  l1d_cache:u        | 281899.671080  | 283637.000000  | 1737.328920  | +0.62%     
  l1d_cache_refill:u | 18038.110327   | 8529.000000    | -9509.110327 | -52.72%    
  l1d_tlb:u          | 361038.745400  | 365519.000000  | 4480.254600  | +1.24%     
  l1d_tlb_refill:u   | 1456.104815    | 1651.000000    | 194.895185   | +13.38%    
  l2d_cache:u        | 236705.670355  | 263490.000000  | 26784.329645 | +11.32%    
  l2d_cache_refill:u | 43130.782442   | 53586.000000   | 10455.217558 | +24.24%    
  l2d_tlb:u          | 1484.594712    | 1727.000000    | 242.405288   | +16.33%    
  l2d_tlb_refill:u   | 0.841650       | 328.000000     | 327.158350   | +38871.05% 
  ll_cache:u         | 43044.432348   | 51943.000000   | 8898.567652  | +20.67%    
  ll_cache_miss:u    | 594.533786     | 886.000000     | 291.466214   | +49.02%    
