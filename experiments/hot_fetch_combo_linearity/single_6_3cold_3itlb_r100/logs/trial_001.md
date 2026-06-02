# Trial 001

## Summary

- status: ok
- elapsed_seconds: 27.127
- max_abs_rel_error: 99.215501
- mean_abs_rel_error: 6.691324
- stable_max_abs_rel_error: 99.215501
- stable_mean_abs_rel_error: 6.691324
- stable_metric_min_predicted: 1000.0
- raw_output: `experiments/hot_fetch_combo_linearity/single_6_3cold_3itlb_r100/raw/trial_001.txt`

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
  instructions:u     | 89056945.128099 | 89067927.000000 | 10981.871901   | +0.01%   
  br_retired:u       | 5485440.124881  | 5487124.000000  | 1683.875119    | +0.03%   
  br_mis_pred:u      | 681411.424533   | 682225.000000   | 813.575467     | +0.12%   
  l1i_cache:u        | 20862114.257662 | 22416718.000000 | 1554603.742338 | +7.45%   
  l1i_cache_refill:u | 95740.089355    | 9594641.000000  | 9498900.910645 | +9921.55%
  l1d_cache:u        | 18294289.178667 | 18327882.000000 | 33592.821333   | +0.18%   
  l1d_cache_refill:u | 2562013.086296  | 2715192.000000  | 153178.913704  | +5.98%   
  l1d_tlb:u          | 19452845.711852 | 19536621.000000 | 83775.288148   | +0.43%   
  l1d_tlb_refill:u   | 958382.308992   | 958213.000000   | -169.308992    | -0.02%   
  l2d_cache:u        | 52478702.262920 | 53408747.000000 | 930044.737080  | +1.77%   
  l2d_cache_refill:u | 16774223.344457 | 16964074.000000 | 189850.655543  | +1.13%   
  l2d_tlb:u          | 958437.750183   | 958373.000000   | -64.750183     | -0.01%   
  l2d_tlb_refill:u   | 27304.895693    | 29637.000000    | 2332.104307    | +8.54%   
  ll_cache:u         | 7576497.502098  | 7726540.000000  | 150042.497902  | +1.98%   
  ll_cache_miss:u    | 1047672.000593  | 128045.000000   | -919627.000593 | -87.78%  
