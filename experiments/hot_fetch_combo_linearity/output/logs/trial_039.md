# Trial 039

## Summary

- status: error
- elapsed_seconds: 0.000
- max_abs_rel_error: nan
- mean_abs_rel_error: nan
- stable_max_abs_rel_error: nan
- stable_mean_abs_rel_error: nan
- stable_metric_min_predicted: 1000.0
- raw_output: `experiments/hot_fetch_combo_linearity/output/raw/trial_039.txt`
- error: 'unknown case label: cold_b5500_d2_linear_cold_512k_nstr_n65536_p128_np512_l0_sn16'

## Modules

  idx | module              | case                                                          | repeat_count | source                           
  ----+---------------------+---------------------------------------------------------------+--------------+----------------------------------
  1   | hot_region_loop     | hot_b64_bp3_r1_cold_128k_rand_n16384_p32_np512_l1             | 100          | augmented_module_library.csv#146 
  2   | fetch_amplifier     | fetch_b128_d2_bp4_s16_r1_cold_128k_rand_n16384_p32_np512_l3   | 100          | augmented_module_library.csv#1828
  3   | cold_block_sequence | cold_b5500_d2_linear_cold_512k_nstr_n65536_p128_np512_l0_sn16 | 100          | augmented_module_library.csv#3618
  4   | fetch_pressure      | fpress_b128_d1_bp2_s16_a512_r1_lin_n512_p1_np512              | 100          | augmented_module_library.csv#7697

## Predicted Sum vs Measured Combo

  metric             | predicted_sum   | measured | delta | rel_error
  -------------------+-----------------+----------+-------+----------
  instructions:u     | 12662544.802077 | NA       | NA    | NA       
  br_retired:u       | 1264426.114109  | NA       | NA    | NA       
  br_mis_pred:u      | 293700.221731   | NA       | NA    | NA       
  l1i_cache:u        | 5019324.419738  | NA       | NA    | NA       
  l1i_cache_refill:u | 10814.739124    | NA       | NA    | NA       
  l1d_cache:u        | 1580351.677424  | NA       | NA    | NA       
  l1d_cache_refill:u | 140027.709216   | NA       | NA    | NA       
  l1d_tlb:u          | 1683608.040184  | NA       | NA    | NA       
  l1d_tlb_refill:u   | 5689.614303     | NA       | NA    | NA       
  l2d_cache:u        | 1613295.160657  | NA       | NA    | NA       
  l2d_cache_refill:u | 1017261.081714  | NA       | NA    | NA       
  l2d_tlb:u          | 5995.195305     | NA       | NA    | NA       
  l2d_tlb_refill:u   | 0.910674        | NA       | NA    | NA       
  ll_cache:u         | 30349.154600    | NA       | NA    | NA       
  ll_cache_miss:u    | 2949.937284     | NA       | NA    | NA       
