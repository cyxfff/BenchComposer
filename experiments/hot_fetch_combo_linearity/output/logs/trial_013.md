# Trial 013

## Summary

- status: ok
- elapsed_seconds: 3.499
- max_abs_rel_error: 15073.443107
- mean_abs_rel_error: 1005.078798
- stable_max_abs_rel_error: 0.841989
- stable_mean_abs_rel_error: 0.195633
- stable_metric_min_predicted: 1000.0
- raw_output: `experiments/hot_fetch_combo_linearity/output/raw/trial_013.txt`

## Modules

  idx | module          | case                                                         | repeat_count | source                           
  ----+-----------------+--------------------------------------------------------------+--------------+----------------------------------
  1   | fetch_amplifier | fetch_b128_d4_bp2_s16_r1_cold_512k_rand_n65536_p128_np512_l2 | 100          | augmented_module_library.csv#2062
  2   | hot_region_loop | hot_b64_bp3_r1_cold_512k_nstr_n65536_p128_np512_l4_sn8       | 100          | augmented_module_library.csv#168 
  3   | hot_region_loop | hot_b64_bp3_r1_cold_1m_nstr_n131072_p256_np512_l1_sn8        | 100          | augmented_module_library.csv#181 
  4   | hot_region_loop | hot_b64_bp4_r1_dtlb_128m_rand_n32768_p32768_np1_l2           | 100          | augmented_module_library.csv#312 

## Predicted Sum vs Measured Combo

  metric             | predicted_sum | measured      | delta        | rel_error   
  -------------------+---------------+---------------+--------------+-------------
  instructions:u     | 639130.010185 | 649797.000000 | 10666.989815 | +1.67%      
  br_retired:u       | 114105.850967 | 115888.000000 | 1782.149033  | +1.56%      
  br_mis_pred:u      | 3025.462635   | 3559.000000   | 533.537365   | +17.63%     
  l1i_cache:u        | 123494.714100 | 129081.000000 | 5586.285900  | +4.52%      
  l1i_cache_refill:u | 0.098179      | 1480.000000   | 1479.901821  | +1507344.31%
  l1d_cache:u        | 94488.493425  | 97501.000000  | 3012.506575  | +3.19%      
  l1d_cache_refill:u | 37242.707751  | 37479.000000  | 236.292249   | +0.63%      
  l1d_tlb:u          | 144065.432933 | 149181.000000 | 5115.567067  | +3.55%      
  l1d_tlb_refill:u   | 33098.466209  | 33443.000000  | 344.533791   | +1.04%      
  l2d_cache:u        | 245436.537836 | 275223.000000 | 29786.462164 | +12.14%     
  l2d_cache_refill:u | 46543.157396  | 81270.000000  | 34726.842604 | +74.61%     
  l2d_tlb:u          | 33124.142917  | 33504.000000  | 379.857083   | +1.15%      
  l2d_tlb_refill:u   | 12823.651782  | 13252.000000  | 428.348218   | +3.34%      
  ll_cache:u         | 45459.893466  | 74849.000000  | 29389.106534 | +64.65%     
  ll_cache_miss:u    | 25427.398353  | 46837.000000  | 21409.601647 | +84.20%     
