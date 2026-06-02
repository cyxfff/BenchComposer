# Trial 015

## Summary

- status: ok
- elapsed_seconds: 3.538
- max_abs_rel_error: 42570.846079
- mean_abs_rel_error: 2841.259699
- stable_max_abs_rel_error: 0.502886
- stable_mean_abs_rel_error: 0.102315
- stable_metric_min_predicted: 1000.0
- raw_output: `experiments/hot_fetch_combo_linearity/output/raw/trial_015.txt`

## Modules

  idx | module          | case                                                            | repeat_count | source                           
  ----+-----------------+-----------------------------------------------------------------+--------------+----------------------------------
  1   | fetch_amplifier | fetch_b64_d4_bp4_s16_r1_cold_1m_nstr_n131072_p256_np512_l3_sn1  | 100          | augmented_module_library.csv#1237
  2   | fetch_amplifier | fetch_b64_d1_bp2_s16_r1_cold_512k_nstr_n65536_p128_np512_l3_sn1 | 100          | augmented_module_library.csv#477 
  3   | fetch_amplifier | fetch_b128_d4_bp4_s16_r1_cold_1m_nstr_n131072_p256_np512_l4_sn1 | 5000         | augmented_module_library.csv#2186
  4   | hot_region_loop | hot_b64_bp2_r1_hot_16k_rand_n1024_p2_np512_l3                   | 100          | augmented_module_library.csv#18  

## Predicted Sum vs Measured Combo

  metric             | predicted_sum   | measured        | delta          | rel_error   
  -------------------+-----------------+-----------------+----------------+-------------
  instructions:u     | 15263067.235000 | 15195130.000000 | -67937.235000  | -0.45%      
  br_retired:u       | 3658652.094000  | 3640781.000000  | -17871.094000  | -0.49%      
  br_mis_pred:u      | 162432.160000   | 163575.000000   | 1142.840000    | +0.70%      
  l1i_cache:u        | 4030407.372000  | 4292603.000000  | 262195.628000  | +6.51%      
  l1i_cache_refill:u | 0.041060        | 1748.000000     | 1747.958940    | +4257084.61%
  l1d_cache:u        | 3560166.794000  | 3513804.000000  | -46362.794000  | -1.30%      
  l1d_cache_refill:u | 71291.517000    | 107143.000000   | 35851.483000   | +50.29%     
  l1d_tlb:u          | 3620064.801000  | 3551906.000000  | -68158.801000  | -1.88%      
  l1d_tlb_refill:u   | 5407.724000     | 5593.000000     | 185.276000     | +3.43%      
  l2d_cache:u        | 1174239.216000  | 929775.000000   | -244464.216000 | -20.82%     
  l2d_cache_refill:u | 265328.715000   | 252561.000000   | -12767.715000  | -4.81%      
  l2d_tlb:u          | 5422.408000     | 5654.000000     | 231.592000     | +4.27%      
  l2d_tlb_refill:u   | 4.275000        | 204.000000      | 199.725000     | +4671.93%   
  ll_cache:u         | 265228.728000   | 250878.000000   | -14350.728000  | -5.41%      
  ll_cache_miss:u    | 3979.509000     | 2680.000000     | -1299.509000   | -32.66%     
