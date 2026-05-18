# Raw Count Sparse Solver Report

## Summary

- candidate_pool_size: 2048 (before prefilter: 9124)
- max_templates: 100
- tolerance: 0.01
- feasible: False
- integer_feasible: False
- max_box_violation: 1579.641158
- integer_max_box_violation: 1492.207723
- mean_rel_error: 487.448676

## Selected Templates

| module | case | repeat_count | unit_instructions | source |
| --- | --- | --- | --- | --- |
| hot_b64_bp2_r1000_cold_1m_nstr_n131072_p256_np512_l2_sn4 | hot_b64_bp2_r1000_cold_1m_nstr_n131072_p256_np512_l2_sn4 | 5049 | 11915.286 | result.csv#89 |
| hot_b64_bp3_r1000_cold_128k_nstr_n16384_p32_np512_l1_sn8 | hot_b64_bp3_r1000_cold_128k_nstr_n16384_p32_np512_l1_sn8 | 5448 | 11275.273 | result.csv#161 |
| hot_b64_bp3_r1000_cold_128k_nstr_n16384_p32_np512_l2_sn4 | hot_b64_bp3_r1000_cold_128k_nstr_n16384_p32_np512_l2_sn4 | 5870 | 11915.286 | result.csv#164 |
| hot_b64_bp3_r1000_cold_512k_rand_n65536_p128_np512_l1 | hot_b64_bp3_r1000_cold_512k_rand_n65536_p128_np512_l1 | 5466 | 11275.273 | result.csv#201 |
| hot_b64_bp3_r1000_cold_1m_nstr_n131072_p256_np512_l4_sn8 | hot_b64_bp3_r1000_cold_1m_nstr_n131072_p256_np512_l4_sn8 | 10451 | 13416.036 | result.csv#223 |
| hot_b64_bp4_r1000_cold_512k_nstr_n65536_p128_np512_l4_sn16 | hot_b64_bp4_r1000_cold_512k_nstr_n65536_p128_np512_l4_sn16 | 11489 | 13409.231 | result.csv#324 |
| hot_b64_bp4_r1000_cold_1m_rand_n131072_p256_np512_l4 | hot_b64_bp4_r1000_cold_1m_rand_n131072_p256_np512_l4 | 47 | 13226.245 | result.csv#354 |
| fetch_b64_d1_bp4_s16_r1000_dtlb_128m_rand_n32768_p32768_np1_l1 | fetch_b64_d1_bp4_s16_r1000_dtlb_128m_rand_n32768_p32768_np1_l1 | 213 | 16526.257 | result.csv#736 |
| fetch_b128_d4_bp1_s16_r1000_hot_4k_nstr_n512_p1_np512_l4_sn2 | fetch_b128_d4_bp1_s16_r1000_hot_4k_nstr_n512_p1_np512_l4_sn2 | 9415 | 29575.311 | result.csv#2259 |
| cold_b1000_d4_linear_hot_16k_nstr_n1024_p2_np512_l4_sn2 | cold_b1000_d4_linear_hot_16k_nstr_n1024_p2_np512_l4_sn2 | 269 | 230799.948 | result.csv#2899 |
| cold_b1000_d4_linear_cold_512k_rand_n65536_p128_np512_l1 | cold_b1000_d4_linear_cold_512k_rand_n65536_p128_np512_l1 | 187 | 199104.414 | result.csv#2951 |
| cold_b1000_d8_linear_hot_16k_rand_n1024_p2_np512_l4 | cold_b1000_d8_linear_hot_16k_rand_n1024_p2_np512_l4 | 803 | 213387.206 | result.csv#3029 |

## Raw Metrics

