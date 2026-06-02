# Trial 048

## Summary

- status: ok
- elapsed_seconds: 2.802
- max_abs_rel_error: 1151.179323
- mean_abs_rel_error: 89.535011
- stable_max_abs_rel_error: 2.687829
- stable_mean_abs_rel_error: 0.488206
- stable_metric_min_predicted: 1000.0
- raw_output: `experiments/hot_fetch_combo_linearity/output/raw/trial_048.txt`

## Modules

  idx | module          | case                                                            | repeat_count | source                           
  ----+-----------------+-----------------------------------------------------------------+--------------+----------------------------------
  1   | fetch_amplifier | fetch_b128_d1_bp4_s16_r1_cold_512k_rand_n65536_p128_np512_l0    | 100          | augmented_module_library.csv#1535
  2   | hot_region_loop | hot_b64_bp2_r1_cold_512k_nstr_n65536_p128_np512_l3_sn8          | 100          | augmented_module_library.csv#59  
  3   | fetch_amplifier | fetch_b64_d1_bp1_s16_r1_cold_128k_nstr_n16384_p32_np512_l4_sn16 | 100          | augmented_module_library.csv#354 
  4   | fetch_pressure  | fpress_b256_d1_bp2_s16_a2048_r1_lin_n512_p1_np512               | 100          | augmented_module_library.csv#7699

## Predicted Sum vs Measured Combo

  metric             | predicted_sum  | measured       | delta        | rel_error  
  -------------------+----------------+----------------+--------------+------------
  instructions:u     | 1580165.842667 | 1589830.000000 | 9664.157333  | +0.61%     
  br_retired:u       | 260469.465000  | 262066.000000  | 1596.535000  | +0.61%     
  br_mis_pred:u      | 43511.936000   | 45579.000000   | 2067.064000  | +4.75%     
  l1i_cache:u        | 631427.943000  | 673006.000000  | 41578.057000 | +6.58%     
  l1i_cache_refill:u | 2.196707       | 2531.000000    | 2528.803293  | +115117.93%
  l1d_cache:u        | 482681.885333  | 485405.000000  | 2723.114667  | +0.56%     
  l1d_cache_refill:u | 5750.790333    | 6539.000000    | 788.209667   | +13.71%    
  l1d_tlb:u          | 615654.360000  | 624128.000000  | 8473.640000  | +1.38%     
  l1d_tlb_refill:u   | 1273.886333    | 1482.000000    | 208.113667   | +16.34%    
  l2d_cache:u        | 166112.808000  | 178613.000000  | 12500.192000 | +7.53%     
  l2d_cache_refill:u | 5924.624667    | 21849.000000   | 15924.375333 | +268.78%   
  l2d_tlb:u          | 1276.567333    | 1538.000000    | 261.432667   | +20.48%    
  l2d_tlb_refill:u   | 1.104000       | 196.000000     | 194.896000   | +17653.62% 
  ll_cache:u         | 5731.798000    | 19747.000000   | 14015.202000 | +244.52%   
  ll_cache_miss:u    | 17.223000      | 180.000000     | 162.777000   | +945.11%   
