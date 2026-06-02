# Trial 016

## Summary

- status: ok
- elapsed_seconds: 3.003
- max_abs_rel_error: 11068.824730
- mean_abs_rel_error: 737.950513
- stable_max_abs_rel_error: 0.084950
- stable_mean_abs_rel_error: 0.030926
- stable_metric_min_predicted: 1000.0
- raw_output: `experiments/hot_fetch_combo_linearity/output/raw/trial_016.txt`

## Modules

  idx | module          | case                                                           | repeat_count | source                           
  ----+-----------------+----------------------------------------------------------------+--------------+----------------------------------
  1   | fetch_amplifier | fetch_b64_d1_bp4_s16_r1_cold_128k_nstr_n16384_p32_np512_l0_sn8 | 100          | augmented_module_library.csv#547 
  2   | hot_region_loop | hot_b64_bp3_r1_dtlb_128m_pstr_n32768_p32768_np1_l3_sp1         | 100          | augmented_module_library.csv#203 
  3   | hot_region_loop | hot_b64_bp3_r1_cold_1m_nstr_n131072_p256_np512_l2_sn1          | 100          | augmented_module_library.csv#183 
  4   | fetch_amplifier | fetch_b128_d1_bp2_s16_r1_hot_4k_nstr_n512_p1_np512_l0_sn1      | 100          | augmented_module_library.csv#1365

## Predicted Sum vs Measured Combo

  metric             | predicted_sum | measured      | delta        | rel_error   
  -------------------+---------------+---------------+--------------+-------------
  instructions:u     | 771829.312747 | 782448.000000 | 10618.687253 | +1.38%      
  br_retired:u       | 151405.724064 | 153177.000000 | 1771.275936  | +1.17%      
  br_mis_pred:u      | 17820.868384  | 19161.000000  | 1340.131616  | +7.52%      
  l1i_cache:u        | 278439.873317 | 289639.000000 | 11199.126683 | +4.02%      
  l1i_cache_refill:u | 0.138214      | 1530.000000   | 1529.861786  | +1106882.47%
  l1d_cache:u        | 134603.761133 | 140241.000000 | 5637.238867  | +4.19%      
  l1d_cache_refill:u | 19725.778052  | 19420.000000  | -305.778052  | -1.55%      
  l1d_tlb:u          | 228301.491640 | 238166.000000 | 9864.508360  | +4.32%      
  l1d_tlb_refill:u   | 19518.407151  | 19657.000000  | 138.592849   | +0.71%      
  l2d_cache:u        | 106681.446767 | 111805.000000 | 5123.553233  | +4.80%      
  l2d_cache_refill:u | 44284.978703  | 48047.000000  | 3762.021297  | +8.50%      
  l2d_tlb:u          | 19524.885046  | 19709.000000  | 184.114954   | +0.94%      
  l2d_tlb_refill:u   | 19244.420570  | 19309.000000  | 64.579430    | +0.34%      
  ll_cache:u         | 43760.263836  | 44391.000000  | 630.736164   | +1.44%      
  ll_cache_miss:u    | 39814.567114  | 40779.000000  | 964.432886   | +2.42%      
