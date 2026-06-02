# Trial 072

## Summary

- status: ok
- elapsed_seconds: 3.074
- max_abs_rel_error: 46761.589928
- mean_abs_rel_error: 3117.993546
- stable_max_abs_rel_error: 0.910500
- stable_mean_abs_rel_error: 0.139047
- stable_metric_min_predicted: 1000.0
- raw_output: `experiments/hot_fetch_combo_linearity/output/raw/trial_072.txt`

## Modules

  idx | module          | case                                                           | repeat_count | source                          
  ----+-----------------+----------------------------------------------------------------+--------------+---------------------------------
  1   | fetch_amplifier | fetch_b64_d1_bp4_s16_r1_cold_1m_nstr_n131072_p256_np512_l2_sn1 | 100          | augmented_module_library.csv#603
  2   | fetch_amplifier | fetch_b64_d2_bp2_s16_r1_hot_16k_nstr_n1024_p2_np512_l2_sn1     | 100          | augmented_module_library.csv#747
  3   | fetch_amplifier | fetch_b64_d1_bp2_s16_r1_cold_1m_nstr_n131072_p256_np512_l0_sn4 | 100          | augmented_module_library.csv#491
  4   | hot_region_loop | hot_b64_bp4_r1_cold_512k_nstr_n65536_p128_np512_l1_sn16        | 5000         | augmented_module_library.csv#262

## Predicted Sum vs Measured Combo

  metric             | predicted_sum  | measured       | delta         | rel_error   
  -------------------+----------------+----------------+---------------+-------------
  instructions:u     | 6241169.609000 | 6173242.000000 | -67927.609000 | -1.09%      
  br_retired:u       | 1455352.786000 | 1437477.000000 | -17875.786000 | -1.23%      
  br_mis_pred:u      | 14660.395000   | 16388.000000   | 1727.605000   | +11.78%     
  l1i_cache:u        | 989716.213000  | 990065.000000  | 348.787000    | +0.04%      
  l1i_cache_refill:u | 0.031970       | 1495.000000    | 1494.968030   | +4676158.99%
  l1d_cache:u        | 531563.864000  | 500280.000000  | -31283.864000 | -5.89%      
  l1d_cache_refill:u | 64150.060000   | 75312.000000   | 11161.940000  | +17.40%     
  l1d_tlb:u          | 609912.739000  | 577778.000000  | -32134.739000 | -5.27%      
  l1d_tlb_refill:u   | 11338.655000   | 11509.000000   | 170.345000    | +1.50%      
  l2d_cache:u        | 1539280.780000 | 1475207.000000 | -64073.780000 | -4.16%      
  l2d_cache_refill:u | 159713.696000  | 128935.000000  | -30778.696000 | -19.27%     
  l2d_tlb:u          | 11343.085000   | 11583.000000   | 239.915000    | +2.12%      
  l2d_tlb_refill:u   | 9.726000       | 73.000000      | 63.274000     | +650.57%    
  ll_cache:u         | 159657.073000  | 127773.000000  | -31884.073000 | -19.97%     
  ll_cache_miss:u    | 31039.173000   | 2778.000000    | -28261.173000 | -91.05%     
