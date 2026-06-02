# Trial 035

## Summary

- status: ok
- elapsed_seconds: 6.934
- max_abs_rel_error: 98.985959
- mean_abs_rel_error: 7.017368
- stable_max_abs_rel_error: 98.985959
- stable_mean_abs_rel_error: 7.175710
- stable_metric_min_predicted: 1000.0
- raw_output: `experiments/hot_fetch_combo_linearity/output/raw/trial_035.txt`

## Modules

  idx | module              | case                                                            | repeat_count | source                           
  ----+---------------------+-----------------------------------------------------------------+--------------+----------------------------------
  1   | fetch_amplifier     | fetch_b64_d4_bp2_s16_r1_cold_128k_rand_n16384_p32_np512_l2      | 100          | augmented_module_library.csv#1092
  2   | fetch_pressure      | fpress_b128_d1_bp4_s16_a512_r1_lin_n512_p1_np512                | 100          | augmented_module_library.csv#7698
  3   | cold_block_sequence | cold_b10000_d2_linear_hot_16k_rand_n1024_p2_np512_l4            | 100          | augmented_module_library.csv#4849
  4   | fetch_amplifier     | fetch_b128_d1_bp4_s16_r1_cold_128k_nstr_n16384_p32_np512_l3_sn1 | 100          | augmented_module_library.csv#1502

## Predicted Sum vs Measured Combo

  metric             | predicted_sum   | measured        | delta          | rel_error
  -------------------+-----------------+-----------------+----------------+----------
  instructions:u     | 26433183.112864 | 26442877.000000 | 9693.887136    | +0.04%   
  br_retired:u       | 2206153.209985  | 2207762.000000  | 1608.790015    | +0.07%   
  br_mis_pred:u      | 526294.165657   | 529556.000000   | 3261.834343    | +0.62%   
  l1i_cache:u        | 8901240.225632  | 10016364.000000 | 1115123.774368 | +12.53%  
  l1i_cache_refill:u | 22439.770709    | 2243662.000000  | 2221222.229291 | +9898.60%
  l1d_cache:u        | 6764683.962410  | 6772790.000000  | 8106.037590    | +0.12%   
  l1d_cache_refill:u | 298019.509957   | 237731.000000   | -60288.509957  | -20.23%  
  l1d_tlb:u          | 6939040.837968  | 6972418.000000  | 33377.162032   | +0.48%   
  l1d_tlb_refill:u   | 7206.250128     | 8030.000000     | 823.749872     | +11.43%  
  l2d_cache:u        | 3667714.133546  | 3822761.000000  | 155046.866454  | +4.23%   
  l2d_cache_refill:u | 2641593.454129  | 2647551.000000  | 5957.545871    | +0.23%   
  l2d_tlb:u          | 7859.245856     | 8744.000000     | 884.754144     | +11.26%  
  l2d_tlb_refill:u   | 24.307905       | 141.000000      | 116.692095     | +480.06% 
  ll_cache:u         | 399749.797352   | 409820.000000   | 10070.202648   | +2.52%   
  ll_cache_miss:u    | 30630.035027    | 5008.000000     | -25622.035027  | -83.65%  
