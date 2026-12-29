# Preliminary results — architecture × implementation technology

## Paired FPGA experiment

Use the uninstrumented Basic encryption as the reference. The compact design is the official corrected three-file upstream RTL plus board adapter, not the earlier locally corrected variant. Both designs implement the same AEAD encryption function; both use one complete combinational permutation round per round cycle. Both FPGA platforms retain their board-native target clock and identical pin locations for the paired reference/compact comparison.

| Metric | Artix-7 Basic | Artix-7 compact | MAX 10 Basic | MAX 10 compact |
|---|---:|---:|---:|---:|
| Target clock (MHz) | 100 | 100 | 50 | 50 |
| Native logic resources (LUTs / LEs) | 1899 | 1169 | 3369 | 1880 |
| Combinational functions or LUTs | 1899 | 1169 | 2709 | 1880 |
| Full design FFs/registers | 2425 | 598 | 2425 | 601 |
| Core hierarchy LUTs/LEs | 1575 | 1154 | 2404 | 1498 |
| Core hierarchy FFs/registers | 1695 | 458 | 1691 | 461 |
| Worst setup slack (ns) | 2.052 | 3.903 | 10.853 | 8.768 |
| Estimated Fmax (MHz) | 125.82 | 164.02 | 109.33 | 89.03 |
| Estimated total power (mW) | 112 | 104 | 151.52 | 137.70 |
| RTL KAT | 1089 | 1089 | 1089 | 1089 |
| Physical KAT | 1089 | 1089* | 1089 | 1089* |

* Compact [Artix-7](../../reports/encryption/basys3/20261227_104533/hardware/README.md) and [MAX 10](../../reports/encryption/de10-lite/20261227_113222/hardware/README.md) physical baseline KATs independently checked against all 1,089 vectors, with identical full CSV outputs; exact loaded-file SHA-256 not recorded for either.

Sources: [Basic references](baseline.csv), [compact Artix-7 archive](../../reports/encryption/basys3/README.md), [compact MAX 10 archive](../../reports/encryption/de10-lite/README.md). Basys3 Fmax is derived from WNS at 100 MHz; MAX 10 Fmax is the Slow 85 C timing report estimate. Neither is measured. Native logic resources are not directly comparable between technologies. All power estimates are low confidence; Xilinx total dynamic power (40 to 32 mW) is not the same definition as Quartus core dynamic power (27.28 to 12.77 mW).

## Architecture-dependent and technology-dependent results

- Full-design register reduction is 75.34% on Artix-7 and 75.22% on MAX 10. Even the core hierarchy (excluding the host wrapper) shows reductions of approximately 72.98% and 72.74%. The absolute register counts are nearly invariant within each architecture across these two FPGAs. The reference has separate state and permutation handoff registers, and independent host key/nonce/data/output/tag buffers; the compact architecture integrates the round controller and working state and time-multiplexes one 128-bit host buffer. These are combined architectural changes, not a controlled ablation of a single optimization.
- Full-design logic reduction: 38.44% (LUTs, Artix-7) and 44.20% (LEs, MAX 10). Core hierarchy reductions: 26.73% and 37.69%. MAX 10 combinational functions reduce by 30.60%; LE packing explains why the LE reduction is different. Hierarchical resource counts can include cross-boundary merging and are not exact additive areas.
- Clock-frequency indicator reverses: compact Artix-7 +30.36% derived Fmax; compact MAX 10 -18.57% reported Fmax. At fixed native clocks both implementations meet specified internal timings. This is evidence of a technology/architecture interaction for the particular builds, not proof of an inherent vendor advantage or measured throughput ranking.

### Inspect the critical path, not just the round

| Build | Reported worst setup path (abbreviated names) | Data path delay |
|---|---|---:|
| Artix-7 Basic | current_top_state_reg → perm_state_in_reg | 7.827 ns (7.247 ns route) |
| Artix-7 compact | FSM_sequential_fsm_reg → state_reg | 6.039 ns (5.335 ns route) |
| MAX 10 Basic | reg_data_out → reg_output_byte | 9.008 ns |
| MAX 10 compact | data_length → shared buffer | 11.246 ns |

