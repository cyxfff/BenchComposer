# Trial 001

## Summary

- status: ok
- elapsed_seconds: 19.318
- max_abs_rel_error: 9840.667001
- mean_abs_rel_error: 656.189881
- stable_max_abs_rel_error: 0.948705
- stable_mean_abs_rel_error: 0.155801
- stable_metric_min_predicted: 1000.0
- raw_output: `experiments/hot_fetch_combo_linearity/single_100_hot/raw/trial_001.txt`

## Modules

  idx | module          | case                                                             | repeat_count | source                           
  ----+-----------------+------------------------------------------------------------------+--------------+----------------------------------
  1   | hot_region_loop | hot_b64_bp4_r1_hot_4k_nstr_n512_p1_np512_l4_sn1                  | 100          | augmented_module_library.csv#214 
  2   | hot_region_loop | hot_b64_bp3_r1_cold_128k_nstr_n16384_p32_np512_l4_sn1            | 100          | augmented_module_library.csv#141 
  3   | hot_region_loop | hot_b64_bp2_r1_hot_4k_nstr_n512_p1_np512_l2_sn1                  | 100          | augmented_module_library.csv#2   
  4   | hot_region_loop | hot_b64_bp3_r1_hot_4k_rand_n512_p1_np512_l3                      | 100          | augmented_module_library.csv#113 
  5   | hot_region_loop | hot_b64_bp2_r1_hot_16k_nstr_n1024_p2_np512_l2_sn1                | 100          | augmented_module_library.csv#12  
  6   | hot_region_loop | hot_b64_bp3_r1_cold_1m_rand_n131072_p256_np512_l1                | 100          | augmented_module_library.csv#196 
  7   | fetch_amplifier | fetch_b64_d1_bp4_s16_r1_hot_16k_rand_n1024_p2_np512_l0           | 100          | augmented_module_library.csv#540 
  8   | hot_region_loop | hot_b64_bp3_r1_cold_512k_nstr_n65536_p128_np512_l1_sn4           | 100          | augmented_module_library.csv#155 
  9   | hot_region_loop | hot_b64_bp2_r1_hot_4k_rand_n512_p1_np512_l0                      | 100          | augmented_module_library.csv#5   
  10  | hot_region_loop | hot_b64_bp2_r1_cold_1m_nstr_n131072_p256_np512_l0_sn4            | 100          | augmented_module_library.csv#71  
  11  | hot_region_loop | hot_b64_bp3_r1_cold_128k_nstr_n16384_p32_np512_l0_sn8            | 100          | augmented_module_library.csv#127 
  12  | hot_region_loop | hot_b64_bp3_r1_cold_1m_nstr_n131072_p256_np512_l2_sn8            | 100          | augmented_module_library.csv#185 
  13  | hot_region_loop | hot_b64_bp2_r1_dtlb_128m_rand_n32768_p32768_np1_l2               | 100          | augmented_module_library.csv#102 
  14  | hot_region_loop | hot_b64_bp2_r1_cold_512k_nstr_n65536_p128_np512_l3_sn4           | 100          | augmented_module_library.csv#58  
  15  | hot_region_loop | hot_b64_bp4_r1_hot_4k_rand_n512_p1_np512_l1                      | 100          | augmented_module_library.csv#216 
  16  | hot_region_loop | hot_b64_bp3_r1_cold_512k_nstr_n65536_p128_np512_l3_sn8           | 100          | augmented_module_library.csv#164 
  17  | hot_region_loop | hot_b64_bp2_r1_cold_1m_rand_n131072_p256_np512_l4                | 100          | augmented_module_library.csv#94  
  18  | fetch_amplifier | fetch_b128_d1_bp4_s16_r1_cold_512k_rand_n65536_p128_np512_l0     | 100          | augmented_module_library.csv#1535
  19  | hot_region_loop | hot_b64_bp2_r1_cold_128k_rand_n16384_p32_np512_l3                | 100          | augmented_module_library.csv#43  
  20  | hot_region_loop | hot_b64_bp2_r1_cold_128k_rand_n16384_p32_np512_l3                | 100          | augmented_module_library.csv#43  
  21  | hot_region_loop | hot_b64_bp2_r1_dtlb_128m_pstr_n32768_p32768_np1_l4_sp1           | 100          | augmented_module_library.csv#99  
  22  | hot_region_loop | hot_b64_bp3_r1_hot_4k_rand_n512_p1_np512_l3                      | 100          | augmented_module_library.csv#113 
  23  | fetch_amplifier | fetch_b64_d2_bp2_s16_r1_dtlb_128m_pstr_n32768_p32768_np1_l3_sp1  | 100          | augmented_module_library.csv#833 
  24  | fetch_amplifier | fetch_b128_d2_bp2_s16_r1_cold_1m_nstr_n131072_p256_np512_l4_sn16 | 100          | augmented_module_library.csv#1769
  25  | hot_region_loop | hot_b64_bp2_r1_cold_512k_rand_n65536_p128_np512_l3               | 100          | augmented_module_library.csv#68  
  26  | hot_region_loop | hot_b64_bp4_r1_cold_128k_nstr_n16384_p32_np512_l4_sn4            | 100          | augmented_module_library.csv#247 
  27  | hot_region_loop | hot_b64_bp2_r1_cold_128k_nstr_n16384_p32_np512_l0_sn1            | 100          | augmented_module_library.csv#20  
  28  | hot_region_loop | hot_b64_bp4_r1_cold_1m_nstr_n131072_p256_np512_l2_sn4            | 100          | augmented_module_library.csv#289 
  29  | hot_region_loop | hot_b64_bp3_r1_cold_1m_nstr_n131072_p256_np512_l4_sn16           | 100          | augmented_module_library.csv#194 
  30  | hot_region_loop | hot_b64_bp4_r1_dtlb_128m_rand_n32768_p32768_np1_l1               | 100          | augmented_module_library.csv#311 
  31  | hot_region_loop | hot_b64_bp4_r1_cold_1m_rand_n131072_p256_np512_l1                | 100          | augmented_module_library.csv#301 
  32  | hot_region_loop | hot_b64_bp2_r1_cold_1m_nstr_n131072_p256_np512_l4_sn16           | 100          | augmented_module_library.csv#89  
  33  | hot_region_loop | hot_b64_bp2_r1_hot_4k_nstr_n512_p1_np512_l3_sn1                  | 100          | augmented_module_library.csv#3   
  34  | hot_region_loop | hot_b64_bp2_r1_hot_16k_rand_n1024_p2_np512_l4                    | 100          | augmented_module_library.csv#19  
  35  | hot_region_loop | hot_b64_bp2_r1_hot_16k_rand_n1024_p2_np512_l0                    | 100          | augmented_module_library.csv#15  
  36  | hot_region_loop | hot_b64_bp2_r1_hot_4k_nstr_n512_p1_np512_l2_sn1                  | 100          | augmented_module_library.csv#2   
  37  | fetch_amplifier | fetch_b128_d2_bp2_s16_r1_hot_16k_rand_n1024_p2_np512_l1          | 100          | augmented_module_library.csv#1696
  38  | hot_region_loop | hot_b64_bp2_r1_cold_512k_nstr_n65536_p128_np512_l4_sn4           | 100          | augmented_module_library.csv#62  
  39  | hot_region_loop | hot_b64_bp3_r1_cold_512k_rand_n65536_p128_np512_l3               | 100          | augmented_module_library.csv#173 
  40  | hot_region_loop | hot_b64_bp2_r1_cold_128k_nstr_n16384_p32_np512_l4_sn1            | 100          | augmented_module_library.csv#36  
  41  | hot_region_loop | hot_b64_bp4_r1_cold_1m_nstr_n131072_p256_np512_l0_sn8            | 100          | augmented_module_library.csv#282 
  42  | hot_region_loop | hot_b64_bp3_r1_cold_512k_nstr_n65536_p128_np512_l2_sn1           | 100          | augmented_module_library.csv#158 
  43  | hot_region_loop | hot_b64_bp4_r1_cold_128k_nstr_n16384_p32_np512_l3_sn1            | 100          | augmented_module_library.csv#242 
  44  | hot_region_loop | hot_b64_bp2_r1_cold_128k_nstr_n16384_p32_np512_l4_sn16           | 100          | augmented_module_library.csv#39  
  45  | fetch_amplifier | fetch_b64_d4_bp2_s16_r1_cold_128k_rand_n16384_p32_np512_l2       | 100          | augmented_module_library.csv#1092
  46  | hot_region_loop | hot_b64_bp4_r1_cold_128k_rand_n16384_p32_np512_l4                | 100          | augmented_module_library.csv#254 
  47  | hot_region_loop | hot_b64_bp2_r1_dtlb_128m_rand_n32768_p32768_np1_l4               | 100          | augmented_module_library.csv#104 
  48  | hot_region_loop | hot_b64_bp2_r1_cold_128k_nstr_n16384_p32_np512_l4_sn4            | 100          | augmented_module_library.csv#37  
  49  | hot_region_loop | hot_b64_bp4_r1_cold_512k_nstr_n65536_p128_np512_l1_sn16          | 100          | augmented_module_library.csv#262 
  50  | hot_region_loop | hot_b64_bp2_r1_cold_512k_nstr_n65536_p128_np512_l4_sn4           | 100          | augmented_module_library.csv#62  
  51  | hot_region_loop | hot_b64_bp2_r1_hot_4k_nstr_n512_p1_np512_l3_sn1                  | 100          | augmented_module_library.csv#3   
  52  | fetch_amplifier | fetch_b64_d2_bp4_s16_r1_cold_128k_rand_n16384_p32_np512_l2       | 100          | augmented_module_library.csv#882 
  53  | hot_region_loop | hot_b64_bp3_r1_cold_512k_rand_n65536_p128_np512_l4               | 100          | augmented_module_library.csv#174 
  54  | hot_region_loop | hot_b64_bp3_r1_hot_4k_nstr_n512_p1_np512_l0_sn1                  | 100          | augmented_module_library.csv#105 
  55  | hot_region_loop | hot_b64_bp2_r1_hot_16k_nstr_n1024_p2_np512_l0_sn1                | 100          | augmented_module_library.csv#10  
  56  | hot_region_loop | hot_b64_bp3_r1_cold_1m_nstr_n131072_p256_np512_l4_sn16           | 100          | augmented_module_library.csv#194 
  57  | hot_region_loop | hot_b64_bp2_r1_dtlb_128m_rand_n32768_p32768_np1_l0               | 100          | augmented_module_library.csv#100 
  58  | hot_region_loop | hot_b64_bp2_r1_cold_128k_rand_n16384_p32_np512_l1                | 100          | augmented_module_library.csv#41  
  59  | hot_region_loop | hot_b64_bp4_r1_hot_16k_nstr_n1024_p2_np512_l3_sn1                | 100          | augmented_module_library.csv#223 
  60  | fetch_amplifier | fetch_b64_d1_bp4_s16_r1_cold_512k_nstr_n65536_p128_np512_l1_sn4  | 100          | augmented_module_library.csv#575 
  61  | hot_region_loop | hot_b64_bp3_r1_hot_16k_rand_n1024_p2_np512_l0                    | 100          | augmented_module_library.csv#120 
  62  | hot_region_loop | hot_b64_bp3_r1_cold_1m_rand_n131072_p256_np512_l0                | 100          | augmented_module_library.csv#195 
  63  | hot_region_loop | hot_b64_bp3_r1_cold_128k_nstr_n16384_p32_np512_l1_sn4            | 100          | augmented_module_library.csv#130 
  64  | hot_region_loop | hot_b64_bp4_r1_dtlb_128m_rand_n32768_p32768_np1_l1               | 100          | augmented_module_library.csv#311 
  65  | hot_region_loop | hot_b64_bp4_r1_dtlb_128m_rand_n32768_p32768_np1_l1               | 100          | augmented_module_library.csv#311 
  66  | fetch_amplifier | fetch_b64_d2_bp2_s16_r1_hot_16k_nstr_n1024_p2_np512_l1_sn1       | 100          | augmented_module_library.csv#746 
  67  | hot_region_loop | hot_b64_bp4_r1_cold_1m_nstr_n131072_p256_np512_l3_sn16           | 100          | augmented_module_library.csv#295 
  68  | hot_region_loop | hot_b64_bp4_r1_cold_128k_nstr_n16384_p32_np512_l2_sn1            | 100          | augmented_module_library.csv#238 
  69  | hot_region_loop | hot_b64_bp2_r1_hot_4k_nstr_n512_p1_np512_l2_sn1                  | 100          | augmented_module_library.csv#2   
  70  | hot_region_loop | hot_b64_bp4_r1_cold_128k_nstr_n16384_p32_np512_l1_sn4            | 100          | augmented_module_library.csv#235 
  71  | hot_region_loop | hot_b64_bp4_r1_cold_128k_rand_n16384_p32_np512_l4                | 100          | augmented_module_library.csv#254 
  72  | hot_region_loop | hot_b64_bp2_r1_hot_4k_nstr_n512_p1_np512_l1_sn1                  | 100          | augmented_module_library.csv#1   
  73  | hot_region_loop | hot_b64_bp2_r1_cold_512k_nstr_n65536_p128_np512_l1_sn16          | 100          | augmented_module_library.csv#52  
  74  | hot_region_loop | hot_b64_bp4_r1_hot_16k_nstr_n1024_p2_np512_l1_sn1                | 100          | augmented_module_library.csv#221 
  75  | hot_region_loop | hot_b64_bp2_r1_cold_512k_nstr_n65536_p128_np512_l3_sn4           | 100          | augmented_module_library.csv#58  
  76  | hot_region_loop | hot_b64_bp4_r1_cold_128k_rand_n16384_p32_np512_l1                | 100          | augmented_module_library.csv#251 
  77  | hot_region_loop | hot_b64_bp3_r1_cold_1m_nstr_n131072_p256_np512_l1_sn8            | 100          | augmented_module_library.csv#181 
  78  | hot_region_loop | hot_b64_bp3_r1_hot_4k_nstr_n512_p1_np512_l0_sn1                  | 100          | augmented_module_library.csv#105 
  79  | fetch_amplifier | fetch_b128_d1_bp1_s16_r1_cold_512k_rand_n65536_p128_np512_l2     | 100          | augmented_module_library.csv#1327
  80  | hot_region_loop | hot_b64_bp2_r1_dtlb_128m_pstr_n32768_p32768_np1_l4_sp1           | 100          | augmented_module_library.csv#99  
  81  | hot_region_loop | hot_b64_bp2_r1_hot_4k_rand_n512_p1_np512_l1                      | 100          | augmented_module_library.csv#6   
  82  | hot_region_loop | hot_b64_bp2_r1_hot_4k_rand_n512_p1_np512_l2                      | 100          | augmented_module_library.csv#7   
  83  | hot_region_loop | hot_b64_bp4_r1_dtlb_128m_rand_n32768_p32768_np1_l2               | 100          | augmented_module_library.csv#312 
  84  | hot_region_loop | hot_b64_bp3_r1_dtlb_128m_pstr_n32768_p32768_np1_l3_sp1           | 100          | augmented_module_library.csv#203 
  85  | hot_region_loop | hot_b64_bp3_r1_cold_128k_nstr_n16384_p32_np512_l3_sn4            | 100          | augmented_module_library.csv#138 
  86  | hot_region_loop | hot_b64_bp3_r1_cold_1m_rand_n131072_p256_np512_l2                | 100          | augmented_module_library.csv#197 
  87  | hot_region_loop | hot_b64_bp4_r1_cold_128k_nstr_n16384_p32_np512_l4_sn4            | 100          | augmented_module_library.csv#247 
  88  | fetch_amplifier | fetch_b128_d2_bp1_s16_r1_cold_512k_rand_n65536_p128_np512_l1     | 100          | augmented_module_library.csv#1641
  89  | hot_region_loop | hot_b64_bp4_r1_cold_128k_rand_n16384_p32_np512_l2                | 100          | augmented_module_library.csv#252 
  90  | hot_region_loop | hot_b64_bp4_r1_cold_1m_nstr_n131072_p256_np512_l2_sn16           | 100          | augmented_module_library.csv#291 
  91  | fetch_amplifier | fetch_b64_d2_bp4_s16_r1_hot_16k_rand_n1024_p2_np512_l3           | 100          | augmented_module_library.csv#858 
  92  | hot_region_loop | hot_b64_bp2_r1_cold_512k_nstr_n65536_p128_np512_l4_sn16          | 100          | augmented_module_library.csv#64  
  93  | hot_region_loop | hot_b64_bp2_r1_hot_16k_nstr_n1024_p2_np512_l4_sn1                | 100          | augmented_module_library.csv#14  
  94  | hot_region_loop | hot_b64_bp3_r1_cold_512k_nstr_n65536_p128_np512_l0_sn16          | 100          | augmented_module_library.csv#153 
  95  | hot_region_loop | hot_b64_bp4_r1_cold_1m_nstr_n131072_p256_np512_l0_sn1            | 100          | augmented_module_library.csv#280 
  96  | hot_region_loop | hot_b64_bp4_r1_hot_4k_nstr_n512_p1_np512_l0_sn1                  | 100          | augmented_module_library.csv#210 
  97  | hot_region_loop | hot_b64_bp3_r1_cold_1m_nstr_n131072_p256_np512_l3_sn8            | 100          | augmented_module_library.csv#189 
  98  | hot_region_loop | hot_b64_bp4_r1_cold_1m_nstr_n131072_p256_np512_l0_sn16           | 100          | augmented_module_library.csv#283 
  99  | hot_region_loop | hot_b64_bp4_r1_cold_1m_rand_n131072_p256_np512_l2                | 100          | augmented_module_library.csv#302 
  100 | hot_region_loop | hot_b64_bp2_r1_cold_512k_nstr_n65536_p128_np512_l0_sn4           | 100          | augmented_module_library.csv#46  

