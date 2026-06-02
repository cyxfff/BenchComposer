# Trial 074

## Summary

- status: ok
- elapsed_seconds: 2.982
- max_abs_rel_error: 12842.177663
- mean_abs_rel_error: 856.189391
- stable_max_abs_rel_error: 0.150370
- stable_mean_abs_rel_error: 0.047371
- stable_metric_min_predicted: 1000.0
- raw_output: `experiments/hot_fetch_combo_linearity/output/raw/trial_074.txt`

## Modules

  idx | module          | case                                                            | repeat_count | source                           
  ----+-----------------+-----------------------------------------------------------------+--------------+----------------------------------
  1   | hot_region_loop | hot_b64_bp2_r1_cold_512k_rand_n65536_p128_np512_l0              | 100          | augmented_module_library.csv#65  
  2   | hot_region_loop | hot_b64_bp2_r1_cold_1m_nstr_n131072_p256_np512_l0_sn4           | 100          | augmented_module_library.csv#71  
  3   | hot_region_loop | hot_b64_bp4_r1_dtlb_128m_pstr_n32768_p32768_np1_l4_sp1          | 100          | augmented_module_library.csv#309 
  4   | fetch_amplifier | fetch_b128_d4_bp1_s16_r1_cold_1m_nstr_n131072_p256_np512_l4_sn1 | 100          | augmented_module_library.csv#1976

## Predicted Sum vs Measured Combo

  metric             | predicted_sum | measured      | delta        | rel_error   
  -------------------+---------------+---------------+--------------+-------------
  instructions:u     | 641533.547844 | 652138.000000 | 10604.452156 | +1.65%      
  br_retired:u       | 87706.555698  | 89480.000000  | 1773.444302  | +2.02%      
  br_mis_pred:u      | 3148.777472   | 3605.000000   | 456.222528   | +14.49%     
  l1i_cache:u        | 124685.884788 | 128784.000000 | 4098.115212  | +3.29%      
  l1i_cache_refill:u | 0.117105      | 1504.000000   | 1503.882895  | +1284217.77%
  l1d_cache:u        | 99624.853741  | 102486.000000 | 2861.146259  | +2.87%      
  l1d_cache_refill:u | 26871.014107  | 27225.000000  | 353.985893   | +1.32%      
  l1d_tlb:u          | 154397.818444 | 157141.000000 | 2743.181556  | +1.78%      
  l1d_tlb_refill:u   | 26103.776632  | 26163.000000  | 59.223368    | +0.23%      
  l2d_cache:u        | 153779.241363 | 159423.000000 | 5643.758637  | +3.67%      
  l2d_cache_refill:u | 56999.040393  | 65570.000000  | 8570.959607  | +15.04%     
  l2d_tlb:u          | 26171.501431  | 26203.000000  | 31.498569    | +0.12%      
  l2d_tlb_refill:u   | 25681.525083  | 25796.000000  | 114.474917   | +0.45%      
  ll_cache:u         | 56737.966345  | 61101.000000  | 4363.033655  | +7.69%      
  ll_cache_miss:u    | 48361.243437  | 54026.000000  | 5664.756563  | +11.71%     
