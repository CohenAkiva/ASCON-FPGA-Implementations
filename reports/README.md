# ASCON FPGA — Performance Verification and Implementation Reports

## 1. Overview

This directory archives the implementation reports and verification evidence for the ASCON-AEAD128 Performance encryption and authenticated decryption implementations targeting the Digilent Basys3 FPGA board.

The Performance implementation extends the Basic implementation with a dedicated hardware performance-monitoring module that enables cycle-count measurements through the existing Raspberry Pi GPIO interface.

The objectives of this report archive are to:

- Document FPGA resource utilization.
- Evaluate the hardware overhead of performance monitoring.
- Analyze post-route timing and critical paths.
- Compare the Basic and Performance implementations.
- Record estimated FPGA power consumption.
- Maintain traceable and reproducible implementation results.
- Provide a reference for future FPGA platforms and architectural improvements.

## 2. Build Provenance

| Parameter | Value |
|---|---|
| Implementation | ASCON Performance |
| Git branch | `performance` |
| Source commit | `5d6ef72aeeade395f34c7c4200e302fb73da1f0e` |
| Development tool | AMD/Xilinx Vivado 2024.1 |
| Vivado software build | 5076996 |
| Operating system | Windows 64-bit |
| FPGA board | Digilent Basys3 |
| FPGA family | Artix-7 |
| Target part | `xc7a35tcpg236-1` |
| Top-level entity | `wrapper` |
| RTL standard | VHDL-2008 |
| Target clock frequency | 100 MHz |
| Clock period | 10.000 ns |
| Build date | November 29, 2026 |
| Requested parallel jobs | 4 |

Encryption and decryption are synthesized and implemented independently using dedicated Vivado projects.

### Build identifiers

| Operation | Build ID | Vivado project |
|---|---|---|
| Encryption | `20261129_144449` | `ASCON_Performance_Encryption` |
| Decryption | `20261129_145935` | `ASCON_Performance_Decryption` |

The corresponding `build_info.txt` files document the source revision, build configuration, source files, constraints, working-tree status, and generated artifacts.

The recorded source commit identifies the Git revision used as the basis of the builds. The complete working-tree state is documented separately in the build metadata.

## 3. Repository Structure

```text
reports/
├── README.md
├── encryption/
│   └── 20261129_144449/
│       ├── build_info.txt
│       ├── synth_utilization.rpt
│       ├── synth_hierarchical_utilization.rpt
│       ├── synth_timing_summary.rpt
│       ├── synth_timing_paths.rpt
│       ├── synth_control_sets.rpt
│       ├── impl_utilization.rpt
│       ├── impl_hierarchical_utilization.rpt
│       ├── impl_timing_summary.rpt
│       ├── impl_timing_paths.rpt
│       ├── impl_power.rpt
│       ├── impl_clock_utilization.rpt
│       ├── impl_control_sets.rpt
│       ├── impl_io.rpt
│       ├── impl_cdc.rpt
│       ├── impl_drc.rpt
│       ├── impl_methodology.rpt
│       └── impl_check_timing.rpt
└── decryption/
    └── 20261129_145935/
        ├── build_info.txt
        ├── synth_utilization.rpt
        ├── synth_hierarchical_utilization.rpt
        ├── synth_timing_summary.rpt
        ├── synth_timing_paths.rpt
        ├── synth_control_sets.rpt
        ├── impl_utilization.rpt
        ├── impl_hierarchical_utilization.rpt
        ├── impl_timing_summary.rpt
        ├── impl_timing_paths.rpt
        ├── impl_power.rpt
        ├── impl_clock_utilization.rpt
        ├── impl_control_sets.rpt
        ├── impl_io.rpt
        ├── impl_cdc.rpt
        ├── impl_drc.rpt
        ├── impl_methodology.rpt
        └── impl_check_timing.rpt
```

Each build produces:

- 5 synthesis reports.
- 12 implementation reports.
- 1 build metadata file.

The two builds therefore produce a total of 36 report and metadata files.

Original Vivado reports should remain unmodified. Additional builds should be archived in separate timestamped directories.

## 4. Build Completion Status

| Build stage | Encryption | Decryption |
|---|---|---|
| RTL elaboration | Completed | Completed |
| Synthesis | Completed | Completed |
| Logic optimization | Completed | Completed |
| Placement | Completed | Completed |
| Routing | Completed | Completed |
| Report generation | Completed | Completed |
| Bitstream generation | Completed | Completed |
| Physical hardware verification of current build | 1,089/1,089 PASS | 1,122/1,122 PASS |

