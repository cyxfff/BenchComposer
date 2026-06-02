# Trial 002

## Summary

- status: ok
- elapsed_seconds: 3.190
- max_abs_rel_error: 23478.018441
- mean_abs_rel_error: 1620.321340
- stable_max_abs_rel_error: 0.678300
- stable_mean_abs_rel_error: 0.179227
- stable_metric_min_predicted: 1000.0
- raw_output: `experiments/hot_fetch_combo_linearity/output/raw/trial_002.txt`

## Modules

  idx | module          | case                                                             | repeat_count | source                           
  ----+-----------------+------------------------------------------------------------------+--------------+----------------------------------
  1   | hot_region_loop | hot_b64_bp4_r1_cold_1m_nstr_n131072_p256_np512_l0_sn16           | 5000         | augmented_module_library.csv#283 
  2   | fetch_amplifier | fetch_b128_d4_bp4_s16_r1_cold_1m_nstr_n131072_p256_np512_l2_sn16 | 100          | augmented_module_library.csv#2181
  3   | fetch_amplifier | fetch_b64_d4_bp1_s16_r1_cold_512k_nstr_n65536_p128_np512_l0_sn4  | 100          | augmented_module_library.csv#991 
  4   | fetch_amplifier | fetch_b128_d1_bp1_s16_r1_cold_512k_nstr_n65536_p128_np512_l1_sn8 | 100          | augmented_module_library.csv#1311

## Predicted Sum vs Measured Combo

  metric             | predicted_sum  | measured       | delta         | rel_error   
  -------------------+----------------+----------------+---------------+-------------
  instructions:u     | 6056369.051000 | 5988382.000000 | -67987.051000 | -1.12%      
  br_retired:u       | 1470552.714000 | 1452676.000000 | -17876.714000 | -1.22%      
  br_mis_pred:u      | 18859.703000   | 17986.000000   | -873.703000   | -4.63%      
  l1i_cache:u        | 1004022.375000 | 976907.000000  | -27115.375000 | -2.70%      
  l1i_cache_refill:u | 0.068870       | 1617.000000    | 1616.931130   | +2347801.84%
  l1d_cache:u        | 198657.485000  | 165018.000000  | -33639.485000 | -16.93%     
  l1d_cache_refill:u | 6739.445000    | 7698.000000    | 958.555000    | +14.22%     
  l1d_tlb:u          | 240815.766000  | 206682.000000  | -34133.766000 | -14.17%     
  l1d_tlb_refill:u   | 1175.141000    | 1363.000000    | 187.859000    | +15.99%     
  l2d_cache:u        | 160843.750000  | 163102.000000  | 2258.250000   | +1.40%      
  l2d_cache_refill:u | 40966.388000   | 56922.000000   | 15955.612000  | +38.95%     
  l2d_tlb:u          | 1184.818000    | 1405.000000    | 220.182000    | +18.58%     
  l2d_tlb_refill:u   | 0.212000       | 175.000000     | 174.788000    | +82447.17%  
  ll_cache:u         | 40934.942000   | 55361.000000   | 14426.058000  | +35.24%     
  ll_cache_miss:u    | 4696.921000    | 1511.000000    | -3185.921000  | -67.83%     
