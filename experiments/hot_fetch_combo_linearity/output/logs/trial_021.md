# Trial 021

## Summary

- status: ok
- elapsed_seconds: 2.578
- max_abs_rel_error: 17050.222588
- mean_abs_rel_error: 1136.771940
- stable_max_abs_rel_error: 0.388771
- stable_mean_abs_rel_error: 0.096893
- stable_metric_min_predicted: 1000.0
- raw_output: `experiments/hot_fetch_combo_linearity/output/raw/trial_021.txt`

## Modules

  idx | module          | case                                                            | repeat_count | source                          
  ----+-----------------+-----------------------------------------------------------------+--------------+---------------------------------
  1   | hot_region_loop | hot_b64_bp2_r1_dtlb_128m_rand_n32768_p32768_np1_l2              | 100          | augmented_module_library.csv#102
  2   | hot_region_loop | hot_b64_bp4_r1_cold_128k_nstr_n16384_p32_np512_l1_sn16          | 100          | augmented_module_library.csv#237
  3   | hot_region_loop | hot_b64_bp3_r1_cold_1m_rand_n131072_p256_np512_l0               | 100          | augmented_module_library.csv#195
  4   | fetch_amplifier | fetch_b64_d1_bp4_s16_r1_cold_512k_nstr_n65536_p128_np512_l0_sn4 | 100          | augmented_module_library.csv#571

## Predicted Sum vs Measured Combo

  metric             | predicted_sum | measured      | delta        | rel_error   
  -------------------+---------------+---------------+--------------+-------------
  instructions:u     | 516725.628154 | 527657.000000 | 10931.371846 | +2.12%      
  br_retired:u       | 106905.009907 | 108720.000000 | 1814.990093  | +1.70%      
  br_mis_pred:u      | 5720.411014   | 6981.000000   | 1260.588986  | +22.04%     
  l1i_cache:u        | 126936.047381 | 139826.000000 | 12889.952619 | +10.15%     
  l1i_cache_refill:u | 0.067268      | 1147.000000   | 1146.932732  | +1705022.26%
  l1d_cache:u        | 57760.482249  | 61511.000000  | 3750.517751  | +6.49%      
  l1d_cache_refill:u | 14009.422693  | 14471.000000  | 461.577307   | +3.29%      
  l1d_tlb:u          | 103251.120115 | 110520.000000 | 7268.879885  | +7.04%      
  l1d_tlb_refill:u   | 13325.854563  | 13471.000000  | 145.145437   | +1.09%      
  l2d_cache:u        | 84016.004138  | 93719.000000  | 9702.995862  | +11.55%     
  l2d_cache_refill:u | 27054.138067  | 37572.000000  | 10517.861933 | +38.88%     
  l2d_tlb:u          | 13326.710638  | 13524.000000  | 197.289362   | +1.48%      
  l2d_tlb_refill:u   | 12822.846774  | 12897.000000  | 74.153226    | +0.58%      
  ll_cache:u         | 26608.086953  | 31544.000000  | 4935.913047  | +18.55%     
  ll_cache_miss:u    | 24892.098133  | 27554.000000  | 2661.901867  | +10.69%     
