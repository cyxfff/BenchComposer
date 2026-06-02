# Trial 056

## Summary

- status: error
- elapsed_seconds: 0.000
- max_abs_rel_error: nan
- mean_abs_rel_error: nan
- stable_max_abs_rel_error: nan
- stable_mean_abs_rel_error: nan
- stable_metric_min_predicted: 1000.0
- raw_output: `experiments/hot_fetch_combo_linearity/output/raw/trial_056.txt`
- error: 'unknown case label: cold_b5500_d1_linear_cold_512k_nstr_n65536_p128_np512_l0_sn4'

## Modules

  idx | module              | case                                                         | repeat_count | source                           
  ----+---------------------+--------------------------------------------------------------+--------------+----------------------------------
  1   | fetch_amplifier     | fetch_b64_d1_bp4_s16_r1_dtlb_128m_rand_n32768_p32768_np1_l1  | 100          | augmented_module_library.csv#626 
  2   | hot_region_loop     | hot_b64_bp2_r1_cold_512k_nstr_n65536_p128_np512_l3_sn8       | 100          | augmented_module_library.csv#59  
  3   | hot_region_loop     | hot_b64_bp4_r1_cold_1m_nstr_n131072_p256_np512_l3_sn1        | 100          | augmented_module_library.csv#292 
  4   | cold_block_sequence | cold_b5500_d1_linear_cold_512k_nstr_n65536_p128_np512_l0_sn4 | 100          | augmented_module_library.csv#3511

## Predicted Sum vs Measured Combo

  metric             | predicted_sum   | measured | delta | rel_error
  -------------------+-----------------+----------+-------+----------
  instructions:u     | 15291129.262271 | NA       | NA    | NA       
  br_retired:u       | 1737825.249270  | NA       | NA    | NA       
  br_mis_pred:u      | 556073.355280   | NA       | NA    | NA       
  l1i_cache:u        | 8090494.414977  | NA       | NA    | NA       
  l1i_cache_refill:u | 10927.315136    | NA       | NA    | NA       
  l1d_cache:u        | 2978576.099701  | NA       | NA    | NA       
  l1d_cache_refill:u | 326328.580258   | NA       | NA    | NA       
  l1d_tlb:u          | 4704115.971132  | NA       | NA    | NA       
  l1d_tlb_refill:u   | 12646.867350    | NA       | NA    | NA       
  l2d_cache:u        | 2144992.213914  | NA       | NA    | NA       
  l2d_cache_refill:u | 1174837.384753  | NA       | NA    | NA       
  l2d_tlb:u          | 14342.570775    | NA       | NA    | NA       
  l2d_tlb_refill:u   | 6414.336690     | NA       | NA    | NA       
  ll_cache:u         | 105341.190237   | NA       | NA    | NA       
  ll_cache_miss:u    | 16083.531729    | NA       | NA    | NA       
