# Trial 007

## Summary

- status: ok
- elapsed_seconds: 3.276
- max_abs_rel_error: 28433.504792
- mean_abs_rel_error: 1989.480253
- stable_max_abs_rel_error: 0.550712
- stable_mean_abs_rel_error: 0.123024
- stable_metric_min_predicted: 1000.0
- raw_output: `experiments/hot_fetch_combo_linearity/output/raw/trial_007.txt`

## Modules

  idx | module          | case                                                           | repeat_count | source                           
  ----+-----------------+----------------------------------------------------------------+--------------+----------------------------------
  1   | fetch_amplifier | fetch_b64_d1_bp4_s16_r1_cold_128k_nstr_n16384_p32_np512_l2_sn8 | 100          | augmented_module_library.csv#555 
  2   | hot_region_loop | hot_b64_bp3_r1_hot_4k_rand_n512_p1_np512_l4                    | 100          | augmented_module_library.csv#114 
  3   | hot_region_loop | hot_b64_bp4_r1_cold_512k_rand_n65536_p128_np512_l4             | 100          | augmented_module_library.csv#279 
  4   | fetch_amplifier | fetch_b128_d1_bp2_s16_r1_cold_1m_rand_n131072_p256_np512_l1    | 100          | augmented_module_library.csv#1456

## Predicted Sum vs Measured Combo

  metric             | predicted_sum | measured      | delta        | rel_error   
  -------------------+---------------+---------------+--------------+-------------
  instructions:u     | 820620.349000 | 830906.000000 | 10285.651000 | +1.25%      
  br_retired:u       | 158603.966000 | 160337.000000 | 1733.034000  | +1.09%      
  br_mis_pred:u      | 18493.031000  | 19907.000000  | 1413.969000  | +7.65%      
  l1i_cache:u        | 294735.290000 | 318628.000000 | 23892.710000 | +8.11%      
  l1i_cache_refill:u | 0.050080      | 1424.000000   | 1423.949920  | +2843350.48%
  l1d_cache:u        | 182265.573000 | 184920.000000 | 2654.427000  | +1.46%      
  l1d_cache_refill:u | 34549.106000  | 34545.000000  | -4.106000    | -0.01%      
  l1d_tlb:u          | 271914.907000 | 278042.000000 | 6127.093000  | +2.25%      
  l1d_tlb_refill:u   | 31220.659000  | 31536.000000  | 315.341000   | +1.01%      
  l2d_cache:u        | 137869.454000 | 160765.000000 | 22895.546000 | +16.61%     
  l2d_cache_refill:u | 25732.057000  | 39903.000000  | 14170.943000 | +55.07%     
  l2d_tlb:u          | 31337.847000  | 31696.000000  | 358.153000   | +1.14%      
  l2d_tlb_refill:u   | 0.321000      | 452.000000    | 451.679000   | +140709.97% 
  ll_cache:u         | 25727.187000  | 38547.000000  | 12819.813000 | +49.83%     
  ll_cache_miss:u    | 1292.825000   | 1106.000000   | -186.825000  | -14.45%     
