# Trial 006

## Summary

- status: ok
- elapsed_seconds: 3.127
- max_abs_rel_error: 1117.627938
- mean_abs_rel_error: 82.742712
- stable_max_abs_rel_error: 0.614320
- stable_mean_abs_rel_error: 0.165854
- stable_metric_min_predicted: 1000.0
- raw_output: `experiments/hot_fetch_combo_linearity/output/raw/trial_006.txt`

## Modules

  idx | module          | case                                                            | repeat_count | source                           
  ----+-----------------+-----------------------------------------------------------------+--------------+----------------------------------
  1   | hot_region_loop | hot_b64_bp2_r1_cold_1m_nstr_n131072_p256_np512_l4_sn8           | 100          | augmented_module_library.csv#88  
  2   | fetch_amplifier | fetch_b128_d4_bp1_s16_r1_cold_128k_nstr_n16384_p32_np512_l4_sn1 | 100          | augmented_module_library.csv#1926
  3   | fetch_pressure  | fpress_b256_d1_bp2_s16_a2048_r1_lin_n512_p1_np512               | 100          | augmented_module_library.csv#7699
  4   | fetch_amplifier | fetch_b128_d1_bp2_s16_r1_cold_128k_rand_n16384_p32_np512_l2     | 100          | augmented_module_library.csv#1407

## Predicted Sum vs Measured Combo

  metric             | predicted_sum  | measured       | delta        | rel_error  
  -------------------+----------------+----------------+--------------+------------
  instructions:u     | 1706967.444070 | 1716621.000000 | 9653.555930  | +0.57%     
  br_retired:u       | 241669.781311  | 243265.000000  | 1595.218689  | +0.66%     
  br_mis_pred:u      | 40741.911761   | 42038.000000   | 1296.088239  | +3.18%     
  l1i_cache:u        | 627784.445430  | 660877.000000  | 33092.554570 | +5.27%     
  l1i_cache_refill:u | 2.201804       | 2463.000000    | 2460.798196  | +111762.79%
  l1d_cache:u        | 525179.385022  | 527160.000000  | 1980.614978  | +0.38%     
  l1d_cache_refill:u | 18165.840823   | 18101.000000   | -64.840823   | -0.36%     
  l1d_tlb:u          | 642516.921114  | 649208.000000  | 6691.078886  | +1.04%     
  l1d_tlb_refill:u   | 2541.136269    | 3382.000000    | 840.863731   | +33.09%    
  l2d_cache:u        | 151011.230726  | 159501.000000  | 8489.769274  | +5.62%     
  l2d_cache_refill:u | 21350.783125   | 34467.000000   | 13116.216875 | +61.43%    
  l2d_tlb:u          | 2597.032658    | 3486.000000    | 888.967342   | +34.23%    
  l2d_tlb_refill:u   | 1.111015       | 136.000000     | 134.888985   | +12141.06% 
  ll_cache:u         | 21153.772888   | 32407.000000   | 11253.227112 | +53.20%    
  ll_cache_miss:u    | 476.657202     | 530.000000     | 53.342798    | +11.19%    
