# ASCON Implementation Reports — Extended Decryption

## 1. Overview

This directory contains the Vivado synthesis, implementation, timing, utilization, power, and design verification reports for the Extended Decryption branch of the ASCON FPGA project.

The Extended Decryption implementation introduces a two-pass authenticated-decryption architecture that supports multi-block ciphertext messages without requiring storage of the complete message inside the FPGA.

The encryption implementation remains functionally identical to the Basic implementation.

Both implementations were successfully synthesized, placed, routed, and converted into FPGA configuration bitstreams.

## 2. Build Environment

| Parameter | Configuration |
|---|---|
| Branch | extended-decryption |
| Development tool | AMD Vivado 2024.1 |
| Hardware platform | Digilent Basys3 |
| FPGA family | Xilinx Artix-7 |
| FPGA part | xc7a35tcpg236-1 |
| Hardware description language | VHDL-2008 |
| Target clock frequency | 100 MHz |
| Target clock period | 10 ns |
| Top-level entity | wrapper |
| Build methodology | Automated Tcl project-mode flow |
| Basic reference release | basys3-basic-v1.1 |
| Planned release | basys3-extended-decryption-v1.0 |

Encryption and decryption are implemented in separate Vivado projects because both external interfaces use the same top-level entity name.

## 3. Directory Structure

```
reports/
├── README.md
├── encryption/
│   └── 20261201_195154/
│       ├── build_info.txt
│       ├── synth_*.rpt
│       └── impl_*.rpt
└── decryption/
    └── 20261201_201201/
        ├── build_info.txt
        ├── synth_*.rpt
        └── impl_*.rpt
```

Each timestamped directory represents an independent FPGA build.

The original Vivado reports are retained as the primary source of implementation results.

## 4. Build Identification

| Parameter | Encryption | Extended Decryption |
|---|---|---|
| Build ID | 20261201_195154 | 20261201_201201 |
| Project | ASCON_Extended_Encryption | ASCON_Extended_Decryption |
| Build date | 2026-12-01 | 2026-12-01 |
| Build status | Completed | Completed |
| Synthesis | Passed | Passed |
| Implementation | Passed | Passed |
| Bitstream generation | Completed | Completed |
| User-specified timing constraints | Met | Met |

The `build_info.txt` files record the source commit, branch, build environment, source files, constraints, working-tree status, and build completion information.

The builds were performed during branch preparation, before the final release commit.

## 5. Report Inventory

Each build contains the following reports.

### 5.1 Synthesis Reports

| File | Description |
|---|---|
| synth_utilization.rpt | Resource utilization after synthesis |
| synth_hierarchical_utilization.rpt | Resource utilization by design hierarchy |
| synth_timing_summary.rpt | Preliminary timing analysis |
| synth_timing_paths.rpt | Detailed synthesis timing paths |
| synth_control_sets.rpt | Register control-set analysis |

### 5.2 Implementation Reports

| File | Description |
|---|---|
| impl_utilization.rpt | Final FPGA resource utilization |
| impl_hierarchical_utilization.rpt | Post-implementation hierarchical utilization |
| impl_timing_summary.rpt | Final timing summary |
| impl_timing_paths.rpt | Detailed post-route timing paths |
| impl_drc.rpt | Design rule checks |
| impl_power.rpt | Estimated on-chip power consumption |
| impl_clock_utilization.rpt | Clock resource utilization |
| impl_control_sets.rpt | Implemented register control sets |
| impl_io.rpt | FPGA input/output configuration |
| impl_cdc.rpt | Clock domain crossing analysis |
| impl_methodology.rpt | Design methodology checks |
| impl_check_timing.rpt | Timing constraint completeness checks |

### 5.3 Build Metadata

`build_info.txt` provides traceability between the generated reports, the source revision, the development environment, and the corresponding bitstream.

## 6. Post-Synthesis Resource Utilization

| Resource | Encryption | Extended Decryption |
|---|---:|---:|
| Logical LUT instances | 2,226 | 2,450 |
| Slice LUTs | 1,924 | 2,187 |
| Flip-flops | 2,425 | 2,446 |
| Block RAM | 0 | 0 |
| DSP blocks | 0 | 0 |

Logical LUT instance counts and physical Slice LUT utilization are different metrics.

Vivado can combine compatible logical functions into shared physical LUT resources. Additional optimization and packing occur during implementation.

Final hardware comparisons in this project are therefore based on post-implementation utilization.

## 7. Post-Implementation Resource Utilization

| Resource | Available | Encryption | Extended Decryption |
|---|---:|---:|---:|
| Slice LUTs | 20,800 | 1,899 | 2,158 |
| Slice Registers | 41,600 | 2,425 | 2,446 |
| Occupied Slices | 8,150 | 667 | 716 |
| Block RAM Tiles | 50 | 0 | 0 |
| DSP Blocks | 90 | 0 | 0 |
| Bonded I/O | 106 | 26 | 26 |

### 7.1 Device Utilization

