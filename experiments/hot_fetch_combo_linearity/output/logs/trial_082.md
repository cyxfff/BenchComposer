# Trial 082

## Summary

- status: ok
- elapsed_seconds: 2.957
- max_abs_rel_error: 36014.727392
- mean_abs_rel_error: 2436.061621
- stable_max_abs_rel_error: 2.208292
- stable_mean_abs_rel_error: 0.414210
- stable_metric_min_predicted: 1000.0
- raw_output: `experiments/hot_fetch_combo_linearity/output/raw/trial_082.txt`

## Modules

  idx | module          | case                                                        | repeat_count | source                          
  ----+-----------------+-------------------------------------------------------------+--------------+---------------------------------
  1   | hot_region_loop | hot_b64_bp3_r1_cold_512k_rand_n65536_p128_np512_l3          | 100          | augmented_module_library.csv#173
  2   | fetch_amplifier | fetch_b64_d2_bp1_s16_r1_cold_512k_rand_n65536_p128_np512_l1 | 100          | augmented_module_library.csv#696
  3   | hot_region_loop | hot_b64_bp3_r1_cold_128k_nstr_n16384_p32_np512_l4_sn8       | 100          | augmented_module_library.csv#143
  4   | hot_region_loop | hot_b64_bp3_r1_cold_128k_rand_n16384_p32_np512_l4           | 100          | augmented_module_library.csv#149

## Predicted Sum vs Measured Combo

  metric             | predicted_sum | measured      | delta        | rel_error   
  -------------------+---------------+---------------+--------------+-------------
  instructions:u     | 543120.329000 | 553327.000000 | 10206.671000 | +1.88%      
  br_retired:u       | 82103.976000  | 83825.000000  | 1721.024000  | +2.10%      
  br_mis_pred:u      | 3007.725000   | 3785.000000   | 777.275000   | +25.84%     
  l1i_cache:u        | 112835.432000 | 125183.000000 | 12347.568000 | +10.94%     
  l1i_cache_refill:u | 0.038150      | 1374.000000   | 1373.961850  | +3601472.74%
  l1d_cache:u        | 101019.358000 | 103940.000000 | 2920.642000  | +2.89%      
  l1d_cache_refill:u | 35292.499000  | 35633.000000  | 340.501000   | +0.96%      
  l1d_tlb:u          | 128361.729000 | 131536.000000 | 3174.271000  | +2.47%      
  l1d_tlb_refill:u   | 22132.782000  | 21897.000000  | -235.782000  | -1.07%      
  l2d_cache:u        | 168804.165000 | 200508.000000 | 31703.835000 | +18.78%     
  l2d_cache_refill:u | 9171.859000   | 29426.000000  | 20254.141000 | +220.83%    
  l2d_tlb:u          | 22155.239000  | 21943.000000  | -212.239000  | -0.96%      
  l2d_tlb_refill:u   | 0.269000      | 140.000000    | 139.731000   | +51944.61%  
  ll_cache:u         | 9169.137000   | 28271.000000  | 19101.863000 | +208.33%    
  ll_cache_miss:u    | 304.643000    | 847.000000    | 542.357000   | +178.03%    
