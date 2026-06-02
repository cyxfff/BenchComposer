# Trial 001

## Summary

- status: ok
- elapsed_seconds: 18.639
- max_abs_rel_error: 107.689182
- mean_abs_rel_error: 7.416790
- stable_max_abs_rel_error: 1.590613
- stable_mean_abs_rel_error: 0.254476
- stable_metric_min_predicted: 1000.0
- raw_output: `experiments/hot_fetch_combo_linearity/single_100_hot_r100_linear/raw/trial_001.txt`

## Modules

  idx | module          | case                                                             | repeat_count | source                           
  ----+-----------------+------------------------------------------------------------------+--------------+----------------------------------
  1   | hot_region_loop | hot_b64_bp3_r1_dtlb_128m_rand_n32768_p32768_np1_l2               | 100          | augmented_module_library.csv#207 
  2   | hot_region_loop | hot_b64_bp3_r1_cold_1m_rand_n131072_p256_np512_l0                | 100          | augmented_module_library.csv#195 
  3   | hot_region_loop | hot_b64_bp3_r1_cold_512k_nstr_n65536_p128_np512_l3_sn4           | 100          | augmented_module_library.csv#163 
  4   | hot_region_loop | hot_b64_bp2_r1_cold_1m_nstr_n131072_p256_np512_l2_sn1            | 100          | augmented_module_library.csv#78  
  5   | hot_region_loop | hot_b64_bp3_r1_hot_4k_rand_n512_p1_np512_l1                      | 100          | augmented_module_library.csv#111 
  6   | hot_region_loop | hot_b64_bp3_r1_cold_512k_nstr_n65536_p128_np512_l3_sn1           | 100          | augmented_module_library.csv#162 
  7   | hot_region_loop | hot_b64_bp3_r1_cold_512k_nstr_n65536_p128_np512_l3_sn4           | 100          | augmented_module_library.csv#163 
  8   | hot_region_loop | hot_b64_bp3_r1_hot_4k_nstr_n512_p1_np512_l0_sn1                  | 100          | augmented_module_library.csv#105 
  9   | hot_region_loop | hot_b64_bp2_r1_cold_512k_rand_n65536_p128_np512_l0               | 100          | augmented_module_library.csv#65  
  10  | hot_region_loop | hot_b64_bp3_r1_hot_16k_rand_n1024_p2_np512_l0                    | 100          | augmented_module_library.csv#120 
  11  | fetch_amplifier | fetch_b64_d1_bp4_s16_r1_cold_512k_nstr_n65536_p128_np512_l4_sn16 | 100          | augmented_module_library.csv#589 
  12  | hot_region_loop | hot_b64_bp3_r1_hot_4k_nstr_n512_p1_np512_l3_sn1                  | 100          | augmented_module_library.csv#108 
  13  | hot_region_loop | hot_b64_bp3_r1_dtlb_128m_rand_n32768_p32768_np1_l0               | 100          | augmented_module_library.csv#205 
  14  | hot_region_loop | hot_b64_bp2_r1_cold_128k_nstr_n16384_p32_np512_l4_sn1            | 100          | augmented_module_library.csv#36  
  15  | hot_region_loop | hot_b64_bp4_r1_hot_4k_rand_n512_p1_np512_l2                      | 100          | augmented_module_library.csv#217 
  16  | hot_region_loop | hot_b64_bp4_r1_cold_512k_nstr_n65536_p128_np512_l1_sn8           | 100          | augmented_module_library.csv#261 
  17  | hot_region_loop | hot_b64_bp3_r1_hot_4k_rand_n512_p1_np512_l1                      | 100          | augmented_module_library.csv#111 
  18  | hot_region_loop | hot_b64_bp4_r1_cold_128k_nstr_n16384_p32_np512_l1_sn16           | 100          | augmented_module_library.csv#237 
  19  | hot_region_loop | hot_b64_bp2_r1_cold_1m_rand_n131072_p256_np512_l1                | 100          | augmented_module_library.csv#91  
  20  | hot_region_loop | hot_b64_bp4_r1_hot_16k_rand_n1024_p2_np512_l3                    | 100          | augmented_module_library.csv#228 
  21  | hot_region_loop | hot_b64_bp2_r1_cold_128k_nstr_n16384_p32_np512_l2_sn8            | 100          | augmented_module_library.csv#30  
  22  | hot_region_loop | hot_b64_bp3_r1_cold_512k_nstr_n65536_p128_np512_l1_sn8           | 100          | augmented_module_library.csv#156 
  23  | hot_region_loop | hot_b64_bp4_r1_cold_1m_rand_n131072_p256_np512_l2                | 100          | augmented_module_library.csv#302 
  24  | fetch_amplifier | fetch_b64_d2_bp4_s16_r1_cold_512k_rand_n65536_p128_np512_l1      | 100          | augmented_module_library.csv#906 
  25  | hot_region_loop | hot_b64_bp2_r1_cold_512k_nstr_n65536_p128_np512_l2_sn1           | 100          | augmented_module_library.csv#53  
  26  | hot_region_loop | hot_b64_bp4_r1_hot_4k_nstr_n512_p1_np512_l3_sn1                  | 100          | augmented_module_library.csv#213 
  27  | hot_region_loop | hot_b64_bp2_r1_cold_128k_rand_n16384_p32_np512_l1                | 100          | augmented_module_library.csv#41  
  28  | hot_region_loop | hot_b64_bp3_r1_hot_16k_nstr_n1024_p2_np512_l3_sn1                | 100          | augmented_module_library.csv#118 
  29  | hot_region_loop | hot_b64_bp2_r1_cold_512k_nstr_n65536_p128_np512_l3_sn8           | 100          | augmented_module_library.csv#59  
  30  | hot_region_loop | hot_b64_bp4_r1_cold_512k_nstr_n65536_p128_np512_l1_sn4           | 100          | augmented_module_library.csv#260 
  31  | hot_region_loop | hot_b64_bp2_r1_hot_16k_rand_n1024_p2_np512_l1                    | 100          | augmented_module_library.csv#16  
  32  | hot_region_loop | hot_b64_bp3_r1_cold_1m_rand_n131072_p256_np512_l2                | 100          | augmented_module_library.csv#197 
  33  | fetch_amplifier | fetch_b64_d1_bp4_s16_r1_cold_512k_nstr_n65536_p128_np512_l4_sn16 | 100          | augmented_module_library.csv#589 
  34  | hot_region_loop | hot_b64_bp4_r1_hot_4k_nstr_n512_p1_np512_l3_sn1                  | 100          | augmented_module_library.csv#213 
  35  | fetch_amplifier | fetch_b128_d2_bp1_s16_r1_cold_128k_nstr_n16384_p32_np512_l1_sn16 | 100          | augmented_module_library.csv#1602
  36  | fetch_amplifier | fetch_b64_d1_bp2_s16_r1_cold_512k_nstr_n65536_p128_np512_l2_sn16 | 100          | augmented_module_library.csv#476 
  37  | hot_region_loop | hot_b64_bp2_r1_cold_1m_rand_n131072_p256_np512_l1                | 100          | augmented_module_library.csv#91  
  38  | hot_region_loop | hot_b64_bp2_r1_hot_16k_rand_n1024_p2_np512_l0                    | 100          | augmented_module_library.csv#15  
  39  | hot_region_loop | hot_b64_bp4_r1_cold_1m_rand_n131072_p256_np512_l0                | 100          | augmented_module_library.csv#300 
  40  | hot_region_loop | hot_b64_bp4_r1_cold_1m_rand_n131072_p256_np512_l1                | 100          | augmented_module_library.csv#301 
  41  | hot_region_loop | hot_b64_bp2_r1_cold_128k_nstr_n16384_p32_np512_l4_sn1            | 100          | augmented_module_library.csv#36  
  42  | hot_region_loop | hot_b64_bp4_r1_dtlb_128m_pstr_n32768_p32768_np1_l2_sp1           | 100          | augmented_module_library.csv#307 
  43  | fetch_amplifier | fetch_b128_d4_bp1_s16_r1_hot_16k_nstr_n1024_p2_np512_l4_sn1      | 100          | augmented_module_library.csv#1904
  44  | hot_region_loop | hot_b64_bp2_r1_hot_16k_rand_n1024_p2_np512_l3                    | 100          | augmented_module_library.csv#18  
  45  | hot_region_loop | hot_b64_bp3_r1_dtlb_128m_rand_n32768_p32768_np1_l0               | 100          | augmented_module_library.csv#205 
  46  | hot_region_loop | hot_b64_bp4_r1_dtlb_128m_pstr_n32768_p32768_np1_l0_sp1           | 100          | augmented_module_library.csv#305 
  47  | hot_region_loop | hot_b64_bp2_r1_cold_1m_nstr_n131072_p256_np512_l4_sn16           | 100          | augmented_module_library.csv#89  
  48  | hot_region_loop | hot_b64_bp2_r1_cold_512k_nstr_n65536_p128_np512_l3_sn8           | 100          | augmented_module_library.csv#59  
  49  | hot_region_loop | hot_b64_bp2_r1_cold_128k_nstr_n16384_p32_np512_l2_sn8            | 100          | augmented_module_library.csv#30  
  50  | hot_region_loop | hot_b64_bp4_r1_cold_1m_nstr_n131072_p256_np512_l0_sn1            | 100          | augmented_module_library.csv#280 
  51  | hot_region_loop | hot_b64_bp2_r1_cold_512k_nstr_n65536_p128_np512_l3_sn4           | 100          | augmented_module_library.csv#58  
  52  | hot_region_loop | hot_b64_bp4_r1_dtlb_128m_rand_n32768_p32768_np1_l1               | 100          | augmented_module_library.csv#311 
  53  | hot_region_loop | hot_b64_bp4_r1_hot_4k_nstr_n512_p1_np512_l0_sn1                  | 100          | augmented_module_library.csv#210 
  54  | hot_region_loop | hot_b64_bp2_r1_cold_512k_nstr_n65536_p128_np512_l1_sn1           | 100          | augmented_module_library.csv#49  
  55  | hot_region_loop | hot_b64_bp2_r1_hot_4k_nstr_n512_p1_np512_l1_sn1                  | 100          | augmented_module_library.csv#1   
  56  | hot_region_loop | hot_b64_bp3_r1_cold_128k_nstr_n16384_p32_np512_l3_sn1            | 100          | augmented_module_library.csv#137 
  57  | hot_region_loop | hot_b64_bp2_r1_hot_16k_nstr_n1024_p2_np512_l3_sn1                | 100          | augmented_module_library.csv#13  
  58  | hot_region_loop | hot_b64_bp2_r1_cold_1m_rand_n131072_p256_np512_l2                | 100          | augmented_module_library.csv#92  
  59  | hot_region_loop | hot_b64_bp4_r1_dtlb_128m_pstr_n32768_p32768_np1_l0_sp1           | 100          | augmented_module_library.csv#305 
  60  | hot_region_loop | hot_b64_bp4_r1_cold_1m_nstr_n131072_p256_np512_l0_sn1            | 100          | augmented_module_library.csv#280 
  61  | hot_region_loop | hot_b64_bp4_r1_cold_512k_nstr_n65536_p128_np512_l2_sn16          | 100          | augmented_module_library.csv#266 
  62  | fetch_amplifier | fetch_b128_d4_bp2_s16_r1_cold_128k_nstr_n16384_p32_np512_l2_sn1  | 100          | augmented_module_library.csv#2023
  63  | hot_region_loop | hot_b64_bp2_r1_dtlb_128m_rand_n32768_p32768_np1_l3               | 100          | augmented_module_library.csv#103 
  64  | hot_region_loop | hot_b64_bp3_r1_cold_128k_rand_n16384_p32_np512_l2                | 100          | augmented_module_library.csv#147 
  65  | fetch_amplifier | fetch_b64_d4_bp2_s16_r1_cold_512k_nstr_n65536_p128_np512_l0_sn4  | 100          | augmented_module_library.csv#1096
  66  | hot_region_loop | hot_b64_bp2_r1_dtlb_128m_rand_n32768_p32768_np1_l3               | 100          | augmented_module_library.csv#103 
  67  | hot_region_loop | hot_b64_bp2_r1_cold_512k_nstr_n65536_p128_np512_l0_sn4           | 100          | augmented_module_library.csv#46  
  68  | hot_region_loop | hot_b64_bp3_r1_cold_1m_nstr_n131072_p256_np512_l2_sn4            | 100          | augmented_module_library.csv#184 
  69  | hot_region_loop | hot_b64_bp3_r1_cold_128k_rand_n16384_p32_np512_l0                | 100          | augmented_module_library.csv#145 
  70  | hot_region_loop | hot_b64_bp3_r1_cold_512k_nstr_n65536_p128_np512_l3_sn16          | 100          | augmented_module_library.csv#165 
  71  | hot_region_loop | hot_b64_bp3_r1_cold_128k_nstr_n16384_p32_np512_l2_sn4            | 100          | augmented_module_library.csv#134 
  72  | hot_region_loop | hot_b64_bp4_r1_hot_16k_nstr_n1024_p2_np512_l3_sn1                | 100          | augmented_module_library.csv#223 
  73  | hot_region_loop | hot_b64_bp3_r1_cold_1m_rand_n131072_p256_np512_l1                | 100          | augmented_module_library.csv#196 
  74  | hot_region_loop | hot_b64_bp2_r1_cold_1m_nstr_n131072_p256_np512_l0_sn1            | 100          | augmented_module_library.csv#70  
  75  | fetch_amplifier | fetch_b64_d1_bp4_s16_r1_dtlb_128m_pstr_n32768_p32768_np1_l2_sp1  | 100          | augmented_module_library.csv#622 
  76  | fetch_amplifier | fetch_b128_d2_bp4_s16_r1_cold_1m_nstr_n131072_p256_np512_l1_sn4  | 100          | augmented_module_library.csv#1860
  77  | hot_region_loop | hot_b64_bp4_r1_hot_16k_rand_n1024_p2_np512_l4                    | 100          | augmented_module_library.csv#229 
  78  | hot_region_loop | hot_b64_bp2_r1_cold_512k_nstr_n65536_p128_np512_l4_sn16          | 100          | augmented_module_library.csv#64  
  79  | hot_region_loop | hot_b64_bp2_r1_cold_128k_nstr_n16384_p32_np512_l4_sn4            | 100          | augmented_module_library.csv#37  
  80  | hot_region_loop | hot_b64_bp3_r1_hot_16k_nstr_n1024_p2_np512_l2_sn1                | 100          | augmented_module_library.csv#117 
  81  | hot_region_loop | hot_b64_bp2_r1_cold_128k_nstr_n16384_p32_np512_l1_sn16           | 100          | augmented_module_library.csv#27  
  82  | hot_region_loop | hot_b64_bp4_r1_cold_512k_nstr_n65536_p128_np512_l1_sn8           | 100          | augmented_module_library.csv#261 
  83  | hot_region_loop | hot_b64_bp3_r1_cold_512k_nstr_n65536_p128_np512_l1_sn8           | 100          | augmented_module_library.csv#156 
  84  | hot_region_loop | hot_b64_bp3_r1_hot_4k_nstr_n512_p1_np512_l0_sn1                  | 100          | augmented_module_library.csv#105 
  85  | fetch_amplifier | fetch_b64_d1_bp1_s16_r1_cold_128k_nstr_n16384_p32_np512_l4_sn8   | 100          | augmented_module_library.csv#353 
  86  | hot_region_loop | hot_b64_bp2_r1_cold_128k_nstr_n16384_p32_np512_l1_sn16           | 100          | augmented_module_library.csv#27  
  87  | hot_region_loop | hot_b64_bp4_r1_cold_1m_rand_n131072_p256_np512_l0                | 100          | augmented_module_library.csv#300 
  88  | fetch_amplifier | fetch_b128_d4_bp2_s16_r1_cold_128k_nstr_n16384_p32_np512_l2_sn8  | 100          | augmented_module_library.csv#2025
  89  | hot_region_loop | hot_b64_bp3_r1_cold_1m_nstr_n131072_p256_np512_l2_sn8            | 100          | augmented_module_library.csv#185 
  90  | hot_region_loop | hot_b64_bp3_r1_cold_512k_nstr_n65536_p128_np512_l0_sn1           | 100          | augmented_module_library.csv#150 
  91  | hot_region_loop | hot_b64_bp2_r1_cold_512k_rand_n65536_p128_np512_l0               | 100          | augmented_module_library.csv#65  
  92  | hot_region_loop | hot_b64_bp2_r1_cold_1m_rand_n131072_p256_np512_l1                | 100          | augmented_module_library.csv#91  
  93  | hot_region_loop | hot_b64_bp3_r1_dtlb_128m_pstr_n32768_p32768_np1_l2_sp1           | 100          | augmented_module_library.csv#202 
  94  | fetch_amplifier | fetch_b128_d2_bp2_s16_r1_cold_1m_nstr_n131072_p256_np512_l0_sn8  | 100          | augmented_module_library.csv#1752
  95  | hot_region_loop | hot_b64_bp2_r1_cold_512k_nstr_n65536_p128_np512_l1_sn8           | 100          | augmented_module_library.csv#51  
  96  | fetch_amplifier | fetch_b128_d4_bp2_s16_r1_cold_128k_nstr_n16384_p32_np512_l3_sn4  | 100          | augmented_module_library.csv#2028
  97  | hot_region_loop | hot_b64_bp4_r1_cold_128k_rand_n16384_p32_np512_l4                | 100          | augmented_module_library.csv#254 
  98  | hot_region_loop | hot_b64_bp4_r1_cold_128k_nstr_n16384_p32_np512_l3_sn4            | 100          | augmented_module_library.csv#243 
  99  | hot_region_loop | hot_b64_bp4_r1_cold_128k_nstr_n16384_p32_np512_l0_sn8            | 100          | augmented_module_library.csv#232 
  100 | hot_region_loop | hot_b64_bp2_r1_hot_4k_nstr_n512_p1_np512_l2_sn1                  | 100          | augmented_module_library.csv#2   

