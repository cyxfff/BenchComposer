# Trial 077

## Summary

- status: ok
- elapsed_seconds: 4.539
- max_abs_rel_error: 99.961395
- mean_abs_rel_error: 9.749423
- stable_max_abs_rel_error: 99.961395
- stable_mean_abs_rel_error: 7.213122
- stable_metric_min_predicted: 1000.0
- raw_output: `experiments/hot_fetch_combo_linearity/output/raw/trial_077.txt`

## Modules

  idx | module          | case                                                        | repeat_count | source                           
  ----+-----------------+-------------------------------------------------------------+--------------+----------------------------------
  1   | hot_region_loop | hot_b64_bp4_r1_hot_4k_nstr_n512_p1_np512_l3_sn1             | 100          | augmented_module_library.csv#213 
  2   | fetch_amplifier | fetch_b128_d4_bp2_s16_r1_cold_1m_rand_n131072_p256_np512_l2 | 100          | augmented_module_library.csv#2087
  3   | itlb            | itlb_f2048_l1_r1_cold_1m_nstr_n131072_p256_np512_l0_sn16    | 100          | augmented_module_library.csv#7318
  4   | hot_region_loop | hot_b64_bp3_r1_cold_128k_nstr_n16384_p32_np512_l2_sn8       | 100          | augmented_module_library.csv#135 

## Predicted Sum vs Measured Combo

  metric             | predicted_sum  | measured       | delta         | rel_error
  -------------------+----------------+----------------+---------------+----------
  instructions:u     | 3799186.167994 | 3809332.000000 | 10145.832006  | +0.27%   
  br_retired:u       | 299275.426218  | 300969.000000  | 1693.573782   | +0.57%   
  br_mis_pred:u      | 3072.927956    | 3602.000000    | 529.072044    | +17.22%  
  l1i_cache:u        | 518271.477404  | 527347.000000  | 9075.522596   | +1.75%   
  l1i_cache_refill:u | 6023.599446    | 608151.000000  | 602127.400554 | +9996.14%
  l1d_cache:u        | 81166.755319   | 83855.000000   | 2688.244681   | +3.31%   
  l1d_cache_refill:u | 24896.838477   | 25821.000000   | 924.161523    | +3.71%   
  l1d_tlb:u          | 106319.014996  | 110769.000000  | 4449.985004   | +4.19%   
  l1d_tlb_refill:u   | 22977.617465   | 23319.000000   | 341.382535    | +1.49%   
  l2d_cache:u        | 904337.697982  | 918410.000000  | 14072.302018  | +1.56%   
  l2d_cache_refill:u | 637461.985100  | 650913.000000  | 13451.014900  | +2.11%   
  l2d_tlb:u          | 22989.827181   | 23363.000000   | 373.172819    | +1.62%   
  l2d_tlb_refill:u   | 3.372416       | 156.000000     | 152.627584    | +4525.76%
  ll_cache:u         | 29373.031764   | 37106.000000   | 7732.968236   | +26.33%  
  ll_cache_miss:u    | 1441.480149    | 892.000000     | -549.480149   | -38.12%  
