# Trial 040

## Summary

- status: ok
- elapsed_seconds: 6.655
- max_abs_rel_error: 97.413344
- mean_abs_rel_error: 11.692662
- stable_max_abs_rel_error: 97.413344
- stable_mean_abs_rel_error: 7.020566
- stable_metric_min_predicted: 1000.0
- raw_output: `experiments/hot_fetch_combo_linearity/output/raw/trial_040.txt`

## Modules

  idx | module              | case                                                         | repeat_count | source                           
  ----+---------------------+--------------------------------------------------------------+--------------+----------------------------------
  1   | fetch_amplifier     | fetch_b128_d4_bp4_s16_r1_cold_512k_rand_n65536_p128_np512_l2 | 100          | augmented_module_library.csv#2167
  2   | cold_block_sequence | cold_b7000_d2_linear_cold_1m_nstr_n131072_p256_np512_l4_sn8  | 100          | augmented_module_library.csv#4078
  3   | fetch_pressure      | fpress_b128_d1_bp2_s16_a512_r1_lin_n512_p1_np512             | 100          | augmented_module_library.csv#7697
  4   | hot_region_loop     | hot_b64_bp4_r1_cold_1m_rand_n131072_p256_np512_l3            | 100          | augmented_module_library.csv#303 

## Predicted Sum vs Measured Combo

  metric             | predicted_sum   | measured        | delta          | rel_error
  -------------------+-----------------+-----------------+----------------+----------
  instructions:u     | 18654472.944296 | 18664120.000000 | 9647.055704    | +0.05%   
  br_retired:u       | 1564851.211734  | 1566448.000000  | 1596.788266    | +0.10%   
  br_mis_pred:u      | 365876.933578   | 367346.000000   | 1469.066422    | +0.40%   
  l1i_cache:u        | 6519925.584025  | 7372316.000000  | 852390.415975  | +13.07%  
  l1i_cache_refill:u | 15691.093610    | 1544213.000000  | 1528521.906390 | +9741.33%
  l1d_cache:u        | 4747370.496261  | 4752249.000000  | 4878.503739    | +0.10%   
  l1d_cache_refill:u | 532777.166055   | 512442.000000   | -20335.166055  | -3.82%   
  l1d_tlb:u          | 4969189.531472  | 4995015.000000  | 25825.468528   | +0.52%   
  l1d_tlb_refill:u   | 90826.193352    | 91657.000000    | 830.806648     | +0.91%   
  l2d_cache:u        | 13170002.359186 | 13807789.000000 | 637786.640814  | +4.84%   
  l2d_cache_refill:u | 4796322.422643  | 4804251.000000  | 7928.577357    | +0.17%   
  l2d_tlb:u          | 91593.186588    | 92510.000000    | 916.813412     | +1.00%   
  l2d_tlb_refill:u   | 9.397965        | 734.000000      | 724.602035     | +7710.20%
  ll_cache:u         | 3227938.398965  | 3256929.000000  | 28990.601035   | +0.90%   
  ll_cache_miss:u    | 24143.581367    | 9279.000000     | -14864.581367  | -61.57%  