Successful bitstream generation is recorded in the build logs and metadata.

It does not, by itself, establish functional correctness on the physical FPGA board.

## 5. Post-Route Resource Utilization

The following results describe the complete wrapper-based implementations, including the ASCON core, GPIO interface, control logic, and performance monitor.

| Resource | Available | Encryption | Utilization | Decryption | Utilization |
|---|---:|---:|---:|---:|---:|
| Slice LUTs | 20,800 | 1,956 | 9.40% | 2,132 | 10.25% |
| Flip-Flops | 41,600 | 2,521 | 6.06% | 2,540 | 6.11% |
| Occupied Slices | — | 686 | — | 733 | — |
| SLICEL | — | 555 | — | 621 | — |
| SLICEM | — | 131 | — | 112 | — |
| Control Sets | — | 70 | — | 85 | — |
| DSP | 90 | 0 | 0% | 0 | 0% |
| Block RAM Tiles | 50 | 0 | 0% | 0 | 0% |
| Bonded I/O | 106 | 26 | 24.53% | 26 | 24.53% |

Both implementations retain substantial unused FPGA resources.

The performance-monitoring functionality does not require additional external I/O pins, DSP blocks, or block RAM resources.

Source reports:

- [Encryption implementation utilization](encryption/20261129_144449/impl_utilization.rpt)
- [Decryption implementation utilization](decryption/20261129_145935/impl_utilization.rpt)

## 6. Synthesis versus Implementation

| Metric | ENC Synthesis | ENC Implementation | DEC Synthesis | DEC Implementation |
|---|---:|---:|---:|---:|
| Slice LUTs | 1,983 | 1,956 | 2,167 | 2,132 |
| Flip-Flops | 2,521 | 2,521 | 2,540 | 2,540 |
| F7 Multiplexers | 18 | 18 | 6 | 6 |
| F8 Multiplexers | 9 | 9 | 3 | 3 |

Physical implementation reduces the reported LUT utilization by:

- Encryption: 27 LUTs, approximately 1.36%.
- Decryption: 35 LUTs, approximately 1.62%.

The number of flip-flops remains unchanged.

These differences reflect physical optimization and LUT packing during implementation.

Post-route resource utilization is used as the primary reference for architectural comparisons.

## 7. Hierarchical Resource Utilization

### Encryption

| Module | LUTs | Flip-Flops |
|---|---:|---:|
| Wrapper logic, excluding child modules | 249 | 730 |
| ASCON AEAD logic, excluding permutation | 622 | 1,042 |
| ASCON permutation | 930 | 653 |
| ASCON performance monitor | 158 | 96 |
| Complete implementation | 1,956 | 2,521 |

### Decryption

| Module | LUTs | Flip-Flops |
|---|---:|---:|
| Wrapper logic, excluding child modules | 275 | 748 |
| ASCON AEAD logic, excluding permutation | 687 | 1,043 |
| ASCON permutation | 1,013 | 653 |
| ASCON performance monitor | 163 | 96 |
| Complete implementation | 2,132 | 2,540 |

Hierarchical LUT counts are not necessarily strictly additive because Vivado may combine logic across hierarchy boundaries.

The complete implementation totals should be used when reporting physical FPGA resource consumption.

Source reports:

- [Encryption hierarchical utilization](encryption/20261129_144449/impl_hierarchical_utilization.rpt)
- [Decryption hierarchical utilization](decryption/20261129_145935/impl_hierarchical_utilization.rpt)

## 8. Performance Monitor Hardware Cost

The `ASCON_PERFORMANCE_MONITOR` module provides hardware cycle-count measurements.

The externally accessible monitoring functionality includes three 32-bit registers:

| Register | Width | Purpose |
|---|---:|---|
| `active_count` | 32 bits | Counts cycles during the current command |
| `last_count` | 32 bits | Stores the completed command cycle count |
| `total_count` | 32 bits | Accumulates transaction cycle counts |
| Total | 96 bits | Command-level monitoring storage |

The resulting register cost is:

```text
3 × 32 = 96 Flip-Flops
```

### Monitor utilization

