# Trial 037

## Summary

- status: ok
- elapsed_seconds: 2.799
- max_abs_rel_error: 2231.249580
- mean_abs_rel_error: 152.608809
- stable_max_abs_rel_error: 2.355457
- stable_mean_abs_rel_error: 0.413001
- stable_metric_min_predicted: 1000.0
- raw_output: `experiments/hot_fetch_combo_linearity/output/raw/trial_037.txt`

## Modules

  idx | module          | case                                                         | repeat_count | source                           
  ----+-----------------+--------------------------------------------------------------+--------------+----------------------------------
  1   | fetch_amplifier | fetch_b128_d2_bp2_s16_r1_hot_16k_rand_n1024_p2_np512_l0      | 100          | augmented_module_library.csv#1695
  2   | fetch_amplifier | fetch_b128_d4_bp2_s16_r1_cold_512k_rand_n65536_p128_np512_l2 | 100          | augmented_module_library.csv#2062
  3   | fetch_pressure  | fpress_b128_d1_bp4_s16_a512_r1_lin_n512_p1_np512             | 100          | augmented_module_library.csv#7698
  4   | hot_region_loop | hot_b64_bp2_r1_hot_16k_rand_n1024_p2_np512_l4                | 100          | augmented_module_library.csv#19  

## Predicted Sum vs Measured Combo

  metric             | predicted_sum  | measured       | delta        | rel_error  
  -------------------+----------------+----------------+--------------+------------
  instructions:u     | 1083830.042871 | 1093644.000000 | 9813.957129  | +0.91%     
  br_retired:u       | 202803.624304  | 204448.000000  | 1644.375696  | +0.81%     
  br_mis_pred:u      | 21574.503858   | 22970.000000   | 1395.496142  | +6.47%     
  l1i_cache:u        | 380122.574231  | 398699.000000  | 18576.425769 | +4.89%     
  l1i_cache_refill:u | 0.826520       | 1845.000000    | 1844.173480  | +223124.96%
  l1d_cache:u        | 222746.861281  | 224743.000000  | 1996.138719  | +0.90%     
  l1d_cache_refill:u | 21375.059467   | 21680.000000   | 304.940533   | +1.43%     
  l1d_tlb:u          | 282343.245566  | 286011.000000  | 3667.754434  | +1.30%     
  l1d_tlb_refill:u   | 19447.218897   | 19611.000000   | 163.781103   | +0.84%     
  l2d_cache:u        | 54635.599490   | 71187.000000   | 16551.400510 | +30.29%    
  l2d_cache_refill:u | 5947.327406    | 19956.000000   | 14008.672594 | +235.55%   
  l2d_tlb:u          | 19461.028342   | 19644.000000   | 182.971658   | +0.94%     
  l2d_tlb_refill:u   | 0.613363       | 33.000000      | 32.386637    | +5280.17%  
  ll_cache:u         | 5866.968777    | 18263.000000   | 12396.031223 | +211.29%   
  ll_cache_miss:u    | 266.234117     | 233.000000     | -33.234117   | -12.48%    