| Resource | Encryption | Extended Decryption |
|---|---:|---:|
| Slice LUTs | 9.13% | 10.38% |
| Slice Registers | 5.83% | 5.88% |
| Occupied Slices | 8.18% | 8.79% |
| Block RAM Tiles | 0% | 0% |
| DSP Blocks | 0% | 0% |
| Bonded I/O | 24.53% | 24.53% |

Both implementations occupy a relatively small portion of the Artix-7 FPGA resources, leaving substantial capacity for future architectural extensions.

The absence of Block RAM utilization is particularly relevant to the extended decryption architecture, which does not require a complete-message buffer.

## 8. Timing Analysis

Timing results are taken from the final post-route timing reports.

| Metric | Encryption | Extended Decryption |
|---|---:|---:|
| Target clock period | 10 ns | 10 ns |
| Target clock frequency | 100 MHz | 100 MHz |
| Worst Negative Slack (WNS) | 2.052 ns | 2.595 ns |
| Total Negative Slack (TNS) | 0 ns | 0 ns |
| Worst Hold Slack (WHS) | 0.021 ns | 0.026 ns |
| Total Hold Slack (THS) | 0 ns | 0 ns |
| Worst Pulse Width Slack (WPWS) | 4.500 ns | 4.500 ns |
| Setup failing endpoints | 0 | 0 |
| Hold failing endpoints | 0 | 0 |

Both implementations satisfy all user-specified timing constraints at the target clock frequency of 100 MHz.

This result applies to the timing paths covered by the current constraints. It does not constitute complete timing verification of the external asynchronous GPIO interface.

## 9. Estimated Maximum Clock Frequency

An approximate maximum clock frequency can be calculated using the post-route setup slack:

```
Estimated minimum period = Target clock period - WNS

Estimated Fmax [MHz] = 1000 / Estimated minimum period [ns]
```

| Metric | Encryption | Extended Decryption |
|---|---:|---:|
| Estimated minimum period | 7.948 ns | 7.405 ns |
| Estimated Fmax | 125.82 MHz | 135.04 MHz |

These values are analytical estimates derived from the existing implementation.

They do not represent independently verified maximum operating frequencies. Verification at higher frequencies would require additional timing analysis and potentially new implementation runs with tighter clock constraints.

The validated implementation target remains 100 MHz.

## 10. Critical Path Analysis

| Metric | Encryption | Extended Decryption |
|---|---:|---:|
| Data path delay | 7.827 ns | 7.124 ns |
| Logic delay | 0.580 ns | 2.803 ns |
| Routing delay | 7.247 ns | 4.321 ns |
| Logic levels | 1 | 14 |
| Logic contribution | 7.41% | 39.35% |
| Routing contribution | 92.59% | 60.65% |

### 10.1 Encryption

The reported critical path is associated with control-signal propagation between the encryption state machine and the permutation input register.

Routing delay dominates the path, with a reported high fan-out of 648.

Potential future optimization directions include control-signal replication, fan-out reduction, and improved physical placement.

### 10.2 Extended Decryption

The reported critical path originates from a permutation output register and terminates at a clock-enable input of a decryption output register.

The path includes LUT logic and a chain of CARRY4 primitives.

Although the decryption path contains more logic levels, its total data path delay is lower than that of the encryption implementation.

Further netlist analysis would be required to identify the exact VHDL expressions responsible for the carry-chain structure.

## 11. Power Analysis

The following values are Vivado estimates of total on-chip power.

| Power Component | Encryption | Extended Decryption |
|---|---:|---:|
| Device static power | 72 mW | 72 mW |
| Dynamic power | 40 mW | 48 mW |
| Total on-chip power | 112 mW | 120 mW |
| Estimation confidence | Low | Low |

The reported power values are estimates rather than physical measurements.

No workload-specific switching activity file was used for these builds. Consequently, small differences in estimated power should not be interpreted as precise measured differences.

The two-pass architecture processes the message twice during successful authenticated decryption. Its energy consumption per message may therefore increase even when estimated instantaneous power remains similar.

Energy per message and actual execution time require additional measurements.

## 12. Design Rule and Methodology Checks

| Check | Encryption | Extended Decryption |
|---|---:|---:|
| DRC violations | 0 | 0 |
| Unconstrained internal endpoints | 0 | 0 |
| Registers without clock | 0 | 0 |
| Combinational loops | 0 | 0 |
| Missing input delay constraints | 17 | 17 |
| Missing output delay constraints | 8 | 8 |
| Methodology warnings | 25 | 25 |

The methodology warnings are associated with missing external input and output delay constraints.

These limitations are retained and documented rather than suppressed.

## 13. Clock Domain Crossing and External Interface

The Raspberry Pi communicates with the FPGA through an asynchronous GPIO interface.

The wrapper includes two-stage synchronizers for the read and write control strobes.

The associated multi-bit address and data buses rely on a bundled-data communication protocol in which the host maintains stable signals around the synchronized control events.

The current CDC reports do not provide complete verification of these external asynchronous paths.

Successful internal timing closure must therefore not be interpreted as complete CDC or external interface validation.

