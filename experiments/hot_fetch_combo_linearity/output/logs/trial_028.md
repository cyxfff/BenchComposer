# Trial 028

## Summary

- status: ok
- elapsed_seconds: 2.891
- max_abs_rel_error: 11349.151575
- mean_abs_rel_error: 772.855295
- stable_max_abs_rel_error: 1.337920
- stable_mean_abs_rel_error: 0.256457
- stable_metric_min_predicted: 1000.0
- raw_output: `experiments/hot_fetch_combo_linearity/output/raw/trial_028.txt`

## Modules

  idx | module          | case                                                         | repeat_count | source                           
  ----+-----------------+--------------------------------------------------------------+--------------+----------------------------------
  1   | hot_region_loop | hot_b64_bp3_r1_cold_1m_rand_n131072_p256_np512_l0            | 5000         | augmented_module_library.csv#195 
  2   | hot_region_loop | hot_b64_bp2_r1_cold_128k_nstr_n16384_p32_np512_l4_sn8        | 100          | augmented_module_library.csv#38  
  3   | hot_region_loop | hot_b64_bp2_r1_cold_512k_nstr_n65536_p128_np512_l4_sn1       | 100          | augmented_module_library.csv#61  
  4   | fetch_amplifier | fetch_b128_d1_bp1_s16_r1_cold_512k_rand_n65536_p128_np512_l2 | 100          | augmented_module_library.csv#1327

## Predicted Sum vs Measured Combo

  metric             | predicted_sum  | measured       | delta         | rel_error   
  -------------------+----------------+----------------+---------------+-------------
  instructions:u     | 5943369.652121 | 5875382.000000 | -67987.652121 | -1.14%      
  br_retired:u       | 1090752.833897 | 1072876.000000 | -17876.833897 | -1.64%      
  br_mis_pred:u      | 13371.173753   | 13440.000000   | 68.826247     | +0.51%      
  l1i_cache:u        | 916376.970381  | 906402.000000  | -9974.970381  | -1.09%      
  l1i_cache_refill:u | 0.142289       | 1615.000000    | 1614.857711   | +1134915.16%
  l1d_cache:u        | 215231.073559  | 181612.000000  | -33619.073559 | -15.62%     
  l1d_cache_refill:u | 24863.402250   | 25638.000000   | 774.597750    | +3.12%      
  l1d_tlb:u          | 277627.277539  | 244688.000000  | -32939.277539 | -11.86%     
  l1d_tlb_refill:u   | 20120.105882   | 20432.000000   | 311.894118    | +1.55%      
  l2d_cache:u        | 151570.278604  | 171081.000000  | 19510.721396  | +12.87%     
  l2d_cache_refill:u | 10454.162356   | 24441.000000   | 13986.837644  | +133.79%    
  l2d_tlb:u          | 20236.695271   | 20606.000000   | 369.304729    | +1.82%      
  l2d_tlb_refill:u   | 0.345870       | 83.000000      | 82.654130     | +23897.46%  
  ll_cache:u         | 10429.132775   | 23228.000000   | 12798.867225  | +122.72%    
  ll_cache_miss:u    | 218.601256     | 574.000000     | 355.398744    | +162.58%    
