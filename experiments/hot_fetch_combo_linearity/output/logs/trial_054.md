# Trial 054

## Summary

- status: ok
- elapsed_seconds: 3.108
- max_abs_rel_error: 40392.087089
- mean_abs_rel_error: 2720.528373
- stable_max_abs_rel_error: 1.773907
- stable_mean_abs_rel_error: 0.437765
- stable_metric_min_predicted: 1000.0
- raw_output: `experiments/hot_fetch_combo_linearity/output/raw/trial_054.txt`

## Modules

  idx | module          | case                                                   | repeat_count | source                          
  ----+-----------------+--------------------------------------------------------+--------------+---------------------------------
  1   | hot_region_loop | hot_b64_bp3_r1_cold_128k_nstr_n16384_p32_np512_l1_sn1  | 100          | augmented_module_library.csv#129
  2   | hot_region_loop | hot_b64_bp4_r1_hot_4k_nstr_n512_p1_np512_l3_sn1        | 100          | augmented_module_library.csv#213
  3   | hot_region_loop | hot_b64_bp3_r1_cold_512k_nstr_n65536_p128_np512_l3_sn4 | 100          | augmented_module_library.csv#163
  4   | hot_region_loop | hot_b64_bp3_r1_cold_1m_nstr_n131072_p256_np512_l1_sn8  | 100          | augmented_module_library.csv#181

## Predicted Sum vs Measured Combo

  metric             | predicted_sum | measured      | delta        | rel_error   
  -------------------+---------------+---------------+--------------+-------------
  instructions:u     | 483220.339000 | 493595.000000 | 10374.661000 | +2.15%      
  br_retired:u       | 88803.983000  | 90556.000000  | 1752.017000  | +1.97%      
  br_mis_pred:u      | 47.129000     | 483.000000    | 435.871000   | +924.85%    
  l1i_cache:u        | 64746.923000  | 70067.000000  | 5320.077000  | +8.22%      
  l1i_cache_refill:u | 0.029510      | 1192.000000   | 1191.970490  | +4039208.71%
  l1d_cache:u        | 59415.699000  | 62482.000000  | 3066.301000  | +5.16%      
  l1d_cache_refill:u | 2248.558000   | 2644.000000   | 395.442000   | +17.59%     
  l1d_tlb:u          | 60533.099000  | 65249.000000  | 4715.901000  | +7.79%      
  l1d_tlb_refill:u   | 332.745000    | 507.000000    | 174.255000   | +52.37%     
  l2d_cache:u        | 84573.965000  | 75958.000000  | -8615.965000 | -10.19%     
  l2d_cache_refill:u | 7427.790000   | 20604.000000  | 13176.210000 | +177.39%    
  l2d_tlb:u          | 332.848000    | 539.000000    | 206.152000   | +61.94%     
  l2d_tlb_refill:u   | 0.382000      | 150.000000    | 149.618000   | +39167.02%  
  ll_cache:u         | 7424.035000   | 19565.000000  | 12140.965000 | +163.54%    
  ll_cache_miss:u    | 99.290000     | 1076.000000   | 976.710000   | +983.69%    
