# Trial 057

## Summary

- status: ok
- elapsed_seconds: 3.095
- max_abs_rel_error: 17420.182037
- mean_abs_rel_error: 1171.594913
- stable_max_abs_rel_error: 0.851650
- stable_mean_abs_rel_error: 0.131730
- stable_metric_min_predicted: 1000.0
- raw_output: `experiments/hot_fetch_combo_linearity/output/raw/trial_057.txt`

## Modules

  idx | module          | case                                                             | repeat_count | source                           
  ----+-----------------+------------------------------------------------------------------+--------------+----------------------------------
  1   | fetch_amplifier | fetch_b128_d1_bp1_s16_r1_cold_1m_nstr_n131072_p256_np512_l4_sn16 | 100          | augmented_module_library.csv#1349
  2   | hot_region_loop | hot_b64_bp2_r1_hot_4k_rand_n512_p1_np512_l3                      | 100          | augmented_module_library.csv#8   
  3   | hot_region_loop | hot_b64_bp4_r1_cold_1m_nstr_n131072_p256_np512_l0_sn8            | 100          | augmented_module_library.csv#282 
  4   | hot_region_loop | hot_b64_bp4_r1_cold_512k_rand_n65536_p128_np512_l2               | 100          | augmented_module_library.csv#277 

## Predicted Sum vs Measured Combo

  metric             | predicted_sum | measured      | delta         | rel_error   
  -------------------+---------------+---------------+---------------+-------------
  instructions:u     | 755524.739327 | 765992.000000 | 10467.260673  | +1.39%      
  br_retired:u       | 120104.842297 | 121869.000000 | 1764.157703   | +1.47%      
  br_mis_pred:u      | 12507.511696  | 13419.000000  | 911.488304    | +7.29%      
  l1i_cache:u        | 224871.966771 | 233184.000000 | 8312.033229   | +3.70%      
  l1i_cache_refill:u | 0.076172      | 1327.000000   | 1326.923828   | +1742018.20%
  l1d_cache:u        | 155579.740409 | 158757.000000 | 3177.259591   | +2.04%      
  l1d_cache_refill:u | 20908.337223  | 21157.000000  | 248.662777    | +1.19%      
  l1d_tlb:u          | 208238.335207 | 212493.000000 | 4254.664793   | +2.04%      
  l1d_tlb_refill:u   | 11831.877841  | 11905.000000  | 73.122159     | +0.62%      
  l2d_cache:u        | 242772.490523 | 296553.000000 | 53780.509477  | +22.15%     
  l2d_cache_refill:u | 76878.818630  | 94151.000000  | 17272.181370  | +22.47%     
  l2d_tlb:u          | 11887.687728  | 11998.000000  | 110.312272    | +0.93%      
  l2d_tlb_refill:u   | 1.104365      | 169.000000    | 167.895635    | +15202.92%  
  ll_cache:u         | 76854.767155  | 92845.000000  | 15990.232845  | +20.81%     
  ll_cache_miss:u    | 13070.437763  | 1939.000000   | -11131.437763 | -85.16%     