| Metric | Encryption | Decryption |
|---|---:|---:|
| Monitor LUTs | 158 | 163 |
| Monitor Flip-Flops | 96 | 96 |
| Monitor share of total LUTs | 8.08% | 7.65% |
| Monitor share of total Flip-Flops | 3.81% | 3.78% |

The identical flip-flop counts are consistent with the three 32-bit command-level monitoring registers.

The additional core-level monitoring signals used by simulation are not exposed through the external GPIO interface. Their associated logic may be removed during synthesis when it does not contribute to observable outputs.

The precise retention or removal of individual internal registers requires netlist inspection.

## 9. Comparison with the Basic Implementation

Reference baseline:

- Branch: `basic`
- Reference tag: `basys3-basic-v1.1`
- Original build source commit: `15328f4e1cbe695037201f577145071b68a59101`

The Basic implementation provides the reference architecture without the dedicated performance monitor.

### Encryption overhead

| Resource | Basic | Performance | Difference | Relative change |
|---|---:|---:|---:|---:|
| LUTs | 1,899 | 1,956 | +57 | +3.00% |
| Flip-Flops | 2,425 | 2,521 | +96 | +3.96% |
| Slices | 667 | 686 | +19 | +2.85% |
| Control Sets | 67 | 70 | +3 | +4.48% |

### Decryption overhead

| Resource | Basic | Performance | Difference | Relative change |
|---|---:|---:|---:|---:|
| LUTs | 2,069 | 2,132 | +63 | +3.04% |
| Flip-Flops | 2,444 | 2,540 | +96 | +3.93% |
| Slices | 684 | 733 | +49 | +7.16% |
| Control Sets | 82 | 85 | +3 | +3.66% |

### Interpretation

The performance-monitoring extension increases total LUT and flip-flop utilization by less than 4% in both implementations.

The standalone hierarchical cost of the monitor differs from the net resource increase of the complete design.

This distinction results from changes in synthesis optimization, logic sharing, LUT packing, and physical implementation.

The monitor's hierarchical LUT utilization must therefore not be interpreted as the exact net LUT overhead of the Performance implementation.

## 10. Post-Route Timing Analysis

Both implementations target a 100 MHz system clock.

| Timing metric | Encryption | Decryption |
|---|---:|---:|
| Target frequency | 100 MHz | 100 MHz |
| Clock period | 10.000 ns | 10.000 ns |
| Worst Negative Slack (WNS) | +2.533 ns | +2.543 ns |
| Total Negative Slack (TNS) | 0.000 ns | 0.000 ns |
| Worst Hold Slack (WHS) | +0.009 ns | +0.011 ns |
| Total Hold Slack (THS) | 0.000 ns | 0.000 ns |
| Worst Pulse Width Slack | +4.500 ns | +4.500 ns |
| Setup failing endpoints | 0 | 0 |
| Hold failing endpoints | 0 | 0 |

Both routed timing reports state:

> All user specified timing constraints are met.

This establishes timing closure for the analyzed constrained paths at the target frequency.

It does not establish complete timing closure of the asynchronous external GPIO interface.

Source reports:

- [Encryption timing summary](encryption/20261129_144449/impl_timing_summary.rpt)
- [Decryption timing summary](decryption/20261129_145935/impl_timing_summary.rpt)

## 11. Estimated Maximum Clock Frequency

An approximate maximum clock frequency can be derived from the target clock period and the post-route setup slack:

```text
Estimated minimum clock period = Target period - WNS

Estimated Fmax (MHz) = 1000 / Estimated minimum period (ns)
```

| Implementation | WNS (ns) | Estimated minimum period (ns) | Estimated Fmax (MHz) |
|---|---:|---:|---:|
| Basic Encryption | 2.052 | 7.948 | 125.82 |
| Basic Decryption | 2.868 | 7.132 | 140.21 |
| Performance Encryption | 2.533 | 7.467 | 133.92 |
| Performance Decryption | 2.543 | 7.457 | 134.10 |

The Performance encryption implementation shows an approximately 6.44% increase in estimated Fmax relative to Basic encryption.

The Performance decryption implementation shows an approximately 4.36% decrease relative to Basic decryption.

These estimates are derived from a single implementation at a 100 MHz target constraint.

They are not independently verified maximum operating frequencies.

A dedicated frequency sweep, implementation at tighter clock constraints, and hardware validation would be required to establish a verified maximum frequency.

## 12. Critical Path Analysis

