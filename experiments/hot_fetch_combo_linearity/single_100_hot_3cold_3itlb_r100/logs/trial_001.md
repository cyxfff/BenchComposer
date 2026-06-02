# Trial 001

## Summary

- status: ok
- elapsed_seconds: 40.837
- max_abs_rel_error: 99.519528
- mean_abs_rel_error: 6.700895
- stable_max_abs_rel_error: 99.519528
- stable_mean_abs_rel_error: 6.700895
- stable_metric_min_predicted: 1000.0
- raw_output: `experiments/hot_fetch_combo_linearity/single_100_hot_3cold_3itlb_r100/raw/trial_001.txt`

## Modules

  idx | module              | case                                                             | repeat_count | source                           
  ----+---------------------+------------------------------------------------------------------+--------------+----------------------------------
  1   | hot_region_loop     | hot_b64_bp4_r1_cold_512k_nstr_n65536_p128_np512_l1_sn8           | 100          | augmented_module_library.csv#261 
  2   | hot_region_loop     | hot_b64_bp2_r1_cold_1m_nstr_n131072_p256_np512_l4_sn16           | 100          | augmented_module_library.csv#89  
  3   | hot_region_loop     | hot_b64_bp2_r1_hot_16k_nstr_n1024_p2_np512_l3_sn1                | 100          | augmented_module_library.csv#13  
  4   | hot_region_loop     | hot_b64_bp4_r1_dtlb_128m_rand_n32768_p32768_np1_l1               | 100          | augmented_module_library.csv#311 
  5   | hot_region_loop     | hot_b64_bp4_r1_cold_128k_nstr_n16384_p32_np512_l1_sn16           | 100          | augmented_module_library.csv#237 
  6   | hot_region_loop     | hot_b64_bp3_r1_cold_512k_nstr_n65536_p128_np512_l0_sn1           | 100          | augmented_module_library.csv#150 
  7   | hot_region_loop     | hot_b64_bp2_r1_dtlb_128m_rand_n32768_p32768_np1_l3               | 100          | augmented_module_library.csv#103 
  8   | hot_region_loop     | hot_b64_bp2_r1_cold_1m_rand_n131072_p256_np512_l1                | 100          | augmented_module_library.csv#91  
  9   | hot_region_loop     | hot_b64_bp2_r1_cold_512k_nstr_n65536_p128_np512_l2_sn1           | 100          | augmented_module_library.csv#53  
  10  | hot_region_loop     | hot_b64_bp4_r1_hot_16k_nstr_n1024_p2_np512_l3_sn1                | 100          | augmented_module_library.csv#223 
  11  | hot_region_loop     | hot_b64_bp2_r1_cold_128k_nstr_n16384_p32_np512_l1_sn16           | 100          | augmented_module_library.csv#27  
  12  | hot_region_loop     | hot_b64_bp3_r1_cold_128k_nstr_n16384_p32_np512_l2_sn4            | 100          | augmented_module_library.csv#134 
  13  | hot_region_loop     | hot_b64_bp3_r1_dtlb_128m_rand_n32768_p32768_np1_l0               | 100          | augmented_module_library.csv#205 
  14  | hot_region_loop     | hot_b64_bp2_r1_hot_16k_rand_n1024_p2_np512_l3                    | 100          | augmented_module_library.csv#18  
  15  | hot_region_loop     | hot_b64_bp3_r1_cold_1m_nstr_n131072_p256_np512_l2_sn8            | 100          | augmented_module_library.csv#185 
  16  | cold_block_sequence | cold_b14500_d8_linear_cold_512k_nstr_n65536_p128_np512_l4_sn1    | 100          | augmented_module_library.csv#6361
  17  | hot_region_loop     | hot_b64_bp4_r1_cold_512k_nstr_n65536_p128_np512_l1_sn8           | 100          | augmented_module_library.csv#261 
  18  | hot_region_loop     | hot_b64_bp3_r1_cold_512k_nstr_n65536_p128_np512_l3_sn16          | 100          | augmented_module_library.csv#165 
  19  | fetch_amplifier     | fetch_b128_d2_bp1_s16_r1_cold_128k_nstr_n16384_p32_np512_l1_sn16 | 100          | augmented_module_library.csv#1602
  20  | fetch_amplifier     | fetch_b64_d1_bp4_s16_r1_cold_512k_nstr_n65536_p128_np512_l4_sn16 | 100          | augmented_module_library.csv#589 
  21  | hot_region_loop     | hot_b64_bp2_r1_cold_512k_nstr_n65536_p128_np512_l4_sn16          | 100          | augmented_module_library.csv#64  
  22  | hot_region_loop     | hot_b64_bp4_r1_cold_128k_nstr_n16384_p32_np512_l3_sn4            | 100          | augmented_module_library.csv#243 
  23  | cold_block_sequence | cold_b16000_d4_linear_cold_512k_nstr_n65536_p128_np512_l4_sn16   | 100          | augmented_module_library.csv#6679
  24  | hot_region_loop     | hot_b64_bp2_r1_cold_128k_nstr_n16384_p32_np512_l4_sn1            | 100          | augmented_module_library.csv#36  
  25  | hot_region_loop     | hot_b64_bp3_r1_hot_4k_nstr_n512_p1_np512_l0_sn1                  | 100          | augmented_module_library.csv#105 
  26  | hot_region_loop     | hot_b64_bp4_r1_dtlb_128m_pstr_n32768_p32768_np1_l2_sp1           | 100          | augmented_module_library.csv#307 
  27  | hot_region_loop     | hot_b64_bp4_r1_dtlb_128m_pstr_n32768_p32768_np1_l0_sp1           | 100          | augmented_module_library.csv#305 
  28  | hot_region_loop     | hot_b64_bp3_r1_hot_4k_rand_n512_p1_np512_l1                      | 100          | augmented_module_library.csv#111 
  29  | hot_region_loop     | hot_b64_bp2_r1_dtlb_128m_rand_n32768_p32768_np1_l3               | 100          | augmented_module_library.csv#103 
  30  | hot_region_loop     | hot_b64_bp4_r1_cold_1m_nstr_n131072_p256_np512_l0_sn1            | 100          | augmented_module_library.csv#280 
  31  | hot_region_loop     | hot_b64_bp3_r1_cold_128k_nstr_n16384_p32_np512_l3_sn1            | 100          | augmented_module_library.csv#137 
  32  | hot_region_loop     | hot_b64_bp4_r1_hot_16k_rand_n1024_p2_np512_l4                    | 100          | augmented_module_library.csv#229 
  33  | hot_region_loop     | hot_b64_bp2_r1_cold_1m_rand_n131072_p256_np512_l1                | 100          | augmented_module_library.csv#91  
  34  | hot_region_loop     | hot_b64_bp2_r1_cold_512k_nstr_n65536_p128_np512_l3_sn8           | 100          | augmented_module_library.csv#59  
  35  | hot_region_loop     | hot_b64_bp2_r1_hot_4k_nstr_n512_p1_np512_l1_sn1                  | 100          | augmented_module_library.csv#1   
  36  | hot_region_loop     | hot_b64_bp4_r1_cold_1m_nstr_n131072_p256_np512_l0_sn1            | 100          | augmented_module_library.csv#280 
  37  | hot_region_loop     | hot_b64_bp3_r1_dtlb_128m_pstr_n32768_p32768_np1_l2_sp1           | 100          | augmented_module_library.csv#202 
  38  | hot_region_loop     | hot_b64_bp3_r1_cold_128k_rand_n16384_p32_np512_l2                | 100          | augmented_module_library.csv#147 
  39  | hot_region_loop     | hot_b64_bp3_r1_cold_512k_nstr_n65536_p128_np512_l1_sn8           | 100          | augmented_module_library.csv#156 
  40  | hot_region_loop     | hot_b64_bp2_r1_cold_128k_nstr_n16384_p32_np512_l2_sn8            | 100          | augmented_module_library.csv#30  
  41  | fetch_amplifier     | fetch_b128_d4_bp1_s16_r1_hot_16k_nstr_n1024_p2_np512_l4_sn1      | 100          | augmented_module_library.csv#1904
  42  | hot_region_loop     | hot_b64_bp2_r1_hot_16k_rand_n1024_p2_np512_l1                    | 100          | augmented_module_library.csv#16  
  43  | hot_region_loop     | hot_b64_bp2_r1_cold_1m_nstr_n131072_p256_np512_l0_sn1            | 100          | augmented_module_library.csv#70  
  44  | hot_region_loop     | hot_b64_bp2_r1_hot_4k_nstr_n512_p1_np512_l2_sn1                  | 100          | augmented_module_library.csv#2   
  45  | hot_region_loop     | hot_b64_bp2_r1_cold_512k_nstr_n65536_p128_np512_l3_sn8           | 100          | augmented_module_library.csv#59  
  46  | hot_region_loop     | hot_b64_bp4_r1_cold_512k_nstr_n65536_p128_np512_l2_sn16          | 100          | augmented_module_library.csv#266 
  47  | itlb                | itlb_f4096_l1_r1_cold_128k_nstr_n16384_p32_np512_l4_sn8          | 100          | augmented_module_library.csv#7493
  48  | hot_region_loop     | hot_b64_bp2_r1_cold_512k_nstr_n65536_p128_np512_l3_sn4           | 100          | augmented_module_library.csv#58  
  49  | fetch_amplifier     | fetch_b128_d2_bp2_s16_r1_cold_1m_nstr_n131072_p256_np512_l0_sn8  | 100          | augmented_module_library.csv#1752
  50  | hot_region_loop     | hot_b64_bp3_r1_cold_1m_rand_n131072_p256_np512_l1                | 100          | augmented_module_library.csv#196 
  51  | hot_region_loop     | hot_b64_bp4_r1_hot_4k_nstr_n512_p1_np512_l0_sn1                  | 100          | augmented_module_library.csv#210 
  52  | hot_region_loop     | hot_b64_bp3_r1_hot_4k_rand_n512_p1_np512_l1                      | 100          | augmented_module_library.csv#111 
  53  | hot_region_loop     | hot_b64_bp3_r1_cold_1m_rand_n131072_p256_np512_l0                | 100          | augmented_module_library.csv#195 
  54  | hot_region_loop     | hot_b64_bp2_r1_cold_128k_nstr_n16384_p32_np512_l1_sn16           | 100          | augmented_module_library.csv#27  
  55  | hot_region_loop     | hot_b64_bp4_r1_hot_4k_rand_n512_p1_np512_l2                      | 100          | augmented_module_library.csv#217 
  56  | hot_region_loop     | hot_b64_bp3_r1_cold_512k_nstr_n65536_p128_np512_l1_sn8           | 100          | augmented_module_library.csv#156 
  57  | hot_region_loop     | hot_b64_bp2_r1_cold_128k_nstr_n16384_p32_np512_l2_sn8            | 100          | augmented_module_library.csv#30  
  58  | hot_region_loop     | hot_b64_bp2_r1_cold_128k_nstr_n16384_p32_np512_l4_sn4            | 100          | augmented_module_library.csv#37  
  59  | hot_region_loop     | hot_b64_bp2_r1_cold_512k_nstr_n65536_p128_np512_l0_sn4           | 100          | augmented_module_library.csv#46  
  60  | hot_region_loop     | hot_b64_bp4_r1_dtlb_128m_pstr_n32768_p32768_np1_l0_sp1           | 100          | augmented_module_library.csv#305 
  61  | fetch_amplifier     | fetch_b64_d4_bp2_s16_r1_cold_512k_nstr_n65536_p128_np512_l0_sn4  | 100          | augmented_module_library.csv#1096
  62  | hot_region_loop     | hot_b64_bp3_r1_dtlb_128m_rand_n32768_p32768_np1_l2               | 100          | augmented_module_library.csv#207 
  63  | itlb                | itlb_f2048_l1_r1_cold_1m_rand_n131072_p256_np512_l4              | 100          | augmented_module_library.csv#7339
  64  | hot_region_loop     | hot_b64_bp4_r1_hot_4k_nstr_n512_p1_np512_l3_sn1                  | 100          | augmented_module_library.csv#213 
  65  | hot_region_loop     | hot_b64_bp3_r1_hot_16k_nstr_n1024_p2_np512_l2_sn1                | 100          | augmented_module_library.csv#117 
  66  | hot_region_loop     | hot_b64_bp2_r1_cold_512k_nstr_n65536_p128_np512_l1_sn1           | 100          | augmented_module_library.csv#49  
  67  | hot_region_loop     | hot_b64_bp4_r1_cold_1m_rand_n131072_p256_np512_l1                | 100          | augmented_module_library.csv#301 
  68  | hot_region_loop     | hot_b64_bp3_r1_cold_128k_rand_n16384_p32_np512_l0                | 100          | augmented_module_library.csv#145 
  69  | hot_region_loop     | hot_b64_bp3_r1_hot_4k_nstr_n512_p1_np512_l3_sn1                  | 100          | augmented_module_library.csv#108 
  70  | fetch_amplifier     | fetch_b64_d1_bp1_s16_r1_cold_128k_nstr_n16384_p32_np512_l4_sn8   | 100          | augmented_module_library.csv#353 
  71  | hot_region_loop     | hot_b64_bp2_r1_cold_512k_rand_n65536_p128_np512_l0               | 100          | augmented_module_library.csv#65  
  72  | hot_region_loop     | hot_b64_bp4_r1_cold_1m_rand_n131072_p256_np512_l2                | 100          | augmented_module_library.csv#302 
  73  | fetch_amplifier     | fetch_b128_d4_bp2_s16_r1_cold_128k_nstr_n16384_p32_np512_l2_sn1  | 100          | augmented_module_library.csv#2023
  74  | fetch_amplifier     | fetch_b64_d1_bp4_s16_r1_dtlb_128m_pstr_n32768_p32768_np1_l2_sp1  | 100          | augmented_module_library.csv#622 
  75  | fetch_amplifier     | fetch_b64_d2_bp4_s16_r1_cold_512k_rand_n65536_p128_np512_l1      | 100          | augmented_module_library.csv#906 
  76  | hot_region_loop     | hot_b64_bp2_r1_cold_1m_rand_n131072_p256_np512_l1                | 100          | augmented_module_library.csv#91  
  77  | hot_region_loop     | hot_b64_bp4_r1_hot_16k_rand_n1024_p2_np512_l3                    | 100          | augmented_module_library.csv#228 
  78  | hot_region_loop     | hot_b64_bp2_r1_cold_128k_rand_n16384_p32_np512_l1                | 100          | augmented_module_library.csv#41  
  79  | fetch_amplifier     | fetch_b128_d4_bp2_s16_r1_cold_128k_nstr_n16384_p32_np512_l3_sn4  | 100          | augmented_module_library.csv#2028
  80  | hot_region_loop     | hot_b64_bp2_r1_cold_1m_nstr_n131072_p256_np512_l2_sn1            | 100          | augmented_module_library.csv#78  
  81  | hot_region_loop     | hot_b64_bp2_r1_hot_16k_rand_n1024_p2_np512_l0                    | 100          | augmented_module_library.csv#15  
  82  | hot_region_loop     | hot_b64_bp3_r1_cold_512k_nstr_n65536_p128_np512_l3_sn1           | 100          | augmented_module_library.csv#162 
  83  | hot_region_loop     | hot_b64_bp4_r1_cold_512k_nstr_n65536_p128_np512_l1_sn4           | 100          | augmented_module_library.csv#260 
  84  | hot_region_loop     | hot_b64_bp2_r1_cold_512k_rand_n65536_p128_np512_l0               | 100          | augmented_module_library.csv#65  
  85  | hot_region_loop     | hot_b64_bp4_r1_cold_128k_nstr_n16384_p32_np512_l0_sn8            | 100          | augmented_module_library.csv#232 
  86  | hot_region_loop     | hot_b64_bp4_r1_cold_1m_rand_n131072_p256_np512_l0                | 100          | augmented_module_library.csv#300 
  87  | hot_region_loop     | hot_b64_bp2_r1_cold_128k_nstr_n16384_p32_np512_l4_sn1            | 100          | augmented_module_library.csv#36  
  88  | hot_region_loop     | hot_b64_bp3_r1_dtlb_128m_rand_n32768_p32768_np1_l0               | 100          | augmented_module_library.csv#205 
  89  | hot_region_loop     | hot_b64_bp3_r1_cold_512k_nstr_n65536_p128_np512_l3_sn4           | 100          | augmented_module_library.csv#163 
  90  | hot_region_loop     | hot_b64_bp3_r1_cold_1m_nstr_n131072_p256_np512_l2_sn4            | 100          | augmented_module_library.csv#184 
  91  | fetch_amplifier     | fetch_b128_d2_bp4_s16_r1_cold_1m_nstr_n131072_p256_np512_l1_sn4  | 100          | augmented_module_library.csv#1860
  92  | hot_region_loop     | hot_b64_bp2_r1_cold_512k_nstr_n65536_p128_np512_l1_sn8           | 100          | augmented_module_library.csv#51  
  93  | itlb                | itlb_f512_l2_r1_cold_512k_nstr_n65536_p128_np512_l2_sn1          | 100          | augmented_module_library.csv#6983
  94  | fetch_amplifier     | fetch_b64_d1_bp4_s16_r1_cold_512k_nstr_n65536_p128_np512_l4_sn16 | 100          | augmented_module_library.csv#589 
  95  | fetch_amplifier     | fetch_b128_d4_bp2_s16_r1_cold_128k_nstr_n16384_p32_np512_l2_sn8  | 100          | augmented_module_library.csv#2025
  96  | fetch_amplifier     | fetch_b64_d1_bp2_s16_r1_cold_512k_nstr_n65536_p128_np512_l2_sn16 | 100          | augmented_module_library.csv#476 
  97  | hot_region_loop     | hot_b64_bp2_r1_cold_1m_rand_n131072_p256_np512_l2                | 100          | augmented_module_library.csv#92  
  98  | cold_block_sequence | cold_b4000_d4_linear_hot_4k_rand_n512_p1_np512_l0                | 100          | augmented_module_library.csv#3260
  99  | hot_region_loop     | hot_b64_bp3_r1_hot_4k_nstr_n512_p1_np512_l0_sn1                  | 100          | augmented_module_library.csv#105 
  100 | hot_region_loop     | hot_b64_bp3_r1_cold_1m_rand_n131072_p256_np512_l2                | 100          | augmented_module_library.csv#197 

