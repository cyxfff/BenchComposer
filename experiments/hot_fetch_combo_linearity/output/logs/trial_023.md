# Trial 023

## Summary

- status: ok
- elapsed_seconds: 2.881
- max_abs_rel_error: 13037.172570
- mean_abs_rel_error: 869.249752
- stable_max_abs_rel_error: 0.569156
- stable_mean_abs_rel_error: 0.112408
- stable_metric_min_predicted: 1000.0
- raw_output: `experiments/hot_fetch_combo_linearity/output/raw/trial_023.txt`

## Modules

  idx | module          | case                                                             | repeat_count | source                           
  ----+-----------------+------------------------------------------------------------------+--------------+----------------------------------
  1   | fetch_amplifier | fetch_b128_d1_bp4_s16_r1_hot_16k_nstr_n1024_p2_np512_l1_sn1      | 100          | augmented_module_library.csv#1481
  2   | fetch_amplifier | fetch_b128_d2_bp4_s16_r1_cold_512k_nstr_n65536_p128_np512_l1_sn4 | 100          | augmented_module_library.csv#1835
  3   | hot_region_loop | hot_b64_bp2_r1_cold_128k_rand_n16384_p32_np512_l3                | 100          | augmented_module_library.csv#43  
  4   | hot_region_loop | hot_b64_bp3_r1_dtlb_128m_rand_n32768_p32768_np1_l2               | 100          | augmented_module_library.csv#207 

## Predicted Sum vs Measured Combo

  metric             | predicted_sum | measured      | delta        | rel_error   
  -------------------+---------------+---------------+--------------+-------------
  instructions:u     | 903826.568221 | 914437.000000 | 10610.431779 | +1.17%      
  br_retired:u       | 203405.181212 | 205179.000000 | 1773.818788  | +0.87%      
  br_mis_pred:u      | 18603.519836  | 19873.000000  | 1269.480164  | +6.82%      
  l1i_cache:u        | 320837.444725 | 344032.000000 | 23194.555275 | +7.23%      
  l1i_cache_refill:u | 0.123407      | 1609.000000   | 1608.876593  | +1303717.26%
  l1d_cache:u        | 162083.614520 | 165447.000000 | 3363.385480  | +2.08%      
  l1d_cache_refill:u | 22579.495630  | 23671.000000  | 1091.504370  | +4.83%      
  l1d_tlb:u          | 229853.084925 | 235056.000000 | 5202.915075  | +2.26%      
  l1d_tlb_refill:u   | 14370.729430  | 14535.000000  | 164.270570   | +1.14%      
  l2d_cache:u        | 121642.588126 | 121939.000000 | 296.411874   | +0.24%      
  l2d_cache_refill:u | 30295.904104  | 47539.000000  | 17243.095896 | +56.92%     
  l2d_tlb:u          | 14376.423130  | 14582.000000  | 205.576870   | +1.43%      
  l2d_tlb_refill:u   | 12820.921127  | 13026.000000  | 205.078873   | +1.60%      
  ll_cache:u         | 29289.036156  | 41045.000000  | 11755.963844 | +40.14%     
  ll_cache_miss:u    | 25081.641128  | 32764.000000  | 7682.358872  | +30.63%     