| metric | target | continuous_pred | integer_pred | continuous_rel_err | integer_box_violation |
| --- | --- | --- | --- | --- | --- |
| instructions:u | 1000000000.000000 | 1114405873.961868 | 1100691901.720000 | 11.44% | 9.07% |
| br_retired:u | 147550000.000000 | 143441107.287338 | 142637353.075000 | -2.78% | 2.33% |
| br_mis_pred:u | 4407000.000000 | 5086709.115305 | 5006340.983000 | 15.42% | 12.60% |
| l1i_cache:u | 248950000.000000 | 207732323.573072 | 205038821.918000 | -16.56% | 16.64% |
| l1i_cache_refill:u | 15820.000000 | 25005901.312675 | 23622704.375000 | 157965.12% | 149220.77% |
| l1i_tlb:u | 248950000.000000 | 207196256.241293 | 204508756.079000 | -16.77% | 16.85% |
| l1i_tlb_refill:u | 4.770000 | 4.520000 | 4.520000 | -5.24% | 4.24% |
| l2i_cache:u | 15820.000000 | 24999888.252283 | 23619967.717000 | 157927.11% | 149203.47% |
| l2i_cache_refill:u | 2798.000000 | 19858.723746 | 19829.240000 | 609.75% | 607.69% |
| l2i_tlb:u | 6.820000 | 5.549000 | 5.549000 | -18.64% | 17.64% |
| l2i_tlb_refill:u | 4.400000 | 0.289000 | 0.289000 | -93.43% | 92.43% |
| l1d_cache:u | 210000000.000000 | 754732154.313119 | 742819662.960000 | 259.40% | 252.72% |
| l1d_cache_refill:u | 8093000.000000 | 30155958.844821 | 30151027.892000 | 272.62% | 271.56% |
| l1d_tlb:u | 230420000.000000 | 709390778.257679 | 697482153.124000 | 207.87% | 201.70% |
| l1d_tlb_refill:u | 1673000.000000 | 2035936.250467 | 2031192.232000 | 21.69% | 20.41% |
| l2d_cache:u | 29940000.000000 | 98978637.634962 | 93491321.733000 | 230.59% | 211.26% |
| l2d_cache_refill:u | 1636000.000000 | 2018441.039983 | 2013988.926000 | 23.38% | 22.10% |
| l2d_tlb:u | 1865000.000000 | 2018682.133812 | 2014106.467000 | 8.24% | 6.99% |
| l2d_tlb_refill:u | 9230.000000 | 161797.383686 | 161962.473000 | 1652.95% | 1653.74% |
| ll_cache:u | 1484000.000000 | 1474030.304676 | 1472813.597000 | -0.67% | 0.00% |
| ll_cache_miss:u | 644600.000000 | 317123.442637 | 317446.995000 | -50.80% | 49.75% |

## Target Metrics

| metric | target | integer_pred | rel_err |
| --- | --- | --- | --- |
| br_miss_rate | 2.9870% | 3.5098% | 17.50% |
| l1i_miss_rate | 0.0063% | 11.5211% | 181334.47% |
| l2i_miss_rate | 17.6900% | 0.0840% | 99.53% |
| l1i_tlb_miss_rate | 0.0000% | 0.0000% | 15.11% |
| l2i_tlb_miss_rate | 64.5300% | 5.2081% | 91.93% |
| l1d_miss_rate | 3.8540% | 4.0590% | 5.32% |
| l2d_miss_rate | 5.4650% | 2.1542% | 60.58% |
| l1d_tlb_miss_rate | 0.7261% | 0.2912% | 59.89% |
| l2d_tlb_miss_rate | 0.4949% | 8.0414% | 1524.85% |
| ll_miss_rate | 43.4300% | 21.5538% | 50.37% |
| br_mis_pred_mpki | 4.407000 | 4.548358 | 3.21% |
| br_retired_mpki | 147.550000 | 129.588809 | 12.17% |
| l1i_cache_mpki | 248.950000 | 186.281757 | 25.17% |
| l1i_cache_refill_mpki | 0.015820 | 21.461686 | 135561.73% |
| l2i_cache_mpki | 0.015820 | 21.459200 | 135546.02% |
| l2i_cache_refill_mpki | 0.002798 | 0.018015 | 543.86% |
| l1i_tlb_mpki | 248.950000 | 185.800182 | 25.37% |
| l1i_tlb_refill_mpki | 0.000005 | 0.000004 | 13.91% |
| l2i_tlb_mpki | 0.000007 | 0.000005 | 26.08% |
| l2i_tlb_refill_mpki | 0.000004 | 0.000000 | 94.03% |
| l1d_cache_mpki | 210.000000 | 674.866111 | 221.36% |
| l1d_cache_refill_mpki | 8.093000 | 27.392795 | 238.48% |
| l2d_cache_mpki | 29.940000 | 84.938684 | 183.70% |
| l2d_cache_refill_mpki | 1.636000 | 1.829748 | 11.84% |
| l1d_tlb_mpki | 230.420000 | 633.676101 | 175.01% |
| l1d_tlb_refill_mpki | 1.673000 | 1.845378 | 10.30% |
| l2d_tlb_mpki | 1.865000 | 1.829855 | 1.88% |
| l2d_tlb_refill_mpki | 0.009230 | 0.147146 | 1494.22% |
| ll_cache_mpki | 1.484000 | 1.338080 | 9.83% |
| ll_cache_miss_mpki | 0.644600 | 0.288407 | 55.26% |
