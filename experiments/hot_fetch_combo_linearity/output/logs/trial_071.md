# Trial 071

## Summary

- status: ok
- elapsed_seconds: 2.792
- max_abs_rel_error: 1670.755382
- mean_abs_rel_error: 111.471443
- stable_max_abs_rel_error: 0.413430
- stable_mean_abs_rel_error: 0.094018
- stable_metric_min_predicted: 1000.0
- raw_output: `experiments/hot_fetch_combo_linearity/output/raw/trial_071.txt`

## Modules

  idx | module          | case                                                            | repeat_count | source                           
  ----+-----------------+-----------------------------------------------------------------+--------------+----------------------------------
  1   | fetch_pressure  | fpress_b128_d1_bp2_s16_a512_r1_lin_n512_p1_np512                | 100          | augmented_module_library.csv#7697
  2   | fetch_amplifier | fetch_b64_d2_bp4_s16_r1_cold_512k_nstr_n65536_p128_np512_l2_sn8 | 100          | augmented_module_library.csv#895 
  3   | hot_region_loop | hot_b64_bp4_r1_hot_4k_rand_n512_p1_np512_l3                     | 100          | augmented_module_library.csv#218 
  4   | hot_region_loop | hot_b64_bp4_r1_dtlb_128m_pstr_n32768_p32768_np1_l3_sp1          | 100          | augmented_module_library.csv#308 

## Predicted Sum vs Measured Combo

  metric             | predicted_sum | measured      | delta        | rel_error  
  -------------------+---------------+---------------+--------------+------------
  instructions:u     | 811535.206159 | 821578.000000 | 10042.793841 | +1.24%     
  br_retired:u       | 158704.626062 | 160371.000000 | 1666.373938  | +1.05%     
  br_mis_pred:u      | 15640.326829  | 16685.000000  | 1044.673171  | +6.68%     
  l1i_cache:u        | 272750.314654 | 285919.000000 | 13168.685346 | +4.83%     
  l1i_cache_refill:u | 0.864959      | 1446.000000   | 1445.135041  | +167075.54%
  l1d_cache:u        | 192132.338975 | 194211.000000 | 2078.661025  | +1.08%     
  l1d_cache_refill:u | 20503.962764  | 20330.000000  | -173.962764  | -0.85%     
  l1d_tlb:u          | 272130.003965 | 275237.000000 | 3106.996035  | +1.14%     
  l1d_tlb_refill:u   | 19699.911570  | 19914.000000  | 214.088430   | +1.09%     
  l2d_cache:u        | 150095.070932 | 162203.000000 | 12107.929068 | +8.07%     
  l2d_cache_refill:u | 43939.222898  | 62105.000000  | 18165.777102 | +41.34%    
  l2d_tlb:u          | 19718.736122  | 19956.000000  | 237.263878   | +1.20%     
  l2d_tlb_refill:u   | 19242.461442  | 19423.000000  | 180.538558   | +0.94%     
  ll_cache:u         | 43615.306436  | 58295.000000  | 14679.693564 | +33.66%    
  ll_cache_miss:u    | 36981.689355  | 47508.000000  | 10526.310645 | +28.46%    
