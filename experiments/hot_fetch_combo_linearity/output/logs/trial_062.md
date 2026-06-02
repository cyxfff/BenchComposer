# Trial 062

## Summary

- status: ok
- elapsed_seconds: 9.708
- max_abs_rel_error: 4999.171247
- mean_abs_rel_error: 333.312862
- stable_max_abs_rel_error: 4999.171247
- stable_mean_abs_rel_error: 333.312862
- stable_metric_min_predicted: 1000.0
- raw_output: `experiments/hot_fetch_combo_linearity/output/raw/trial_062.txt`

## Modules

  idx | module              | case                                                           | repeat_count | source                           
  ----+---------------------+----------------------------------------------------------------+--------------+----------------------------------
  1   | fetch_amplifier     | fetch_b64_d1_bp4_s16_r1_cold_128k_nstr_n16384_p32_np512_l4_sn4 | 100          | augmented_module_library.csv#562 
  2   | hot_region_loop     | hot_b64_bp2_r1_dtlb_128m_rand_n32768_p32768_np1_l2             | 5000         | augmented_module_library.csv#102 
  3   | cold_block_sequence | cold_b7000_d1_linear_cold_128k_rand_n16384_p32_np512_l4        | 5000         | augmented_module_library.csv#3929
  4   | hot_region_loop     | hot_b64_bp3_r1_cold_128k_nstr_n16384_p32_np512_l2_sn1          | 100          | augmented_module_library.csv#133 

## Predicted Sum vs Measured Combo

  metric             | predicted_sum     | measured          | delta            | rel_error  
  -------------------+-------------------+-------------------+------------------+------------
  instructions:u     | 1091642509.821688 | 1091452326.000000 | -190183.821688   | -0.02%     
  br_retired:u       | 105840054.071996  | 105793928.000000  | -46126.071996    | -0.04%     
  br_mis_pred:u      | 35145116.925863   | 35167542.000000   | 22425.074137     | +0.06%     
  l1i_cache:u        | 536199194.979497  | 515380488.000000  | -20818706.979497 | -3.88%     
  l1i_cache_refill:u | 15688.701672      | 78446195.000000   | 78430506.298328  | +499917.12%
  l1d_cache:u        | 331461793.479075  | 333166010.000000  | 1704216.520925   | +0.51%     
  l1d_cache_refill:u | 83817205.490013   | 85419303.000000   | 1602097.509987   | +1.91%     
  l1d_tlb:u          | 450081301.140406  | 458104057.000000  | 8022755.859594   | +1.78%     
  l1d_tlb_refill:u   | 1340562.751263    | 1336483.000000    | -4079.751263     | -0.30%     
  l2d_cache:u        | 340539580.397994  | 339333205.000000  | -1206375.397994  | -0.35%     
  l2d_cache_refill:u | 111463588.760228  | 108149103.000000  | -3314485.760228  | -2.97%     
  l2d_tlb:u          | 1583888.712477    | 1512376.000000    | -71512.712477    | -4.52%     
  l2d_tlb_refill:u   | 642199.968488     | 642131.000000     | -68.968488       | -0.01%     
  ll_cache:u         | 33146861.393792   | 30027132.000000   | -3119729.393792  | -9.41%     
  ll_cache_miss:u    | 1962745.180334    | 1444928.000000    | -517817.180334   | -26.38%    
