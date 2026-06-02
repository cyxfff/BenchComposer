# Trial 008

## Summary

- status: ok
- elapsed_seconds: 2.988
- max_abs_rel_error: 9158.322121
- mean_abs_rel_error: 619.080450
- stable_max_abs_rel_error: 0.548459
- stable_mean_abs_rel_error: 0.105208
- stable_metric_min_predicted: 1000.0
- raw_output: `experiments/hot_fetch_combo_linearity/output/raw/trial_008.txt`

## Modules

  idx | module          | case                                                    | repeat_count | source                          
  ----+-----------------+---------------------------------------------------------+--------------+---------------------------------
  1   | hot_region_loop | hot_b64_bp2_r1_dtlb_128m_rand_n32768_p32768_np1_l4      | 100          | augmented_module_library.csv#104
  2   | hot_region_loop | hot_b64_bp2_r1_cold_128k_nstr_n16384_p32_np512_l4_sn4   | 100          | augmented_module_library.csv#37 
  3   | hot_region_loop | hot_b64_bp4_r1_cold_512k_nstr_n65536_p128_np512_l1_sn16 | 100          | augmented_module_library.csv#262
  4   | hot_region_loop | hot_b64_bp2_r1_cold_512k_nstr_n65536_p128_np512_l4_sn4  | 100          | augmented_module_library.csv#62 

## Predicted Sum vs Measured Combo

  metric             | predicted_sum | measured      | delta        | rel_error  
  -------------------+---------------+---------------+--------------+------------
  instructions:u     | 515237.084145 | 525823.000000 | 10585.915855 | +2.05%     
  br_retired:u       | 69607.242582  | 71381.000000  | 1773.757418  | +2.55%     
  br_mis_pred:u      | 3.348575      | 427.000000    | 423.651425   | +12651.69% 
  l1i_cache:u        | 68112.764104  | 74314.000000  | 6201.235896  | +9.10%     
  l1i_cache_refill:u | 0.127302      | 1166.000000   | 1165.872698  | +915832.21%
  l1d_cache:u        | 91224.659672  | 94558.000000  | 3333.340328  | +3.65%     
  l1d_cache_refill:u | 30697.207026  | 31131.000000  | 433.792974   | +1.41%     
  l1d_tlb:u          | 146202.862953 | 150886.000000 | 4683.137047  | +3.20%     
  l1d_tlb_refill:u   | 26656.905069  | 26806.000000  | 149.094931   | +0.56%     
  l2d_cache:u        | 285234.617146 | 287352.000000 | 2117.382854  | +0.74%     
  l2d_cache_refill:u | 59006.390826  | 91369.000000  | 32362.609174 | +54.85%    
  l2d_tlb:u          | 26658.241225  | 26862.000000  | 203.758775   | +0.76%     
  l2d_tlb_refill:u   | 25649.407655  | 25980.000000  | 330.592345   | +1.29%     
  ll_cache:u         | 57999.532242  | 84672.000000  | 26672.467758 | +45.99%    
  ll_cache_miss:u    | 49536.869105  | 54790.000000  | 5253.130895  | +10.60%    