### Performance Encryption

| Parameter | Value |
|---|---|
| Source | `u_ascon/current_top_state_reg[2]/C` |
| Destination | `u_ascon/state_reg_reg[213]/D` |
| Path type | Setup |
| Data path delay | 7.434 ns |
| Logic delay | 0.580 ns |
| Routing delay | 6.854 ns |
| Logic levels | 1 |
| Logic resources | 1 LUT6 |
| Reported fanout | 531 |
| Logic delay contribution | 7.80% |
| Routing delay contribution | 92.20% |

The encryption critical path is dominated by routing delay rather than combinational logic depth.

High-fanout control signals and physical placement are therefore relevant targets for future optimization.

### Performance Decryption

| Parameter | Value |
|---|---|
| Source | `u_ascon/key_internal_reg_reg[122]/C` |
| Destination | `u_ascon/DATA_OUT_reg[33]/CE` |
| Path type | Setup |
| Data path delay | 7.173 ns |
| Logic delay | 2.947 ns |
| Routing delay | 4.226 ns |
| Logic levels | 14 |
| Logic resources | 11 CARRY4, 1 LUT4, 2 LUT6 |
| Logic delay contribution | 41.08% |
| Routing delay contribution | 58.92% |

The decryption critical path contains a significantly deeper combinational logic structure.

The path terminates at the clock-enable input of an output register and may be associated with authentication-dependent output control.

Confirmation of its exact functional role requires detailed RTL and netlist analysis.

### Critical path comparison

| Implementation | Logic delay (ns) | Routing delay (ns) | Total data path delay (ns) |
|---|---:|---:|---:|
| Basic Encryption | 0.580 | 7.247 | 7.827 |
| Basic Decryption | 2.965 | 3.887 | 6.852 |
| Performance Encryption | 0.580 | 6.854 | 7.434 |
| Performance Decryption | 2.947 | 4.226 | 7.173 |

The critical paths of different implementations are not necessarily identical.

Consequently, these comparisons characterize the worst reported paths of each implementation rather than tracking a single unchanged physical path.

Neither reported Performance critical path is located within the performance monitor itself.

## 13. Estimated Power Consumption

| Power metric | Basic ENC | Basic DEC | Performance ENC | Performance DEC |
|---|---:|---:|---:|---:|
| Total on-chip power (mW) | 112 | 119 | 112 | 120 |
| Static power (mW) | 72 | 72 | 72 | 72 |
| Dynamic power (mW) | 40 | 48 | 40 | 48 |

Individual rounded power components may not sum exactly to the reported total.

### Power analysis limitations

- The reports contain estimated on-chip FPGA power.
- Power estimation confidence is low.
- The estimates are based on assumed switching activity rather than a representative measured hardware workload.
- Raspberry Pi power consumption is not included.
- Board-level power supply losses are not included.
- Small differences between implementations should not be interpreted as experimentally verified power differences.

Future work should include simulation-derived switching activity, such as SAIF data, and physical power measurements.

Source reports:

- [Encryption power report](encryption/20261129_144449/impl_power.rpt)
- [Decryption power report](decryption/20261129_145935/impl_power.rpt)

## 14. Clocking Architecture

Both Performance implementations use a single 100 MHz system clock.

| Clock resource | Encryption | Decryption |
|---|---:|---:|
| BUFG | 1 | 1 |
| MMCM | 0 | 0 |
| PLL | 0 | 0 |

The performance monitor operates within the existing FPGA clock domain.

No additional generated clock is required for command-level cycle measurement.

The external Raspberry Pi GPIO signals remain asynchronous relative to the FPGA system clock.

## 15. Design Rule Checks and Timing Coverage

| Verification metric | Encryption | Decryption |
|---|---:|---:|
| DRC violations | 0 | 0 |
| Unconstrained internal endpoints | 0 | 0 |
| Combinational loops | 0 | 0 |
| Registers without clock | 0 | 0 |
| Input ports without input delay | 17 | 17 |
| Output ports without output delay | 8 | 8 |
| TIMING-18 methodology warnings | 25 | 25 |

### External interface limitation

The current XDC files define the FPGA system clock, pin assignments, and electrical I/O standards.

They do not establish complete external input/output timing constraints for the asynchronous Raspberry Pi GPIO interface.

The positive timing slack and successful implementation results must therefore be interpreted within the scope of the existing constraints.

