# Trial 067

## Summary

- status: ok
- elapsed_seconds: 2.682
- max_abs_rel_error: 30720.282280
- mean_abs_rel_error: 2050.708669
- stable_max_abs_rel_error: 0.991706
- stable_mean_abs_rel_error: 0.111229
- stable_metric_min_predicted: 1000.0
- raw_output: `experiments/hot_fetch_combo_linearity/output/raw/trial_067.txt`

## Modules

  idx | module          | case                                                            | repeat_count | source                           
  ----+-----------------+-----------------------------------------------------------------+--------------+----------------------------------
  1   | hot_region_loop | hot_b64_bp2_r1_cold_512k_nstr_n65536_p128_np512_l4_sn16         | 5000         | augmented_module_library.csv#64  
  2   | fetch_amplifier | fetch_b128_d2_bp4_s16_r1_cold_128k_nstr_n16384_p32_np512_l0_sn8 | 100          | augmented_module_library.csv#1807
  3   | hot_region_loop | hot_b64_bp2_r1_cold_512k_nstr_n65536_p128_np512_l0_sn16         | 100          | augmented_module_library.csv#48  
  4   | hot_region_loop | hot_b64_bp2_r1_cold_128k_rand_n16384_p32_np512_l2               | 100          | augmented_module_library.csv#42  

## Predicted Sum vs Measured Combo

  metric             | predicted_sum  | measured       | delta          | rel_error   
  -------------------+----------------+----------------+----------------+-------------
  instructions:u     | 7184967.312000 | 7117243.000000 | -67724.312000  | -0.94%      
  br_retired:u       | 815552.239000  | 797708.000000  | -17844.239000  | -2.19%      
  br_mis_pred:u      | 6067.335000    | 6976.000000    | 908.665000     | +14.98%     
  l1i_cache:u        | 1025335.904000 | 1014819.000000 | -10516.904000  | -1.03%      
  l1i_cache_refill:u | 0.044920       | 1380.000000    | 1379.955080    | +3072028.23%
  l1d_cache:u        | 1429802.724000 | 1398528.000000 | -31274.724000  | -2.19%      
  l1d_cache_refill:u | 193415.599000  | 223411.000000  | 29995.401000   | +15.51%     
  l1d_tlb:u          | 1509888.871000 | 1486401.000000 | -23487.871000  | -1.56%      
  l1d_tlb_refill:u   | 45803.343000   | 45976.000000   | 172.657000     | +0.38%      
  l2d_cache:u        | 5774262.814000 | 5708172.000000 | -66090.814000  | -1.14%      
  l2d_cache_refill:u | 535401.668000  | 523690.000000  | -11711.668000  | -2.19%      
  l2d_tlb:u          | 45867.365000   | 46298.000000   | 430.635000     | +0.94%      
  l2d_tlb_refill:u   | 1.629000       | 65.000000      | 63.371000      | +3890.18%   
  ll_cache:u         | 535295.034000  | 522474.000000  | -12821.034000  | -2.40%      
  ll_cache_miss:u    | 138537.955000  | 1149.000000    | -137388.955000 | -99.17%     