## Predicted Sum vs Measured Combo

  metric             | predicted_sum   | measured        | delta         | rel_error  
  -------------------+-----------------+-----------------+---------------+------------
  instructions:u     | 13425399.385860 | 13551790.000000 | 126390.614140 | +0.94%     
  br_retired:u       | 2276117.169973  | 2294013.000000  | 17895.830027  | +0.79%     
  br_mis_pred:u      | 69618.583380    | 74985.000000    | 5366.416620   | +7.71%     
  l1i_cache:u        | 2579256.801025  | 2687312.000000  | 108055.198975 | +4.19%     
  l1i_cache_refill:u | 1.602269        | 15769.000000    | 15767.397731  | +984066.70%
  l1d_cache:u        | 1922977.540344  | 1940950.000000  | 17972.459656  | +0.93%     
  l1d_cache_refill:u | 438357.938588   | 451985.000000   | 13627.061412  | +3.11%     
  l1d_tlb:u          | 2566969.773481  | 2623046.000000  | 56076.226519  | +2.18%     
  l1d_tlb_refill:u   | 318385.682465   | 332109.000000   | 13723.317535  | +4.31%     
  l2d_cache:u        | 3162422.394491  | 3421693.000000  | 259270.605509 | +8.20%     
  l2d_cache_refill:u | 748606.269472   | 1079911.000000  | 331304.730528 | +44.26%    
  l2d_tlb:u          | 318623.315075   | 332937.000000   | 14313.684925  | +4.49%     
  l2d_tlb_refill:u   | 160325.044141   | 167105.000000   | 6779.955859   | +4.23%     
  ll_cache:u         | 744073.035982   | 1026164.000000  | 282090.964018 | +37.91%    
  ll_cache_miss:u    | 345469.913912   | 673219.000000   | 327749.086088 | +94.87%    
