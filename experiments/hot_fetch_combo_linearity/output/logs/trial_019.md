# Trial 019

## Summary

- status: ok
- elapsed_seconds: 2.725
- max_abs_rel_error: 4040.215060
- mean_abs_rel_error: 269.375006
- stable_max_abs_rel_error: 0.076093
- stable_mean_abs_rel_error: 0.029288
- stable_metric_min_predicted: 1000.0
- raw_output: `experiments/hot_fetch_combo_linearity/output/raw/trial_019.txt`

## Modules

  idx | module          | case                                                             | repeat_count | source                           
  ----+-----------------+------------------------------------------------------------------+--------------+----------------------------------
  1   | fetch_amplifier | fetch_b128_d1_bp2_s16_r1_dtlb_128m_pstr_n32768_p32768_np1_l3_sp1 | 100          | augmented_module_library.csv#1463
  2   | fetch_amplifier | fetch_b128_d4_bp2_s16_r1_hot_4k_rand_n512_p1_np512_l2            | 100          | augmented_module_library.csv#2002
  3   | fetch_amplifier | fetch_b128_d2_bp2_s16_r1_dtlb_128m_rand_n32768_p32768_np1_l0     | 100          | augmented_module_library.csv#1780
  4   | fetch_amplifier | fetch_b64_d4_bp4_s16_r1_cold_128k_nstr_n16384_p32_np512_l1_sn16  | 100          | augmented_module_library.csv#1182

## Predicted Sum vs Measured Combo

  metric             | predicted_sum  | measured       | delta         | rel_error  
  -------------------+----------------+----------------+---------------+------------
  instructions:u     | 1068047.348317 | 1078644.000000 | 10596.651683  | +0.99%     
  br_retired:u       | 199209.264644  | 200978.000000  | 1768.735356   | +0.89%     
  br_mis_pred:u      | 23088.746460   | 24746.000000   | 1657.253540   | +7.18%     
  l1i_cache:u        | 401440.762285  | 426904.000000  | 25463.237715  | +6.34%     
  l1i_cache_refill:u | 0.517419       | 2091.000000    | 2090.482581   | +404021.51%
  l1d_cache:u        | 198576.532720  | 201719.000000  | 3142.467280   | +1.58%     
  l1d_cache_refill:u | 39629.088012   | 39655.000000   | 25.911988     | +0.07%     
  l1d_tlb:u          | 318871.945427  | 323606.000000  | 4734.054573   | +1.48%     
  l1d_tlb_refill:u   | 39026.869351   | 39228.000000   | 201.130649    | +0.52%     
  l2d_cache:u        | 242133.655488  | 231099.000000  | -11034.655488 | -4.56%     
  l2d_cache_refill:u | 95938.217308   | 93939.000000   | -1999.217308  | -2.08%     
  l2d_tlb:u          | 39085.204443   | 39371.000000   | 285.795557    | +0.73%     
  l2d_tlb_refill:u   | 38512.010984   | 38589.000000   | 76.989016     | +0.20%     
  ll_cache:u         | 95082.057666   | 87847.000000   | -7235.057666  | -7.61%     
  ll_cache_miss:u    | 85750.379665   | 79943.000000   | -5807.379665  | -6.77%     
