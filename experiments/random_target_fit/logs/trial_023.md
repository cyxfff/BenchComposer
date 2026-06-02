# Trial 023

## Summary

- elapsed_seconds: 17.666
- fit_feasible_continuous: False
- fit_feasible_integer: False
- integer_max_box_violation: 0.899967
- fit_vs_perturbed_max_abs_rel_error: 0.999967
- fit_vs_perturbed_rms_rel_error: 0.660762

## Random Source Templates

  template | module              | case                                                            | random_repeat | source                            | params_json
  ---------+---------------------+-----------------------------------------------------------------+---------------+-----------------------------------+------------
  S1       | cold_block_sequence | cold_b1000_d4_linear_cold_128k_nstr_n16384_p32_np512_l2_sn16    | 73            | augmented_module_library.csv#2446 |            
  S2       | fetch_amplifier     | fetch_b128_d4_bp1_s16_r1_cold_128k_nstr_n16384_p32_np512_l4_sn1 | 21            | augmented_module_library.csv#1926 |            

## Fitted Integer Templates

  template | module          | case                                                             | repeat_count | source                           
  ---------+-----------------+------------------------------------------------------------------+--------------+----------------------------------
  F1       | fetch_amplifier | fetch_b128_d2_bp1_s16_r1_cold_128k_nstr_n16384_p32_np512_l4_sn16 | 295          | augmented_module_library.csv#1614
  F2       | hot_region_loop | hot_b64_bp2_r1_cold_512k_nstr_n65536_p128_np512_l1_sn8           | 174          | augmented_module_library.csv#51  

## Metrics

  metric             | original       | perturb | perturbed      | fitted         | fit_vs_perturbed
  -------------------+----------------+---------+----------------+----------------+-----------------
  instructions:u     | 1580363.010166 | -7.21%  | 1466358.345141 | 1175824.695780 | -19.81%         
  br_retired:u       | 117262.426569  | -4.15%  | 112391.981594  | 141237.635840  | +25.67%         
  br_mis_pred:u      | 18816.168999   | -8.19%  | 17275.294699   | 18514.001710   | +7.17%          
  l1i_cache:u        | 474495.497729  | -1.60%  | 466920.473221  | 391441.238930  | -16.17%         
  l1i_cache_refill:u | 1228.356679    | +3.17%  | 1267.280162    | 13.501050      | -98.93%         
  l1i_tlb:u          | 474495.497729  | +1.18%  | 480092.384566  | 391441.238930  | -18.47%         
  l1i_tlb_refill:u   | 0.115340       | +2.93%  | 0.118718       | 0.001030       | -99.13%         
  l2i_cache:u        | 1228.356095    | +1.34%  | 1244.866656    | 13.506270      | -98.92%         
  l2i_cache_refill:u | 441.469225     | -5.75%  | 416.095259     | 0.013740       | -100.00%        
  l2i_tlb:u          | 0.151252       | -7.11%  | 0.140504       | 0.003550       | -97.47%         
  l2i_tlb_refill:u   | 0.002145       | -7.57%  | 0.001982       | 0.000570       | -71.25%         
  l1d_cache:u        | 253706.043288  | -8.69%  | 231658.557431  | 267155.571180  | +15.32%         
  l1d_cache_refill:u | 23909.536937   | +9.13%  | 26092.487542   | 22941.299540   | -12.08%         
  l1d_tlb:u          | 262575.957566  | +5.65%  | 277423.997370  | 277031.592330  | -0.14%          
  l1d_tlb_refill:u   | 3012.092041    | +1.12%  | 3045.860773    | 3165.663470    | +3.93%          
  l2d_cache:u        | 722865.684488  | -4.64%  | 689328.604013  | 575413.810660  | -16.53%         
  l2d_cache_refill:u | 19831.031358   | +8.76%  | 21568.499725   | 3860.937210    | -82.10%         
  l2d_tlb:u          | 3014.604120    | +7.66%  | 3245.623253    | 3201.421710    | -1.36%          
  l2d_tlb_refill:u   | 0.120548       | +8.94%  | 0.131331       | 0.000250       | -99.81%         
  ll_cache:u         | 300.548331     | +6.73%  | 320.763187     | 22.156070      | -93.09%         
  ll_cache_miss:u    | 122.653805     | +2.80%  | 126.090566     | 0.208900       | -99.83%         
