# Sample Scaling And Linearity Check

## Single-Module Scaling

### hot_b64_bp4_r1_cold_512k_nstr_n65536_p128_np512_l4_sn8

- module: `hot`
- test iters: `[100, 2000, 5000]`
- iters `2000` vs baseline: median abs rel diff `13.58%`, max abs rel diff `99.41%`
- iters `5000` vs baseline: median abs rel diff `16.10%`, max abs rel diff `97.97%`

### fetch_b128_d4_bp4_s16_r1_cold_128k_nstr_n16384_p32_np512_l2_sn16

- module: `fetch`
- test iters: `[100, 2000, 5000]`
- iters `2000` vs baseline: median abs rel diff `8.37%`, max abs rel diff `95.24%`
- iters `5000` vs baseline: median abs rel diff `9.17%`, max abs rel diff `98.11%`

### cold_b10000_d4_linear_cold_128k_nstr_n16384_p32_np512_l2_sn1

- module: `cold`
- test iters: `[100, 205, 2054]`
- iters `205` vs baseline: median abs rel diff `1.71%`, max abs rel diff `12.84%`
- iters `2054` vs baseline: median abs rel diff `0.64%`, max abs rel diff `68.29%`

### itlb_f512_l2_r1_cold_512k_nstr_n65536_p128_np512_l3_sn1

- module: `itlb`
- test iters: `[100, 1423, 5000]`
- iters `1423` vs baseline: median abs rel diff `2.39%`, max abs rel diff `93.11%`
- iters `5000` vs baseline: median abs rel diff `4.61%`, max abs rel diff `98.95%`

## Combo Linearity

### cold_b10000_d4_linear_cold_128k_nstr_n16384_p32_np512_l2_sn1 + itlb_f512_l2_r1_cold_512k_nstr_n65536_p128_np512_l3_sn1

- modules: `['cold', 'itlb']`
- iters: `1795`
- median abs rel diff: `1.22%`
- max abs rel diff: `61.12%`

