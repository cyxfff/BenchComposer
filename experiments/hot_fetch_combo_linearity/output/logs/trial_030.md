# Trial 030

## Summary

- status: ok
- elapsed_seconds: 2.611
- max_abs_rel_error: 27802.707908
- mean_abs_rel_error: 1853.621819
- stable_max_abs_rel_error: 0.700039
- stable_mean_abs_rel_error: 0.115670
- stable_metric_min_predicted: 1000.0
- raw_output: `experiments/hot_fetch_combo_linearity/output/raw/trial_030.txt`

## Modules

  idx | module          | case                                                              | repeat_count | source                           
  ----+-----------------+-------------------------------------------------------------------+--------------+----------------------------------
  1   | hot_region_loop | hot_b64_bp2_r1_cold_128k_rand_n16384_p32_np512_l1                 | 5000         | augmented_module_library.csv#41  
  2   | fetch_amplifier | fetch_b128_d1_bp4_s16_r1_cold_512k_nstr_n65536_p128_np512_l0_sn16 | 100          | augmented_module_library.csv#1518
  3   | hot_region_loop | hot_b64_bp4_r1_cold_128k_nstr_n16384_p32_np512_l0_sn8             | 100          | augmented_module_library.csv#232 
  4   | hot_region_loop | hot_b64_bp4_r1_dtlb_128m_rand_n32768_p32768_np1_l1                | 100          | augmented_module_library.csv#311 

## Predicted Sum vs Measured Combo

  metric             | predicted_sum  | measured       | delta         | rel_error   
  -------------------+----------------+----------------+---------------+-------------
  instructions:u     | 6288970.991922 | 6221274.000000 | -67696.991922 | -1.08%      
  br_retired:u       | 853953.051691  | 836114.000000  | -17839.051691 | -2.09%      
  br_mis_pred:u      | 12190.860865   | 13383.000000   | 1192.139135   | +9.78%      
  l1i_cache:u        | 959668.457725  | 946568.000000  | -13100.457725 | -1.37%      
  l1i_cache_refill:u | 0.048555       | 1350.000000    | 1349.951445   | +2780270.79%
  l1d_cache:u        | 495539.687184  | 464472.000000  | -31067.687184 | -6.27%      
  l1d_cache_refill:u | 154733.827573  | 158753.000000  | 4019.172427   | +2.60%      
  l1d_tlb:u          | 581925.462733  | 551322.000000  | -30603.462733 | -5.26%      
  l1d_tlb_refill:u   | 27399.909582   | 27376.000000   | -23.909582    | -0.09%      
  l2d_cache:u        | 370244.550803  | 384806.000000  | 14561.449197  | +3.93%      
  l2d_cache_refill:u | 13127.935490   | 22318.000000   | 9190.064510   | +70.00%     
  l2d_tlb:u          | 27411.411533   | 27411.000000   | -0.411533     | -0.00%      
  l2d_tlb_refill:u   | 6412.611121    | 6488.000000    | 75.388879     | +1.18%      
  ll_cache:u         | 12876.233888   | 17260.000000   | 4383.766112   | +34.05%     
  ll_cache_miss:u    | 12227.180715   | 15193.000000   | 2965.819285   | +24.26%     