The CDC reports do not provide comprehensive coverage of the asynchronous external interface.

An empty CDC path report must not be interpreted as proof that all clock-domain crossing and asynchronous interface risks have been eliminated.

Further verification should address:

- Synchronization of external control signals.
- Stability of address and data buses.
- Asynchronous reset behavior.
- External interface timing requirements.
- Hardware communication reliability.

## 16. Functional Simulation Verification

The Performance implementation includes simulation workflows covering:

- Encryption known-answer tests.
- Decryption known-answer tests.
- Negative authentication tests.
- Wrapper-level integration tests.
- Performance-monitor functionality.
- Command-level cycle-count verification.
- Internal core-level performance measurements.

Previously recorded simulation results include successful execution of eight simulation workflows.

The simulation architecture, testbench descriptions, test coverage, and recorded cycle measurements are documented in:

[Simulation documentation](../simulation/README.md)

The November 29 implementation builds do not constitute a new execution of the complete simulation regression.

## 17. Hardware Verification Status

### Historical encryption verification

Earlier project records document:

- Raspberry Pi 5 GPIO communication with the Basys3 encryption wrapper.
- Execution of 1,089 ASCON known-answer test vectors.
- Reported result: 1,089 out of 1,089 cases passed.
- Ciphertext and authentication tag comparisons.
- FPGA cycle-count measurements.

Historical log filename:

`ascon_v2_results_1089.txt`

### Historical decryption verification

Earlier project records document:

| Metric | Recorded result |
|---|---:|
| Available KAT vectors | 1,089 |
| Supported vectors | 561 |
| Unsupported vectors | 528 |
| Valid-tag tests | 561 |
| Corrupted-tag tests | 561 |
| Total individual tests | 1,122 |
| Reported passed tests | 1,122 |
| Reported failed tests | 0 |

Historical log filename:

`ascon_decrypt_results_with_negative.txt`

The single-block decryption wrapper supports ciphertext lengths up to 16 bytes per transaction.

Unsupported vectors are not counted as successful tests.

### Current build verification status

The historical hardware results are retained as project history.

They must not be attributed automatically to the November 29, 2026 bitstreams.

The historical logs are not part of the two current timestamped Vivado report sets.

The full physical FPGA regressions passed: 1,089/1,089 encryption and 1,122/1,122 decryption/authentication tests (561 valid and 561 invalid TAG); hardware cycle counts and host times are archived. Each valid/invalid decryption pair has equal measured cycles in the tested cases. See the [encryption log](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/tree/performance/reports/encryption/hardware) and [decryption log](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/tree/performance/reports/decryption/hardware). Independent bitstream readback was not captured.

## 18. Performance Measurement Interpretation

The hardware performance monitor provides FPGA command-level cycle measurements.

At the configured system clock:

```text
Clock frequency = 100 MHz

Clock period = 10 ns

FPGA measured latency (ns) = Cycle count × 10
```

Effective payload throughput can be calculated as:

```text
Throughput (Mbit/s) =
    Payload size (bits) × Clock frequency (MHz)
    / Total measured cycles
```

For example, a previously recorded simulation case with a 16-byte plaintext and a total measured count of 47 cycles gives:

```text
Payload size = 128 bits
Measured latency = 470 ns
Effective payload throughput = 272.34 Mbit/s
```

This is an example derived from recorded simulation cycle counts, not a new hardware measurement.

The FPGA cycle measurements exclude Raspberry Pi software execution and GPIO transfer overhead.

The following metrics must be distinguished:

- FPGA command-level latency.
- FPGA transaction-level accumulated latency.
- Internal cryptographic core latency.
- Effective FPGA payload throughput.
- Host-side transaction latency.
- End-to-end GPIO communication throughput.

The performance monitor improves measurement capabilities; it does not inherently accelerate the ASCON algorithm.

## 19. Consolidated Implementation Comparison

All resource and timing values in the following table refer to routed wrapper-based implementations.