## Predicted Sum vs Measured Combo

  metric             | predicted_sum    | measured         | delta           | rel_error
  -------------------+------------------+------------------+-----------------+----------
  instructions:u     | 101729270.926049 | 101854983.000000 | 125712.073951   | +0.12%   
  br_retired:u       | 7655742.934996   | 7673391.000000   | 17648.065004    | +0.23%   
  br_mis_pred:u      | 747844.022922    | 754046.000000    | 6201.977078     | +0.83%   
  l1i_cache:u        | 23322135.227780  | 24729962.000000  | 1407826.772220  | +6.04%   
  l1i_cache_refill:u | 95741.475909     | 9623888.000000   | 9528146.524091  | +9951.95%
  l1d_cache:u        | 19919188.488406  | 19962054.000000  | 42865.511594    | +0.22%   
  l1d_cache_refill:u | 2819330.103834   | 2969720.000000   | 150389.896166   | +5.33%   
  l1d_tlb:u          | 21487775.342779  | 21635407.000000  | 147631.657221   | +0.69%   
  l1d_tlb_refill:u   | 1137610.919580   | 1146623.000000   | 9012.080420     | +0.79%   
  l2d_cache:u        | 54919711.669634  | 53354983.000000  | -1564728.669634 | -2.85%   
  l2d_cache_refill:u | 17201660.526245  | 16982634.000000  | -219026.526245  | -1.27%   
  l2d_tlb:u          | 1137775.550567   | 1147531.000000   | 9755.449433     | +0.86%   
  l2d_tlb_refill:u   | 123520.235795    | 131870.000000    | 8349.764205     | +6.76%   
  ll_cache:u         | 8000559.266924   | 7618442.000000   | -382117.266924  | -4.78%   
  ll_cache_miss:u    | 1252248.588873   | 2111608.000000   | 859359.411127   | +68.63%  
