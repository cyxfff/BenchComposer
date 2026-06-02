# Trial 073

## Summary

- status: ok
- elapsed_seconds: 2.959
- max_abs_rel_error: 1903.321251
- mean_abs_rel_error: 140.680645
- stable_max_abs_rel_error: 0.711078
- stable_mean_abs_rel_error: 0.176892
- stable_metric_min_predicted: 1000.0
- raw_output: `experiments/hot_fetch_combo_linearity/output/raw/trial_073.txt`

## Modules

  idx | module          | case                                                             | repeat_count | source                           
  ----+-----------------+------------------------------------------------------------------+--------------+----------------------------------
  1   | fetch_amplifier | fetch_b128_d4_bp1_s16_r1_cold_128k_nstr_n16384_p32_np512_l3_sn16 | 100          | augmented_module_library.csv#1925
  2   | fetch_pressure  | fpress_b128_d1_bp4_s16_a512_r1_lin_n512_p1_np512                 | 100          | augmented_module_library.csv#7698
  3   | hot_region_loop | hot_b64_bp3_r1_hot_4k_nstr_n512_p1_np512_l2_sn1                  | 100          | augmented_module_library.csv#107 
  4   | hot_region_loop | hot_b64_bp4_r1_cold_1m_nstr_n131072_p256_np512_l3_sn16           | 100          | augmented_module_library.csv#295 

## Predicted Sum vs Measured Combo

  metric             | predicted_sum | measured      | delta         | rel_error  
  -------------------+---------------+---------------+---------------+------------
  instructions:u     | 933126.151000 | 942875.000000 | 9748.849000   | +1.04%     
  br_retired:u       | 171502.864000 | 173138.000000 | 1635.136000   | +0.95%     
  br_mis_pred:u      | 15591.836000  | 16460.000000  | 868.164000    | +5.57%     
  l1i_cache:u        | 284303.575000 | 303496.000000 | 19192.425000  | +6.75%     
  l1i_cache_refill:u | 0.821290      | 1564.000000   | 1563.178710   | +190332.13%
  l1d_cache:u        | 210639.752000 | 212747.000000 | 2107.248000   | +1.00%     
  l1d_cache_refill:u | 13827.797000  | 10863.000000  | -2964.797000  | -21.44%    
  l1d_tlb:u          | 251357.165000 | 255524.000000 | 4166.835000   | +1.66%     
  l1d_tlb_refill:u   | 1383.591000   | 1568.000000   | 184.409000    | +13.33%    
  l2d_cache:u        | 217743.420000 | 202068.000000 | -15675.420000 | -7.20%     
  l2d_cache_refill:u | 26479.817000  | 38164.000000  | 11684.183000  | +44.12%    
  l2d_tlb:u          | 1386.012000   | 1615.000000   | 228.988000    | +16.52%    
  l2d_tlb_refill:u   | 0.501000      | 103.000000    | 102.499000    | +20458.88% 
  ll_cache:u         | 26398.262000  | 36763.000000  | 10364.738000  | +39.26%    
  ll_cache_miss:u    | 3388.455000   | 979.000000    | -2409.455000  | -71.11%    
