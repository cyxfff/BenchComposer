# Trial 046

## Summary

- status: ok
- elapsed_seconds: 3.289
- max_abs_rel_error: 36330.891794
- mean_abs_rel_error: 2454.407093
- stable_max_abs_rel_error: 1.259080
- stable_mean_abs_rel_error: 0.288944
- stable_metric_min_predicted: 1000.0
- raw_output: `experiments/hot_fetch_combo_linearity/output/raw/trial_046.txt`

## Modules

  idx | module          | case                                                            | repeat_count | source                          
  ----+-----------------+-----------------------------------------------------------------+--------------+---------------------------------
  1   | hot_region_loop | hot_b64_bp3_r1_cold_512k_nstr_n65536_p128_np512_l4_sn16         | 100          | augmented_module_library.csv#169
  2   | hot_region_loop | hot_b64_bp2_r1_cold_1m_nstr_n131072_p256_np512_l2_sn8           | 100          | augmented_module_library.csv#80 
  3   | hot_region_loop | hot_b64_bp2_r1_hot_4k_nstr_n512_p1_np512_l3_sn1                 | 100          | augmented_module_library.csv#3  
  4   | fetch_amplifier | fetch_b64_d1_bp1_s16_r1_cold_512k_nstr_n65536_p128_np512_l3_sn4 | 100          | augmented_module_library.csv#373

## Predicted Sum vs Measured Combo

  metric             | predicted_sum | measured      | delta        | rel_error   
  -------------------+---------------+---------------+--------------+-------------
  instructions:u     | 578320.595127 | 588584.000000 | 10263.404873 | +1.77%      
  br_retired:u       | 75704.022054  | 77439.000000  | 1734.977946  | +2.29%      
  br_mis_pred:u      | 6047.884320   | 6996.000000   | 948.115680   | +15.68%     
  l1i_cache:u        | 138934.371998 | 148249.000000 | 9314.628002  | +6.70%      
  l1i_cache_refill:u | 0.035341      | 1284.000000   | 1283.964659  | +3633089.18%
  l1d_cache:u        | 117548.259850 | 120313.000000 | 2764.740150  | +2.35%      
  l1d_cache_refill:u | 6573.195544   | 8212.000000   | 1638.804456  | +24.93%     
  l1d_tlb:u          | 138368.953497 | 143572.000000 | 5203.046503  | +3.76%      
  l1d_tlb_refill:u   | 1345.930375   | 1528.000000   | 182.069625   | +13.53%     
  l2d_cache:u        | 224025.012743 | 217179.000000 | -6846.012743 | -3.06%      
  l2d_cache_refill:u | 23301.082034  | 52639.000000  | 29337.917966 | +125.91%    
  l2d_tlb:u          | 1357.090847   | 1566.000000   | 208.909153   | +15.39%     
  l2d_tlb_refill:u   | 0.601088      | 290.000000    | 289.398912   | +48145.83%  
  ll_cache:u         | 23294.144710  | 51446.000000  | 28151.855290 | +120.85%    
  ll_cache_miss:u    | 3357.911797   | 2035.000000   | -1322.911797 | -39.40%     
