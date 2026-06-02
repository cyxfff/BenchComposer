# Trial 004

## Summary

- status: ok
- elapsed_seconds: 2.802
- max_abs_rel_error: 40200.179327
- mean_abs_rel_error: 2746.583831
- stable_max_abs_rel_error: 0.814271
- stable_mean_abs_rel_error: 0.235636
- stable_metric_min_predicted: 1000.0
- raw_output: `experiments/hot_fetch_combo_linearity/output/raw/trial_004.txt`

## Modules

  idx | module          | case                                                   | repeat_count | source                          
  ----+-----------------+--------------------------------------------------------+--------------+---------------------------------
  1   | hot_region_loop | hot_b64_bp4_r1_cold_512k_rand_n65536_p128_np512_l0     | 5000         | augmented_module_library.csv#275
  2   | hot_region_loop | hot_b64_bp3_r1_cold_512k_nstr_n65536_p128_np512_l0_sn4 | 100          | augmented_module_library.csv#151
  3   | hot_region_loop | hot_b64_bp4_r1_cold_1m_nstr_n131072_p256_np512_l0_sn4  | 100          | augmented_module_library.csv#281
  4   | hot_region_loop | hot_b64_bp4_r1_cold_1m_nstr_n131072_p256_np512_l3_sn16 | 100          | augmented_module_library.csv#295

## Predicted Sum vs Measured Combo

  metric             | predicted_sum  | measured       | delta         | rel_error   
  -------------------+----------------+----------------+---------------+-------------
  instructions:u     | 5639469.097000 | 5571395.000000 | -68074.097000 | -1.21%      
  br_retired:u       | 1403852.725000 | 1385965.000000 | -17887.725000 | -1.27%      
  br_mis_pred:u      | 2584.405000    | 480.000000     | -2104.405000  | -81.43%     
  l1i_cache:u        | 777079.842000  | 726380.000000  | -50699.842000 | -6.52%      
  l1i_cache_refill:u | 0.028830       | 1159.000000    | 1158.971170   | +4020017.93%
  l1d_cache:u        | 90578.392000   | 57901.000000   | -32677.392000 | -36.08%     
  l1d_cache_refill:u | 3539.001000    | 4411.000000    | 871.999000    | +24.64%     
  l1d_tlb:u          | 93710.815000   | 61277.000000   | -32433.815000 | -34.61%     
  l1d_tlb_refill:u   | 680.717000     | 848.000000     | 167.283000    | +24.57%     
  l2d_cache:u        | 92826.329000   | 97839.000000   | 5012.671000   | +5.40%      
  l2d_cache_refill:u | 26391.916000   | 35549.000000   | 9157.084000   | +34.70%     
  l2d_tlb:u          | 682.006000     | 886.000000     | 203.994000    | +29.91%     
  l2d_tlb_refill:u   | 0.281000       | 280.000000     | 279.719000    | +99544.13%  
  ll_cache:u         | 26364.931000   | 34563.000000   | 8198.069000   | +31.09%     
  ll_cache_miss:u    | 3380.020000    | 3304.000000    | -76.020000    | -2.25%      
