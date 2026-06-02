# Trial 065

## Summary

- status: ok
- elapsed_seconds: 3.780
- max_abs_rel_error: 34079.625257
- mean_abs_rel_error: 2361.781332
- stable_max_abs_rel_error: 0.543753
- stable_mean_abs_rel_error: 0.173800
- stable_metric_min_predicted: 1000.0
- raw_output: `experiments/hot_fetch_combo_linearity/output/raw/trial_065.txt`

## Modules

  idx | module          | case                                                            | repeat_count | source                           
  ----+-----------------+-----------------------------------------------------------------+--------------+----------------------------------
  1   | fetch_amplifier | fetch_b64_d2_bp1_s16_r1_hot_16k_nstr_n1024_p2_np512_l1_sn1      | 100          | augmented_module_library.csv#641 
  2   | fetch_amplifier | fetch_b128_d2_bp4_s16_r1_cold_1m_nstr_n131072_p256_np512_l2_sn1 | 100          | augmented_module_library.csv#1863
  3   | hot_region_loop | hot_b64_bp4_r1_cold_1m_nstr_n131072_p256_np512_l3_sn16          | 100          | augmented_module_library.csv#295 
  4   | fetch_amplifier | fetch_b128_d1_bp2_s16_r1_cold_1m_nstr_n131072_p256_np512_l1_sn1 | 100          | augmented_module_library.csv#1439

## Predicted Sum vs Measured Combo

  metric             | predicted_sum | measured      | delta         | rel_error   
  -------------------+---------------+---------------+---------------+-------------
  instructions:u     | 944520.189000 | 954794.000000 | 10273.811000  | +1.09%      
  br_retired:u       | 190303.946000 | 192041.000000 | 1737.054000   | +0.91%      
  br_mis_pred:u      | 21592.337000  | 22219.000000  | 626.663000    | +2.90%      
  l1i_cache:u        | 366146.923000 | 382731.000000 | 16584.077000  | +4.53%      
  l1i_cache_refill:u | 0.048620      | 1657.000000   | 1656.951380   | +3407962.53%
  l1d_cache:u        | 184554.977000 | 187667.000000 | 3112.023000   | +1.69%      
  l1d_cache_refill:u | 5066.225000   | 7821.000000   | 2754.775000   | +54.38%     
  l1d_tlb:u          | 226098.407000 | 231269.000000 | 5170.593000   | +2.29%      
  l1d_tlb_refill:u   | 759.669000    | 958.000000    | 198.331000    | +26.11%     
  l2d_cache:u        | 106391.368000 | 95447.000000  | -10944.368000 | -10.29%     
  l2d_cache_refill:u | 30139.737000  | 41113.000000  | 10973.263000  | +36.41%     
  l2d_tlb:u          | 760.924000    | 989.000000    | 228.076000    | +29.97%     
  l2d_tlb_refill:u   | 0.217000      | 292.000000    | 291.783000    | +134462.21% 
  ll_cache:u         | 30132.470000  | 39462.000000  | 9329.530000   | +30.96%     
  ll_cache_miss:u    | 3404.157000   | 1847.000000   | -1557.157000  | -45.74%     
