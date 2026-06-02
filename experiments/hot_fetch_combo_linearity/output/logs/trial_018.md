# Trial 018

## Summary

- status: ok
- elapsed_seconds: 2.854
- max_abs_rel_error: 31390.200951
- mean_abs_rel_error: 2198.092659
- stable_max_abs_rel_error: 0.340640
- stable_mean_abs_rel_error: 0.110515
- stable_metric_min_predicted: 1000.0
- raw_output: `experiments/hot_fetch_combo_linearity/output/raw/trial_018.txt`

## Modules

  idx | module          | case                                                    | repeat_count | source                           
  ----+-----------------+---------------------------------------------------------+--------------+----------------------------------
  1   | fetch_amplifier | fetch_b128_d1_bp1_s16_r1_hot_16k_rand_n1024_p2_np512_l3 | 100          | augmented_module_library.csv#1278
  2   | hot_region_loop | hot_b64_bp2_r1_cold_128k_nstr_n16384_p32_np512_l0_sn8   | 100          | augmented_module_library.csv#22  
  3   | hot_region_loop | hot_b64_bp4_r1_cold_1m_nstr_n131072_p256_np512_l4_sn8   | 100          | augmented_module_library.csv#298 
  4   | hot_region_loop | hot_b64_bp2_r1_cold_512k_rand_n65536_p128_np512_l0      | 100          | augmented_module_library.csv#65  

## Predicted Sum vs Measured Combo

  metric             | predicted_sum | measured      | delta        | rel_error   
  -------------------+---------------+---------------+--------------+-------------
  instructions:u     | 734320.235000 | 744644.000000 | 10323.765000 | +1.41%      
  br_retired:u       | 106903.957000 | 108648.000000 | 1744.043000  | +1.63%      
  br_mis_pred:u      | 12369.098000  | 13333.000000  | 963.902000   | +7.79%      
  l1i_cache:u        | 217957.598000 | 226995.000000 | 9037.402000  | +4.15%      
  l1i_cache_refill:u | 0.042050      | 1320.000000   | 1319.957950  | +3139020.10%
  l1d_cache:u        | 134962.522000 | 138255.000000 | 3292.478000  | +2.44%      
  l1d_cache_refill:u | 2640.993000   | 3260.000000   | 619.007000   | +23.44%     
  l1d_tlb:u          | 173183.999000 | 179369.000000 | 6185.001000  | +3.57%      
  l1d_tlb_refill:u   | 478.998000    | 650.000000    | 171.002000   | +35.70%     
  l2d_cache:u        | 104271.167000 | 108125.000000 | 3853.833000  | +3.70%      
  l2d_cache_refill:u | 20906.432000  | 28028.000000  | 7121.568000  | +34.06%     
  l2d_tlb:u          | 480.129000    | 686.000000    | 205.871000   | +42.88%     
  l2d_tlb_refill:u   | 0.127000      | 200.000000    | 199.873000   | +157380.31% 
  ll_cache:u         | 20900.941000  | 26822.000000  | 5921.059000  | +28.33%     
  ll_cache_miss:u    | 318.714000    | 2070.000000   | 1751.286000  | +549.49%    