Additional hardware testing and interface timing verification remain necessary.

## 14. Two-Pass Architecture and Hardware Cost

The Extended Decryption implementation reuses a single ASCON authenticated-decryption core during two sequential passes:

1. Verification pass: process the complete ciphertext and associated data while suppressing plaintext output.
2. Release pass: replay the verified transaction and release plaintext block by block.

The architecture removes the fixed single-block ciphertext limitation of the Basic wrapper without introducing a complete-message buffer inside the FPGA.

Compared with Basic decryption, the observed post-implementation resource differences are:

| Resource | Basic | Extended | Net Increase |
|---|---:|---:|---:|
| Slice LUTs | 2,069 | 2,158 | 89 (4.30%) |
| Flip-flops | 2,444 | 2,446 | 2 (0.082%) |
| Occupied Slices | 684 | 716 | 32 (4.68%) |
| Block RAM | 0 | 0 | 0 |
| DSP Blocks | 0 | 0 | 0 |

These figures describe the net differences between the complete implemented designs, rather than the isolated utilization of the additional control logic.

The main architectural trade-off is increased processing and communication time in exchange for bounded FPGA message-storage requirements.

## 15. Trusted Replay Assumption

The security of plaintext release depends on the host replaying the same authenticated transaction during the second pass.

The key, nonce, associated data, ciphertext, authentication tag, block ordering, block lengths, and relevant transaction metadata must remain consistent between the two passes.

The FPGA wrapper does not independently enforce complete replay identity.

Although authentication is checked again during the release pass, a final authentication failure cannot retract plaintext blocks that have already been released.

The architecture must therefore be used with a trusted host and a reliable replay mechanism.

## 16. Generated Bitstreams

| Implementation | Bitstream |
|---|---|
| Encryption | ascon_extended_encrypt.bit |
| Extended Decryption | ascon_extended_decrypt.bit |

The generated bitstreams are stored in the corresponding timestamped directories under `bitstreams/`.

Both build metadata files report a bitstream size of 2,192,115 bytes.

Bitstream generation has completed successfully. Both bitstream files have been checked for existence and size consistency, and their SHA-256 checksums have been recorded. Physical FPGA programming and hardware validation remain pending.

## 17. Reproducibility

The encryption RTL and corresponding constraints are unchanged relative to the Basic implementation.

The Extended encryption build reproduces the Basic encryption results for LUT utilization, register utilization, occupied slices, timing slack, and estimated power.

This agreement provides evidence of implementation reproducibility for the reported metrics.

It does not establish binary equivalence between the generated bitstreams.

The original build metadata and reports should be preserved without modification.

## 18. Verification Status

| Verification Stage | Status |
|---|---|
| Encryption RTL simulation | Completed by project author |
| Extended decryption RTL simulation | Completed by project author |
| Python syntax validation | Passed |
| Python protocol mock tests | Passed |
| Encryption synthesis | Passed |
| Extended decryption synthesis | Passed |
| Encryption implementation | Passed |
| Extended decryption implementation | Passed |
| User-specified timing constraints at 100 MHz | Met |
| Design rule checks | Passed |
| Bitstream generation | Completed |
| Bitstream file size and checksum recording | Completed |
| Extended decryption physical FPGA testing | Pending |
| Raspberry Pi GPIO integration testing | Pending |
| Complete external interface timing verification | Pending |
| Physical power and energy measurements | Pending |

The Python mock tests validate host-side protocol behavior and do not replace cryptographic RTL verification or physical GPIO testing.

Release-specific simulation transcripts should be retained separately as verification evidence.

## 19. Related Documentation

- [RTL Architecture](../rtl/README.md)
- [Simulation and Verification](../simulation/README.md)
- [FPGA Constraints](../constraints/README.md)
- [Raspberry Pi Software](../software/README.md)
- [Automated Build Scripts](../scripts/README.md)
- [Implementation Comparison](../docs/implementation_comparison.md)
- [Bitstream Documentation](../bitstreams/README.md)
- [Project Overview](../README.md)

## 20. Summary

Both the encryption and extended decryption implementations have successfully completed the Vivado FPGA build flow and satisfy the specified 100 MHz timing constraints.

The Extended Decryption architecture supports multi-block authenticated decryption using a single reusable ASCON core and a two-pass processing mechanism.

Compared with Basic decryption, the observed implementation requires approximately 4.30% more LUT resources, 0.082% more flip-flops, and no additional Block RAM.

The results demonstrate the hardware feasibility of the proposed architecture under the Trusted Replay assumption.

Physical hardware validation, external interface verification, and execution-time measurements remain necessary before the implementation can be considered fully validated.

### Note on Reported Slice Availability

Vivado 2024.1 reports 8,150 available slices, whereas the XC7A35T device organization corresponds to 5,200 physical slices.

The reason for this discrepancy has not been established. The original reports are preserved without modification.

Architectural comparisons are based on absolute occupied slice counts. Reported slice utilization percentages should not be interpreted as independently verified physical device utilization.