# Trial 080

## Summary

- status: ok
- elapsed_seconds: 2.731
- max_abs_rel_error: 37645.206066
- mean_abs_rel_error: 2514.214723
- stable_max_abs_rel_error: 0.659187
- stable_mean_abs_rel_error: 0.165686
- stable_metric_min_predicted: 1000.0
- raw_output: `experiments/hot_fetch_combo_linearity/output/raw/trial_080.txt`

## Modules

  idx | module          | case                                                             | repeat_count | source                           
  ----+-----------------+------------------------------------------------------------------+--------------+----------------------------------
  1   | fetch_amplifier | fetch_b128_d4_bp2_s16_r1_cold_512k_nstr_n65536_p128_np512_l0_sn8 | 100          | augmented_module_library.csv#2042
  2   | fetch_amplifier | fetch_b128_d1_bp4_s16_r1_hot_4k_nstr_n512_p1_np512_l3_sn1        | 100          | augmented_module_library.csv#1473
  3   | hot_region_loop | hot_b64_bp3_r1_cold_128k_rand_n16384_p32_np512_l3                | 100          | augmented_module_library.csv#148 
  4   | hot_region_loop | hot_b64_bp4_r1_cold_512k_nstr_n65536_p128_np512_l2_sn16          | 5000         | augmented_module_library.csv#266 

## Predicted Sum vs Measured Combo

  metric             | predicted_sum  | measured       | delta         | rel_error   
  -------------------+----------------+----------------+---------------+-------------
  instructions:u     | 6798870.516282 | 6730930.000000 | -67940.516282 | -1.00%      
  br_retired:u       | 1506852.958806 | 1488981.000000 | -17871.958806 | -1.19%      
  br_mis_pred:u      | 15118.533119   | 16514.000000   | 1395.466881   | +9.23%      
  l1i_cache:u        | 1056580.952847 | 1047723.000000 | -8857.952847  | -0.84%      
  l1i_cache_refill:u | 0.048398       | 1822.000000    | 1821.951602   | +3764520.61%
  l1d_cache:u        | 882984.020827  | 852107.000000  | -30877.020827 | -3.50%      
  l1d_cache_refill:u | 125679.395501  | 135757.000000  | 10077.604499  | +8.02%      
  l1d_tlb:u          | 977512.624905  | 952134.000000  | -25378.624905 | -2.60%      
  l1d_tlb_refill:u   | 23644.358967   | 25135.000000   | 1490.641033   | +6.30%      
  l2d_cache:u        | 2994079.479361 | 3102831.000000 | 108751.520639 | +3.63%      
  l2d_cache_refill:u | 246655.491588  | 379043.000000  | 132387.508412 | +53.67%     
  l2d_tlb:u          | 23646.522252   | 25171.000000   | 1524.477748   | +6.45%      
  l2d_tlb_refill:u   | 2.946417       | 197.000000     | 194.053583    | +6586.09%   
  ll_cache:u         | 246595.997645  | 377419.000000  | 130823.002355 | +53.05%     
  ll_cache_miss:u    | 5615.978140    | 1914.000000    | -3701.978140  | -65.92%     
