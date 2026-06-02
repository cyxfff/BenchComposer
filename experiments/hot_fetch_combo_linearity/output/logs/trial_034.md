# Trial 034

## Summary

- status: ok
- elapsed_seconds: 3.452
- max_abs_rel_error: 34999.929887
- mean_abs_rel_error: 2351.922168
- stable_max_abs_rel_error: 0.909485
- stable_mean_abs_rel_error: 0.210132
- stable_metric_min_predicted: 1000.0
- raw_output: `experiments/hot_fetch_combo_linearity/output/raw/trial_034.txt`

## Modules

  idx | module          | case                                                            | repeat_count | source                           
  ----+-----------------+-----------------------------------------------------------------+--------------+----------------------------------
  1   | fetch_amplifier | fetch_b64_d2_bp4_s16_r1_cold_1m_nstr_n131072_p256_np512_l3_sn1  | 100          | augmented_module_library.csv#922 
  2   | fetch_amplifier | fetch_b128_d4_bp1_s16_r1_cold_512k_rand_n65536_p128_np512_l0    | 100          | augmented_module_library.csv#1955
  3   | fetch_amplifier | fetch_b128_d1_bp2_s16_r1_cold_128k_nstr_n16384_p32_np512_l1_sn4 | 100          | augmented_module_library.csv#1390
  4   | fetch_amplifier | fetch_b128_d4_bp1_s16_r1_cold_1m_nstr_n131072_p256_np512_l4_sn1 | 100          | augmented_module_library.csv#1976

## Predicted Sum vs Measured Combo

  metric             | predicted_sum  | measured       | delta        | rel_error   
  -------------------+----------------+----------------+--------------+-------------
  instructions:u     | 1063220.229000 | 1073544.000000 | 10323.771000 | +0.97%      
  br_retired:u       | 170403.959000  | 172148.000000  | 1744.041000  | +1.02%      
  br_mis_pred:u      | 21259.380000   | 22893.000000   | 1633.620000  | +7.68%      
  l1i_cache:u        | 374751.940000  | 407317.000000  | 32565.060000 | +8.69%      
  l1i_cache_refill:u | 0.053770       | 1882.000000    | 1881.946230  | +3499992.99%
  l1d_cache:u        | 202717.105000  | 205240.000000  | 2522.895000  | +1.24%      
  l1d_cache_refill:u | 2992.499000    | 3634.000000    | 641.501000   | +21.44%     
  l1d_tlb:u          | 242940.104000  | 246870.000000  | 3929.896000  | +1.62%      
  l1d_tlb_refill:u   | 289.237000     | 458.000000     | 168.763000   | +58.35%     
  l2d_cache:u        | 65375.957000   | 60509.000000   | -4866.957000 | -7.44%      
  l2d_cache_refill:u | 7314.015000    | 13966.000000   | 6651.985000  | +90.95%     
  l2d_tlb:u          | 295.505000     | 495.000000     | 199.495000   | +67.51%     
  l2d_tlb_refill:u   | 0.445000       | 113.000000     | 112.555000   | +25293.26%  
  ll_cache:u         | 7309.340000    | 12358.000000   | 5048.660000  | +69.07%     
  ll_cache_miss:u    | 60.906000      | 1438.000000    | 1377.094000  | +2261.02%   
