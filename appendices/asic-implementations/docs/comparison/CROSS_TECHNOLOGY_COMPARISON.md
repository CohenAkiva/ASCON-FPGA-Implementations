# ASCON encryption — architecture comparison across FPGA and ASIC technologies

## Status and evidence

Both architectures have completed their full physical encryption KAT and cycle-counter coverage on Artix-7 and MAX 10. The paired uninstrumented FPGA builds supply the resource and timing metrics; the separate Performance builds supply measured command cycles. The ASIC results below are **current corrected-source post-layout results**, not measurements of fabricated silicon. Neither paired ASIC layout set is setup-timing closed at its original target.

The reference [GF180 run 52086653255](https://github.com/ShlomoAbrams/tt-ascon-akiva-gf/actions/runs/52086653255) and [Sky130 run 52105008721](https://github.com/ShlomoAbrams/tt-ascon-akiva-sky/actions/runs/52105008721) use identical bundled VHDL adapted for GHDL and Tiny Tapeout (static-index rewrites, removal of simulation-only asserts and a different host adapter). Each passed its supplied single golden-vector gate-level test. The design is not a literal netlist of the FPGA board wrapper.

The corrected compact [GF180 run 52338807423](https://github.com/ShlomoAbrams/tt-ascon-gf/actions/runs/52338807423) (commit `5ec2ebb3b0f2f1e85cc05bd3f18ea7666a3235da`) and [Sky130 run 52338804588](https://github.com/ShlomoAbrams/tt-ascon-sky/actions/runs/52338804588) (commit `b50bce7ff351071dd8deb92bab7ba3db26acc8e3`) succeeded in GDS, precheck and the supplied five-case gate-level suite. All three RTL blob IDs are identical to the official corrected FPGA sources: core `42eb61d234c6c6420b6a9436ce266656dfa9f525`, round `04a43dda9dfd0ebfff16a680b05d508166f89149`, Tiny Tapeout wrapper `3f775ef6d7a89d5f2e1ed7634ed78b36d56c8533`. The supplied ASIC tests do not constitute the full 1,089-vector KAT.

The pre-correction ASIC comparison and raw historical reports remain available in [Git history](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/blob/a2a6c7ebbd12ecdd159697ceed3cdacd2bec7844/appendices/asic-implementations/docs/comparison/CROSS_TECHNOLOGY_COMPARISON.md). They are not the active benchmark.

## Resource and area results

| Platform | Reference resource/area | Compact resource/area | Reduction | Reference FF/sequential cells | Compact FF/sequential cells | Reduction |
|---|---:|---:|---:|---:|---:|---:|
| Artix-7 | 667 occupied slices | 341 occupied slices | 48.88% | 2,425 | 598 | 75.34% |
| MAX 10 | 3,369 LEs | 1,880 LEs | 44.20% | 2,425 | 601 | 75.22% |
| GF180 | 478,896.05 µm² | 203,723.34 µm² | 57.46% | 2,422 | 601 | 75.19% |
| Sky130 | 193,702.02 µm² | 80,200.67 µm² | 58.60% | 2,422 | 601 | 75.19% |

ASIC area is final OpenROAD total cell area less filler, including physical support cells; use the same exclusion convention within each PDK. FPGA occupied slices/LEs are native occupancy metrics, not physical chip area. Reductions are computed relative to the reference within each technology.

| Post-layout metric | GF180 reference | GF180 compact | Sky130 reference | Sky130 compact |
|---|---:|---:|---:|---:|
| Sequential cell area (µm²) | 172,994.93 | 45,278.20 | 59,985.03 | 15,791.40 |
| Timing repair buffers | 3,980 | 1,541 | 4,613 | 1,361 |
| Timing repair buffer area (µm²) | 85,981.59 | 32,818.24 | 43,380.36 | 11,728.75 |
| Clock buffers | 237 | 60 | 345 | 84 |

The corrected layouts retain the substantial savings even after clock and timing-repair infrastructure is included. The compact architecture reduces sequential storage by approximately 75% in all four evaluated implementations, and reduces the platform-native area measure in each. The optimized architecture shares working state and host storage and integrates control; these are combined architectural changes, not an isolated ablation.

Sources: [completed FPGA comparison](PRELIMINARY_FPGA_RESULTS.md), [GF180 reference final cell report](https://github.com/ShlomoAbrams/tt-ascon-akiva-gf/actions/runs/52086653255/job/161055553240), [GF180 corrected final cell report](https://github.com/ShlomoAbrams/tt-ascon-gf/actions/runs/52338807423/job/161876477661), [Sky130 reference final cell report](https://github.com/ShlomoAbrams/tt-ascon-akiva-sky/actions/runs/52105008721/job/161114622960), [Sky130 corrected final cell report](https://github.com/ShlomoAbrams/tt-ascon-sky/actions/runs/52338804588/job/161876469397).

## FPGA cycle and timing results

| FPGA platform | Reference timing-derived Fmax | Compact timing-derived Fmax | Change | Reference estimated power | Compact estimated power |
|---|---:|---:|---:|---:|---:|
| Artix-7 | 125.82 MHz | 164.02 MHz | +30.4% | 112 mW | 104 mW |
| MAX 10 | 109.33 MHz | 89.03 MHz | −18.6% | 151.52 mW | 137.70 mW |

The FPGA timing indicators are from archived reports, not physically measured maximum clock rates. Both uninstrumented designs meet reported internal timing at the board-native clock (100 and 50 MHz). Timing rankings reverse across the two FPGA technologies; reduced area does not imply uniformly improved Fmax.

The two physical reference Performance runs each recorded 65,043 command cycles for 1,089 vectors; the two compact Performance runs each recorded 49,632 cycles, exactly matching the compact RTL simulation. At equal clock the compact architecture uses 23.7% fewer recorded command cycles and delivers 31.1% higher cycle-derived aggregate payload throughput over the same 17,424 payload bytes. The counters exclude host GPIO delays; compare the reported command-service boundary, not aggregate board-to-host throughput. See the [detailed hardware comparison](PRELIMINARY_FPGA_RESULTS.md).

## ASIC timing and research boundary

GF180 targets 25 MHz (40 ns); Sky130 targets 50 MHz (20 ns). Successful GDS/precheck and supplied gate-level tests do not establish timing closure. Final slow-corner setup violations remain in the reference and corrected compact layouts, with final hold checks clean. Exact corrected Fmax is not asserted; the historical compact Fmax is not reused. Tool power estimates are not activity-matched measurements and cannot establish an energy-per-bit ranking.

The demonstrated FPGA functional and cycle results and the observed post-layout area reductions are established findings for the evaluated runs. For a fully timing-closed ASIC performance comparison, complete the common KAT for both designs, use a common achievable clock per PDK, and check all timing corners. No additional FPGA experiment is required for the current paper. 
