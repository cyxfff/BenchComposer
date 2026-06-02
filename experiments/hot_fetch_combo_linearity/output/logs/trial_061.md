# Trial 061

## Summary

- status: ok
- elapsed_seconds: 7.457
- max_abs_rel_error: 99.475820
- mean_abs_rel_error: 7.753349
- stable_max_abs_rel_error: 99.475820
- stable_mean_abs_rel_error: 7.211919
- stable_metric_min_predicted: 1000.0
- raw_output: `experiments/hot_fetch_combo_linearity/output/raw/trial_061.txt`

## Modules

  idx | module              | case                                                            | repeat_count | source                           
  ----+---------------------+-----------------------------------------------------------------+--------------+----------------------------------
  1   | cold_block_sequence | cold_b11500_d4_linear_cold_512k_nstr_n65536_p128_np512_l1_sn8   | 100          | augmented_module_library.csv#5406
  2   | fetch_amplifier     | fetch_b64_d1_bp1_s16_r1_cold_128k_nstr_n16384_p32_np512_l4_sn16 | 5000         | augmented_module_library.csv#354 
  3   | hot_region_loop     | hot_b64_bp3_r1_cold_512k_nstr_n65536_p128_np512_l0_sn16         | 100          | augmented_module_library.csv#153 
  4   | fetch_amplifier     | fetch_b64_d2_bp4_s16_r1_cold_128k_nstr_n16384_p32_np512_l4_sn8  | 100          | augmented_module_library.csv#878 

## Predicted Sum vs Measured Combo

  metric             | predicted_sum   | measured        | delta          | rel_error
  -------------------+-----------------+-----------------+----------------+----------
  instructions:u     | 33146838.595163 | 33078419.000000 | -68419.595163  | -0.21%   
  br_retired:u       | 3120944.611824  | 3102978.000000  | -17966.611824  | -0.58%   
  br_mis_pred:u      | 595813.329563   | 617721.000000   | 21907.670437   | +3.68%   
  l1i_cache:u        | 11818247.538947 | 12457722.000000 | 639474.461053  | +5.41%   
  l1i_cache_refill:u | 23076.159124    | 2318596.000000  | 2295519.840876 | +9947.58%
  l1d_cache:u        | 5666260.843300  | 5603387.000000  | -62873.843300  | -1.11%   
  l1d_cache_refill:u | 477627.527200   | 400605.000000   | -77022.527200  | -16.13%  
  l1d_tlb:u          | 6822766.202007  | 6688530.000000  | -134236.202007 | -1.97%   
  l1d_tlb_refill:u   | 71699.809634    | 61843.000000    | -9856.809634   | -13.75%  
  l2d_cache:u        | 12612177.551493 | 11827994.000000 | -784183.551493 | -6.22%   
  l2d_cache_refill:u | 3822574.928208  | 3897919.000000  | 75344.071792   | +1.97%   
  l2d_tlb:u          | 71712.400303    | 61927.000000    | -9785.400303   | -13.65%  
  l2d_tlb_refill:u   | 16.469352       | 269.000000      | 252.530648     | +1533.34%
  ll_cache:u         | 1513882.453283  | 1570832.000000  | 56949.546717   | +3.76%   
  ll_cache_miss:u    | 36137.854233    | 6979.000000     | -29158.854233  | -80.69%  
