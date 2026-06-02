# Trial 036

## Summary

- status: ok
- elapsed_seconds: 3.138
- max_abs_rel_error: 1000.184296
- mean_abs_rel_error: 66.924796
- stable_max_abs_rel_error: 0.636506
- stable_mean_abs_rel_error: 0.226045
- stable_metric_min_predicted: 1000.0
- raw_output: `experiments/hot_fetch_combo_linearity/output/raw/trial_036.txt`

## Modules

  idx | module          | case                                                           | repeat_count | source                           
  ----+-----------------+----------------------------------------------------------------+--------------+----------------------------------
  1   | fetch_pressure  | fpress_b256_d1_bp2_s16_a2048_r1_lin_n512_p1_np512              | 5000         | augmented_module_library.csv#7699
  2   | fetch_amplifier | fetch_b64_d1_bp2_s16_r1_cold_1m_nstr_n131072_p256_np512_l3_sn1 | 100          | augmented_module_library.csv#502 
  3   | fetch_amplifier | fetch_b128_d2_bp4_s16_r1_hot_16k_rand_n1024_p2_np512_l3        | 100          | augmented_module_library.csv#1803
  4   | fetch_pressure  | fpress_b256_d1_bp2_s16_a2048_r1_lin_n512_p1_np512              | 100          | augmented_module_library.csv#7699

## Predicted Sum vs Measured Combo

  metric             | predicted_sum   | measured        | delta          | rel_error  
  -------------------+-----------------+-----------------+----------------+------------
  instructions:u     | 46494094.217000 | 46382830.000000 | -111264.217000 | -0.24%     
  br_retired:u       | 6703593.486000  | 6677251.000000  | -26342.486000  | -0.39%     
  br_mis_pred:u      | 1302937.721000  | 1323889.000000  | 20951.279000   | +1.61%     
  l1i_cache:u        | 18616091.725000 | 18762294.000000 | 146202.275000  | +0.79%     
  l1i_cache_refill:u | 4.328873        | 4334.000000     | 4329.671127    | +100018.43%
  l1d_cache:u        | 17264504.435000 | 17184778.000000 | -79726.435000  | -0.46%     
  l1d_cache_refill:u | 2996.343000     | 1165.000000     | -1831.343000   | -61.12%    
  l1d_tlb:u          | 21151462.673000 | 21109939.000000 | -41523.673000  | -0.20%     
  l1d_tlb_refill:u   | 568.504000      | 278.000000      | -290.504000    | -51.10%    
  l2d_cache:u        | 29790.509000    | 14546.000000    | -15244.509000  | -51.17%    
  l2d_cache_refill:u | 16110.307000    | 5856.000000     | -10254.307000  | -63.65%    
  l2d_tlb:u          | 697.340000      | 325.000000      | -372.340000    | -53.39%    
  l2d_tlb_refill:u   | 51.083000       | 49.000000       | -2.083000      | -4.08%     
  ll_cache:u         | 6384.677000     | 3421.000000     | -2963.677000   | -46.42%    
  ll_cache_miss:u    | 293.081000      | 193.000000      | -100.081000    | -34.15%    