## Predicted Sum vs Measured Combo

  metric             | predicted_sum   | measured        | delta         | rel_error 
  -------------------+-----------------+-----------------+---------------+-----------
  instructions:u     | 13399556.306950 | 13526585.000000 | 127028.693050 | +0.95%    
  br_retired:u       | 2312308.784115  | 2330301.000000  | 17992.215885  | +0.78%    
  br_mis_pred:u      | 66597.686389    | 70673.000000    | 4075.313611   | +6.12%    
  l1i_cache:u        | 2558446.025118  | 2644643.000000  | 86196.974882  | +3.37%    
  l1i_cache_refill:u | 143.059316      | 15549.000000    | 15405.940684  | +10768.92%
  l1d_cache:u        | 1719072.979739  | 1735258.000000  | 16185.020261  | +0.94%    
  l1d_cache_refill:u | 270539.224538   | 269229.000000   | -1310.224538  | -0.48%    
  l1d_tlb:u          | 2132188.498927  | 2177940.000000  | 45751.501073  | +2.15%    
  l1d_tlb_refill:u   | 180898.840588   | 190060.000000   | 9161.159412   | +5.06%    
  l2d_cache:u        | 2522525.824714  | 2798854.000000  | 276328.175286 | +10.95%   
  l2d_cache_refill:u | 429593.463789   | 777821.000000   | 348227.536211 | +81.06%   
  l2d_tlb:u          | 181008.408384   | 190905.000000   | 9896.591616   | +5.47%    
  l2d_tlb_refill:u   | 96215.457101    | 102396.000000   | 6180.542899   | +6.42%    
  ll_cache:u         | 426214.469826   | 739267.000000   | 313052.530174 | +73.45%   
  ll_cache_miss:u    | 204580.885280   | 529990.000000   | 325409.114720 | +159.06%  
