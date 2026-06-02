# Trial 001

## Summary

- status: ok
- elapsed_seconds: 27.058
- max_abs_rel_error: 0.683637
- mean_abs_rel_error: 0.062667
- stable_max_abs_rel_error: 0.683637
- stable_mean_abs_rel_error: 0.062667
- stable_metric_min_predicted: 1000.0
- raw_output: `experiments/hot_fetch_combo_linearity/single_6_3cold_3itlb_r100_linear/raw/trial_001.txt`

## Modules

  idx | module              | case                                                           | repeat_count | source                           
  ----+---------------------+----------------------------------------------------------------+--------------+----------------------------------
  1   | itlb                | itlb_f512_l2_r1_cold_512k_nstr_n65536_p128_np512_l2_sn1        | 100          | augmented_module_library.csv#6983
  2   | cold_block_sequence | cold_b14500_d8_linear_cold_512k_nstr_n65536_p128_np512_l4_sn1  | 100          | augmented_module_library.csv#6361
  3   | cold_block_sequence | cold_b16000_d4_linear_cold_512k_nstr_n65536_p128_np512_l4_sn16 | 100          | augmented_module_library.csv#6679
  4   | itlb                | itlb_f4096_l1_r1_cold_128k_nstr_n16384_p32_np512_l4_sn8        | 100          | augmented_module_library.csv#7493
  5   | cold_block_sequence | cold_b4000_d4_linear_hot_4k_rand_n512_p1_np512_l0              | 100          | augmented_module_library.csv#3260
  6   | itlb                | itlb_f2048_l1_r1_cold_1m_rand_n131072_p256_np512_l4            | 100          | augmented_module_library.csv#7339

## Predicted Sum vs Measured Combo

  metric             | predicted_sum   | measured        | delta          | rel_error
  -------------------+-----------------+-----------------+----------------+----------
  instructions:u     | 89056945.128099 | 89067915.000000 | 10969.871901   | +0.01%   
  br_retired:u       | 5485440.124881  | 5487128.000000  | 1687.875119    | +0.03%   
  br_mis_pred:u      | 681411.424533   | 682417.000000   | 1005.575467    | +0.15%   
  l1i_cache:u        | 20862114.257662 | 22300725.000000 | 1438610.742338 | +6.90%   
  l1i_cache_refill:u | 9574008.935537  | 9600499.000000  | 26490.064463   | +0.28%   
  l1d_cache:u        | 18294289.178667 | 18325586.000000 | 31296.821333   | +0.17%   
  l1d_cache_refill:u | 2562013.086296  | 2461878.000000  | -100135.086296 | -3.91%   
  l1d_tlb:u          | 19452845.711852 | 19600510.000000 | 147664.288148  | +0.76%   
  l1d_tlb_refill:u   | 958382.308992   | 957737.000000   | -645.308992    | -0.07%   
  l2d_cache:u        | 52478702.262920 | 53787630.000000 | 1308927.737080 | +2.49%   
  l2d_cache_refill:u | 16774223.344457 | 17070336.000000 | 296112.655543  | +1.77%   
  l2d_tlb:u          | 958437.750183   | 958034.000000   | -403.750183    | -0.04%   
  l2d_tlb_refill:u   | 27304.895693    | 28677.000000    | 1372.104307    | +5.03%   
  ll_cache:u         | 7576497.502098  | 7882706.000000  | 306208.497902  | +4.04%   
  ll_cache_miss:u    | 1047672.000593  | 331445.000000   | -716227.000593 | -68.36%  
