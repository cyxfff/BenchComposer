# Trial 058

## Summary

- status: ok
- elapsed_seconds: 3.226
- max_abs_rel_error: 28162.002098
- mean_abs_rel_error: 1897.521526
- stable_max_abs_rel_error: 2.179836
- stable_mean_abs_rel_error: 0.402864
- stable_metric_min_predicted: 1000.0
- raw_output: `experiments/hot_fetch_combo_linearity/output/raw/trial_058.txt`

## Modules

  idx | module          | case                                                            | repeat_count | source                           
  ----+-----------------+-----------------------------------------------------------------+--------------+----------------------------------
  1   | hot_region_loop | hot_b64_bp2_r1_cold_128k_nstr_n16384_p32_np512_l4_sn4           | 100          | augmented_module_library.csv#37  
  2   | fetch_amplifier | fetch_b64_d1_bp4_s16_r1_cold_128k_nstr_n16384_p32_np512_l3_sn16 | 100          | augmented_module_library.csv#560 
  3   | fetch_amplifier | fetch_b64_d4_bp4_s16_r1_cold_512k_nstr_n65536_p128_np512_l4_sn1 | 100          | augmented_module_library.csv#1216
  4   | fetch_amplifier | fetch_b128_d2_bp1_s16_r1_cold_1m_nstr_n131072_p256_np512_l3_sn1 | 100          | augmented_module_library.csv#1657

## Predicted Sum vs Measured Combo

  metric             | predicted_sum | measured      | delta        | rel_error   
  -------------------+---------------+---------------+--------------+-------------
  instructions:u     | 798925.327349 | 809250.000000 | 10324.672651 | +1.29%      
  br_retired:u       | 135904.962919 | 137646.000000 | 1741.037081  | +1.28%      
  br_mis_pred:u      | 13804.358151  | 15006.000000  | 1201.641849  | +8.70%      
  l1i_cache:u        | 267874.366761 | 292255.000000 | 24380.633239 | +9.10%      
  l1i_cache_refill:u | 0.055605      | 1566.000000   | 1565.944395  | +2816200.21%
  l1d_cache:u        | 189342.089151 | 192275.000000 | 2932.910849  | +1.55%      
  l1d_cache_refill:u | 7676.716881   | 7541.000000   | -135.716881  | -1.77%      
  l1d_tlb:u          | 211723.080377 | 216018.000000 | 4294.919623  | +2.03%      
  l1d_tlb_refill:u   | 1101.060494   | 1292.000000   | 190.939506   | +17.34%     
  l2d_cache:u        | 134619.327071 | 151249.000000 | 16629.672929 | +12.35%     
  l2d_cache_refill:u | 4800.877175   | 15266.000000  | 10465.122825 | +217.98%    
  l2d_tlb:u          | 1121.688411   | 1349.000000   | 227.311589   | +20.27%     
  l2d_tlb_refill:u   | 0.482751      | 123.000000    | 122.517249   | +25378.98%  
  ll_cache:u         | 4796.243756   | 13898.000000  | 9101.756244  | +189.77%    
  ll_cache_miss:u    | 30.650523     | 1324.000000   | 1293.349477  | +4219.67%   