Evidence: [Basic Artix-7 timing](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/blob/d49288115ff5f49844abe837b06cb3a687f7ba98/reports/encryption/20261124_163808/impl_timing_summary.rpt), [compact Artix-7 timing](../../reports/encryption/basys3/20261227_104533/impl_timing_summary.rpt), [Basic MAX 10 paths](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/blob/46cf6f807110e810af06049d43c3e3ceb76c79d3/reports/encryption/20261217_152102/impl_timing_paths.rpt), [compact MAX 10 paths](../../reports/encryption/de10-lite/20261227_113222/impl_timing_paths.rpt). The worst paths are not simply the combinational round delay. The compact MAX 10 path implicates the length-dependent datapath/host buffer; inspect the detailed netlist and logic/routing contribution before assigning root cause. A target-clock and seed sweep would test robustness.

## Measurement-only physical cycle validation

The separate [instrumented Basys3 hardware run](../../reports/performance/hardware/basys3/20261228_151422/README.md) passed all 1,089 KAT/counter cases and exactly reproduces the compact RTL simulation (49,632 transaction cycles, 44,088 round-active cycles; means 45.5758 and 40.4848). The cycle-derived payload throughput at nominal 100 MHz is 280.85 Mbit/s, not measured GPIO end-to-end throughput. Vivado programming screenshot identifies the matching 20261228_151422 project build; the programmed-file SHA-256 remains unrecorded. Area and power tables above use the uninstrumented designs; the monitor introduces extra resources. The [instrumented DE10-Lite physical run](../../reports/performance/hardware/de10-lite/20261229_163458/README.md) covers all 1,089 distinct KAT and counter cases across segmented runs and retries; three original CT mismatches subsequently passed, with root cause unconfirmed. The 1,089 unique passing records exactly match Basys3 and RTL simulation for all reported phase/total cycles, yielding 911.52 ns mean and 140.43 Mbit/s pooled payload throughput at the native 50 MHz clock. The [full required Quartus build reports](../../reports/performance/encryption/de10-lite/20261229_163458/build_info.txt) and SOF are archived; SOF SHA-256 independently matches build metadata. Exact programmer evidence remains pending.

## Joint paper direction

**Research question:** Which area/storage savings transfer across FPGA and ASIC technologies, and which performance/energy trade-offs depend on mapping technology and implementation conditions?

| Architecture | Artix-7 | MAX 10 | Sky130 | GF180 |
|---|---|---|---|---|
| FPGA-origin reference (Akiva) | Archived | Archived | GDS complete; 1 supplied golden vector passes | GDS complete; 1 supplied golden vector passes |
| ASIC-origin compact (Shlomo) | Archived RTL/build; physical KAT 1089/1089* | Archived RTL/build; physical KAT 1089/1089* | Historical RTL, GDS complete; five supplied cases pass | Historical RTL, GDS complete; five supplied cases pass |

The [combined cross-technology comparison](CROSS_TECHNOLOGY_COMPARISON.md) now records both PDK pairs. The reference GF180 and Sky130 runs share identical bundled VHDL; both historical compact runs share identical older Verilog, not the corrected FPGA revision. GF180 targets 25 MHz and Sky130 50 MHz; neither paired set has worst-corner setup closure. Repeat with the corrected compact source and common full KAT, and distinguish post-layout estimates from fabricated-chip measurements.

Priority measurements:
1. Record exact programming provenance on both FPGA boards; diagnose the three intermittent CT read mismatches before claiming an uninterrupted/reliability pass. On ASIC, shared functional verification and gate-level verification where available.
2. Compare latency/cycle counts between defined input-accept and tag-valid events, separating active core computation from wrapper and host I/O. Same AD/PT lengths and transaction protocol semantics; record 0, 1, 16, 32 and longer multi-block cases where supported.
3. Report native-clock results and a common-target experiment (e.g. 25 MHz if feasible across all four technologies) with consistent clock/implementation settings within technology. A changed timing constraint alone is not a changed physical operating clock. Sweep target clocks/placement seeds to assess Fmax robustness.
4. FPGA LUT/LE and FF counts and hierarchical costs; ASIC standard-cell area and GE normalized to the same library's NAND2, sequential/combinational area split, total die footprint separately. Compare relative changes within each platform rather than converting LUT to GE.
5. Power/energy with the same workload and defined clock/activity, reporting dynamic and static separately; use VCD/SAIF or measured activity where supported, and compute payload energy per bit using the same measurement boundary. Do not rank energy from current vectorless estimates.
6. Record critical paths/routing and resource sharing, keeping the uninstrumented architectures as the primary paired comparison. Performance-instrumented reference data may support latency experiments only with matching definitions and overhead disclosed.

This is a preliminary research hypothesis and experimental plan, not a literature novelty claim, and not a final matched-revision ASIC comparison.