| Metric | Basic ENC | Basic DEC | Performance ENC | Performance DEC |
|---|---:|---:|---:|---:|
| LUTs | 1,899 | 2,069 | 1,956 | 2,132 |
| Flip-Flops | 2,425 | 2,444 | 2,521 | 2,540 |
| Occupied Slices | 667 | 684 | 686 | 733 |
| Control Sets | 67 | 82 | 70 | 85 |
| WNS (ns) | 2.052 | 2.868 | 2.533 | 2.543 |
| TNS (ns) | 0 | 0 | 0 | 0 |
| WHS (ns) | 0.021 | 0.034 | 0.009 | 0.011 |
| THS (ns) | 0 | 0 | 0 | 0 |
| Target clock (MHz) | 100 | 100 | 100 | 100 |
| Estimated Fmax (MHz) | 125.82 | 140.21 | 133.92 | 134.10 |
| Estimated power (mW) | 112 | 119 | 112 | 120 |
| DSP | 0 | 0 | 0 | 0 |
| BRAM | 0 | 0 | 0 | 0 |
| I/O | 26 | 26 | 26 | 26 |
| DRC violations | 0 | 0 | 0 | 0 |

The comparison provides a common reference for future architectural extensions and FPGA platforms.

## 20. Generated Bitstreams

The corresponding bitstreams are generated separately from the report directories:

```text
bitstreams/
├── encryption/
│   └── 20261129_144449/
│       └── ascon_performance_encrypt.bit
└── decryption/
    └── 20261129_145935/
        └── ascon_performance_decrypt.bit
```

The build metadata records a generated bitstream size of 2,192,115 bytes for each implementation.

Bitstream availability, integrity, and correspondence with the archived source revision should be confirmed before publishing a release.

See the bitstream documentation for programming instructions and verification status.

## 21. Reproducible Build Workflow

The Performance branch includes dedicated Vivado Tcl build scripts:

```text
scripts/build_encrypt.tcl
scripts/build_decrypt.tcl
```

The automated workflow includes:

1. Repository root detection.
2. Git executable detection.
3. Git branch verification.
4. Source commit identification.
5. Vivado project-name verification.
6. FPGA part verification.
7. Empty-project verification.
8. Source-file availability checks.
9. Local RTL and XDC source snapshot creation.
10. VHDL-2008 source configuration.
11. Synthesis.
12. Synthesis report generation.
13. Post-synthesis checkpoint generation.
14. Implementation and routing.
15. Post-route report generation.
16. Post-route checkpoint generation.
17. Bitstream generation.
18. Build metadata completion.

The source snapshots and checkpoints are stored locally within the dedicated Vivado projects.

They are not included in the 36 archived report and metadata files.

See [Build scripts documentation](../scripts/README.md) for detailed execution instructions.

## 22. Engineering Conclusions

The current implementation results demonstrate that:

- The performance monitor can be integrated into both encryption and decryption designs with limited additional FPGA resource utilization.
- The monitor adds exactly 96 flip-flops to each complete implementation.
- Total LUT and flip-flop overhead remains below 4% relative to the Basic implementation.
- Both Performance implementations meet the existing internal timing constraints at 100 MHz.
- The existing GPIO pin assignments remain unchanged.
- No additional DSP or block RAM resources are required.
- Encryption timing is primarily limited by routing delay.
- Decryption timing involves a deeper combinational logic path.
- The Basys3 device retains significant resources for future architectural extensions.

These results establish an implementation reference for subsequent development, subject to the documented timing, power-estimation, and hardware-verification limitations.

## 23. Future Work

Potential extensions include:

- Physical validation of the tested Performance configurations — completed.
- Complete positive and negative hardware KAT regression — passed.
- Improved external GPIO timing and CDC verification.
- Automated collection of hardware performance measurements — completed.
- Frequency-sweep experiments.
- High-fanout control-signal optimization.
- Authentication-path timing optimization.
- Simulation-based power estimation using switching activity.
- Physical power measurements.
- Extended multi-block authenticated decryption.
- Cross-platform FPGA resource and performance comparisons.

## 24. Related Documentation

- [Project overview](../README.md)
- [RTL architecture](../rtl/README.md)
- [Simulation and verification](../simulation/README.md)
- [FPGA constraints](../constraints/README.md)
- [Raspberry Pi software](../software/README.md)
- [Automated build scripts](../scripts/README.md)
- [Bitstream archive](../bitstreams/README.md)

---

**Implementation:** ASCON Performance

**Platform:** Digilent Basys3 / AMD Xilinx Artix-7

**Build tool:** Vivado 2024.1

**Build status:** Encryption and decryption completed

**Current hardware verification:** Completed — applicable KAT and cycle measurements archived

**Basys3 reference tag:** `basys3-performance-v1.0`