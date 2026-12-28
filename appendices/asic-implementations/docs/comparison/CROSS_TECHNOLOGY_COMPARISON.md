# ASCON encryption: combined FPGA and preliminary GF180/Sky130 comparison

## Evidence and comparability

This combines the existing uninstrumented Basic and corrected compact FPGA builds with paired GF180 and Sky130 physical implementation runs provided by Shlomo Abrams. The ASIC runs are **preliminary** because the historical compact ASIC source is not the same corrected NIST RTL used in the FPGA appendix, and none of the four ASIC layouts closes setup timing at its target clock (25 MHz GF180, 50 MHz Sky130).

The reference GF180 [run 52086653255](https://github.com/ShlomoAbrams/tt-ascon-akiva-gf/actions/runs/52086653255) (commit `b58196f5c1264fe6df4d9f6933750617ae48020f`) adapts Akiva's modular Basic VHDL to GHDL and Tiny Tapeout. Comparison of the combined VHDL with the archived Basic source found identical round/permutation logic, simulation-only asserts removed, an equivalent static-index padding rewrite and static-index wrapper register accesses, and a Tiny Tapeout adapter. These are synthesis-portability changes; the netlist is not a literal build of the FPGA wrapper.

The compact GF180 [run 41437793127](https://github.com/ShlomoAbrams/tt-ascon-gf/actions/runs/41437793127) (commit `54279adb2a58f63d09980ed4f0db0c0bbf39cfd2`, November) uses historical `ascon_encryption.v`, not the December fixed `ascon_core.v` from upstream `1660c3c3c377fb716d26f594bf8e45191114b750`. For example, the historical code pads with 0x80 and uses the reversed word/byte representation; the corrected core pads with 0x01. A new GF180 run with the official corrected source and same 1,089 KATs is required before treating the ASIC comparison as a final NIST-compliant cross-platform result. The existing five-case historical gate-level test and one-vector reference gate-level test both passed their own expected outputs; these are not equivalent full KAT coverage.

Both ASIC runs use LibreLane 3.0.14, gf180mcuD with PDK revision `54435919abffb937387ec956209f9cf5fd2dfbee`, standard cell library gf180mcu_fd_sc_mcu7t5v0, synthesis AREA 0, 60% target placement density, 40 ns target clock and 8 ns constrained I/O delays. The Tiny Tapeout app revisions and floorplan allocations differ. Raw [GF180 metric CSV, synthesis summary and provenance](../../reports/asic/gf180/README.md) are archived.

The reference Sky130 [run 52105008721](https://github.com/ShlomoAbrams/tt-ascon-akiva-sky/actions/runs/52105008721), commit `04a2cca33c4f60f194abfd94b6e4326fa8ea737e`, uses the exact same bundled VHDL Git blob as the reference GF180 run. The historical compact Sky130 [run 41329480381](https://github.com/ShlomoAbrams/tt-ascon-sky/actions/runs/41329480381), commit `9b236ccdb6a8a64eb4300ea9a4af23ab1a005220`, also uses identical three RTL blobs to the historical compact GF180 run. Both Sky130 runs use LibreLane 3.0.14, sky130A and matching PDK revision, 50 MHz and 60% target placement density. All GDS and precheck jobs succeeded; gate-level tests passed one reference vector and five historical compact cases, respectively. See [Sky130 evidence and source identifiers](../../reports/asic/sky130/README.md).

## Combined results

All values are for complete implemented host-connected designs, not isolated round cores. Percent savings are calculated within a platform relative to the reference design.

| Platform | Reference area metric | Compact area metric | Area reduction | Reference sequential cells/FFs | Compact sequential cells/FFs | Register reduction | Target clock |
|---|---:|---:|---:|---:|---:|---:|---:|
| Xilinx Artix-7 | 667 occupied slices | 341 occupied slices | 48.88% | 2425 | 598 | 75.34% | 100 MHz |
| Altera MAX 10 | 3369 LEs | 1880 LEs | 44.20% | 2425 | 601 | 75.22% | 50 MHz |
| GF180 (historical compact) | 478896 µm² post-layout stdcell area | 203420 µm² post-layout stdcell area | 57.52% | 2422 | 601 | 75.19% | 25 MHz (not worst-corner closed) |
| Sky130 (historical compact) | 193702 µm² post-layout non-filler cell area | 80570 µm² post-layout non-filler cell area | 58.41% | 2422 | 601 | 75.19% | 50 MHz (not worst-corner closed) |

FPGA occupied slices and LEs are native packing/occupancy metrics, not physical chip area. ASIC stdcell area is the tool's reported `design__instance__area__stdcell` (filler excluded, supporting cells included); do not combine it numerically with FPGA resources. Sky130 figures are derived from the final OpenROAD cell-type reports (total area less filler, physical support cells included). The full allocated GDS macro footprint is a separate measure.

FPGA sources: [preliminary FPGA report](PRELIMINARY_FPGA_RESULTS.md); [reference Vivado utilization](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/blob/d49288115ff5f49844abe837b06cb3a687f7ba98/reports/encryption/20261124_163808/impl_utilization.rpt); [compact Vivado utilization](../../reports/encryption/basys3/20261227_104533/impl_utilization.rpt).

### GF180 physical area and overhead

| Metric | Reference | Historical compact | Reduction |
|---|---:|---:|---:|
| Synthesis mapped cell area (µm²) | 339522.8032 | 143653.8880 | 57.69% |
| Post-layout stdcell area (µm²) | 478896 | 203420 | 57.52% |
| Post-layout sequential cell area (µm²) | 172995 | 45256.2 | 73.84% |
| Timing repair buffers | 3980 | 1493 | 62.49% |
| Clock buffers | 237 | 58 | 75.53% |
| Allocated macro die area (µm²) | 792792 | 350009 | 55.85% |
| Allocated TT tiles | 3×4 (12) | 3×2 (6) | 50% |

The GF180 area benefit persists after physical implementation and timing repair. The 75% sequential count saving persists on all four platforms, suggesting a robust architectural benefit rather than merely favorable FPGA mapping. This is still a hypothesis to confirm using matched corrected ASIC RTL.

### Sky130 physical area and overhead

| Metric | Reference | Historical compact | Reduction |
|---|---:|---:|---:|
| Synthesis mapped cell area (µm²) | 136275.6992 | 63392.0480 | 53.48% |
| Post-layout non-filler cell area (µm²) | 193702.02 | 80569.78 | 58.41% |
| Post-layout sequential cell area (µm²) | 59985.03 | 15791.40 | 73.67% |
| Timing repair buffers | 4613 | 1376 | 70.17% |
| Timing repair buffer area (µm²) | 43380.36 | 11840.11 | 72.71% |
| Clock buffers | 345 | 87 | 74.78% |
| Allocated macro die area (µm²) | 311133.40 | 114857.66 | 63.08% |
| Allocated TT tiles | 8×2 (16) | 3×2 (6) | 62.50% |

The reference's final floorplan was enlarged from 6×2 to 8×2 to relieve routing congestion. The reduced-storage design requires fewer timing repair buffers and fewer allocated tiles in both PDKs. The allocated footprint is not an optimized minimum-area test; the post-layout area includes the actual supporting cells. These comparisons show that savings can persist through physical implementation, not merely synthesis. Source: [Sky130 logs and extraction](../../reports/asic/sky130/README.md).

### Timing and power

| Platform | Reference Fmax indicator | Compact Fmax indicator | Change | Reference power estimate | Compact power estimate |
|---|---:|---:|---:|---:|---:|
| Xilinx Artix-7 | 125.82 MHz | 164.02 MHz | +30.4% | 112 mW | 104 mW |
| Altera MAX 10 | 109.33 MHz | 89.03 MHz | -18.6% | 151.52 mW | 137.70 mW |
| GF180 (historical compact) | 18.60 MHz | 16.16 MHz | -13.1% | 24.00 mW | 9.18 mW |
| Sky130 (historical compact) | Not extracted | Not extracted | — | 8.91 mW | 2.91 mW |

GF180 indicators use `1000/(40 - worst_r2r_setup_slack_ns)` with the current routed netlist, not achieved clocks or sign-off Fmax. Worst R2R setup slack: -13.776217 ns reference versus -21.884123 ns compact, both at max_ss_125C_3v00. Typical corner worst setup slack: +10.486858 and +5.481106 ns respectively. Hold is clean at all reported corners; worst hold slack +0.365387 and +0.187351 ns. Worst setup violations: 1247 and 417 endpoints respectively in the worst corner (not aggregate counts across corners). Both Magic DRC and LVS error counts are zero; Precheck passes. Negative setup slack means both layouts require another timing-closure run before sign-off at 25 MHz. Consider a common 15 MHz rerun and check all corners after optimization.

GF180 power values are the nominal TT 25°C/3.3 V estimates in the GDS logs' final IR report. In the separate archived `metrics.csv` the unqualified `power__total` fields are 29.582 and 11.581 mW (60.85% reduction); the nominal IR report gives 61.75% reduction. Do not mix those two report scopes or claim measured energy: the activity workload and exact power aggregation must be matched, and the FPGA estimates include different board/device static/I/O components. The frequency indicators also use different vendor methods.

Sky130 estimates are nominal TT 25°C/1.8 V IR-report values (67.34% lower). Both Sky130 layouts have setup violations at slow 100°C/1.60 V corners at the 50 MHz target, hold checks clean, max-slew warnings and passing routing/Magic DRC and LVS checks. Exact post-route worst slack is not extracted here, so no Sky130 Fmax estimate or timing ranking is claimed. Neither nominal power comparison establishes measured power or energy/bit.

## Interpretation and next steps

* The most consistent observation is the large reduction in sequential storage (~75% across four platforms), associated with the compact architecture sharing registers and integrating the permutation controller and state.
* Area reduction is observed within each technology, and in both ASIC PDKs even after clock/timing repair infrastructure. It is not just moving registers from the core to the wrapper.
* Compact is faster by the Artix-7 timing indicator, slower by the MAX 10 and preliminary GF180 timing indicators. At the slow ASIC corners neither design has closed its respective 25/50 MHz requirement. Area minimization and timing closure are separate objectives.
* Next: rerun corrected compact GF180 and Sky130 RTL, validate both ASIC variants on the identical NIST vectors, close timing at a common clock, measure matched INIT/AD/PT/finalization cycle counts, then calculate latency, throughput/area, ADP and activity-matched energy/bit. Obtain exact Sky130 post-route slack and matched-workload power results. Keep the existing uninstrumented area baseline separate from measurement instrumentation.

The strongest potential paper claim is portable storage/area savings with technology-dependent timing costs; it is not yet a final conclusion that the compact design encrypts faster or uses less energy on every platform.
