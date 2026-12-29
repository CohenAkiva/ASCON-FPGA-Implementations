# ASCON FPGA Implementations — Comparative Engineering Analysis

**Historical comparison:** These measurements are from the performed Basys3 builds. Extended encryption is now reused from Basic; its independently generated historical results remain accessible at the immutable commit linked below. This document preserves the historical Basys3 comparison; the completed Altera Extended measurements are maintained separately in [the current implementation reports](../reports/README.md).

**Scope:** The numerical comparisons below are historical Xilinx Basys3 results. They must not be interpreted as Altera Extended measurements.

## 1. Introduction

This document presents a comparative engineering analysis of three ASCON FPGA implementation variants developed as part of the ASCON FPGA final project:

- Basic Implementation
- Performance Implementation
- Extended Decryption Implementation

The historical comparison included separately generated encryption and authenticated-decryption results for each variant. In the current decryption-only Extended branches, encryption is reused from Basic rather than duplicated.

The objective of this analysis is to evaluate the architectural capabilities, hardware resource requirements, timing characteristics, estimated power consumption, and engineering trade-offs of the different implementations.

The comparison establishes a reference for future architectural improvements and implementation on additional FPGA platforms.

## 2. Research Objectives

The implementation variants address three principal engineering questions:

1. What hardware resources are required for a basic ASCON authenticated-encryption and decryption implementation?
2. What additional hardware resources are required to integrate performance measurement capabilities?
3. Can multi-block authenticated decryption be supported without introducing FPGA memory requirements proportional to the message length?

## 3. Implementation Variants

### 3.1 Basic Implementation

The Basic implementation establishes the functional hardware reference architecture.

Its main characteristics are:

- Independent encryption and decryption implementations.
- Shared ASCON package, round, and permutation modules.
- Iterative permutation architecture.
- A single ASCON processing core per implementation.
- Raspberry Pi GPIO communication through the Basys3 PMOD interfaces.
- Two-stage synchronization of external control strobes.
- No dedicated performance measurement counters.
- Single-block ciphertext limitation in the decryption wrapper.

The Basic implementation serves as the reference for hardware resource comparisons.

### 3.2 Performance Implementation

The Performance implementation extends the Basic architecture with hardware-based performance measurement capabilities.

The main objectives are:

- Measurement of processing latency in FPGA clock cycles.
- Improved visibility into hardware execution behavior.
- Separation of FPGA processing measurements from host-side communication delays.
- Preservation of the underlying cryptographic architecture.

The Performance implementation retains the single-block decryption wrapper limitation.

### 3.3 Extended Decryption Implementation

The Extended Decryption implementation introduces a two-pass authenticated-decryption architecture.

The main objectives are:

- Removal of the fixed single-block ciphertext limitation.
- Support for multi-block ciphertext processing.
- Suppression of plaintext output during authentication.
- Reuse of a single ASCON decryption core.
- Avoidance of complete-message storage inside the FPGA.
- Preservation of the existing encryption implementation.

The Extended Decryption branch does not include the dedicated performance monitoring hardware introduced in the Performance branch.

## 4. Common Hardware Architecture

All three implementation variants share the following architectural principles:

| Component | Description |
|---|---|
| ASCON state | 320 bits |
| State organization | Five 64-bit words |
| Processing block | 128 bits |
| Round architecture | Combinational round logic |
| Permutation architecture | Iterative round execution |
| Initialization and finalization | 12-round permutation |
| Intermediate processing | 8-round permutation |
| External data interface | 8-bit GPIO data buses |
| External address interface | 6-bit address bus |
| Control interface | Read and write strobes |
| Clock synchronization | Two-stage control-strobe synchronizers |

Encryption and decryption are synthesized and implemented independently.

## 5. Experimental Environment

| Parameter | Configuration |
|---|---|
| FPGA board | Digilent Basys3 |
| FPGA family | Xilinx Artix-7 |
| FPGA part | xc7a35tcpg236-1 |
| Development tool | AMD Vivado 2024.1 |
| HDL | VHDL-2008 |
| Target clock frequency | 100 MHz |
| Target clock period | 10 ns |
| External host | Raspberry Pi 5 |
| Hardware communication | GPIO / PMOD |
| Comparison stage | Post-route implementation |

The principal implementation conditions are consistent across the six builds.

Complete equivalence of all implementation strategies, optimization settings, and placement conditions has not been independently established.

The comparison therefore describes the observed implementation results rather than a controlled statistical experiment across multiple implementation runs.

## 6. Source Builds

| Variant | Operation | Build ID |
|---|---|---|
| Basic | Encryption | 20261124_163808 |
| Basic | Decryption | 20261124_165115 |
| Performance | Encryption | 20261129_144449 |
| Performance | Decryption | 20261129_145935 |
| Extended | Encryption | 20261201_195154 |
| Extended | Decryption | 20261201_201201 |

The original Vivado reports are retained in the corresponding repository branches.

## 7. Available FPGA Resources

| Resource | Available |
|---|---:|
| Slice LUTs | 20,800 |
| Slice Registers | 41,600 |
| Slices | 8,150 |
| Block RAM Tiles | 50 |
| DSP Blocks | 90 |
| Bonded I/O | 106 |

Final resource comparisons are based on post-implementation utilization rather than logical primitive counts reported during synthesis.

## 8. Encryption Resource Comparison

| Resource | Basic | Performance | Extended |
|---|---:|---:|---:|
| Slice LUTs | 1,899 | 1,956 | 1,899 |
| Flip-flops | 2,425 | 2,521 | 2,425 |
| Occupied Slices | 667 | 686 | 667 |
| Block RAM | 0 | 0 | 0 |
| DSP Blocks | 0 | 0 | 0 |

### 8.1 Device Utilization

| Resource | Basic | Performance | Extended |
|---|---:|---:|---:|
| LUT utilization | 9.13% | 9.40% | 9.13% |
| Register utilization | 5.83% | 6.06% | 5.83% |
| Slice utilization | 8.18% | 8.42% | 8.18% |

### 8.2 Performance Monitoring Overhead

| Resource | Absolute Increase | Relative Increase |
|---|---:|---:|
| Slice LUTs | 57 | 3.00% |
| Flip-flops | 96 | 3.96% |
| Occupied Slices | 19 | 2.85% |

The Performance encryption implementation introduces a relatively small hardware overhead compared with the Basic reference.

### 8.3 Extended Encryption Reproducibility

The Extended encryption implementation reproduces the Basic encryption resource utilization exactly for the reported LUT, register, and slice metrics.

The encryption RTL and corresponding constraints remain unchanged relative to Basic.

This agreement provides evidence of implementation reproducibility, but does not establish binary equivalence between the generated bitstreams.

## 9. Decryption Resource Comparison

| Resource | Basic | Performance | Extended |
|---|---:|---:|---:|
| Slice LUTs | 2,069 | 2,132 | 2,158 |
| Flip-flops | 2,444 | 2,540 | 2,446 |
| Occupied Slices | 684 | 733 | 716 |
| Block RAM | 0 | 0 | 0 |
| DSP Blocks | 0 | 0 | 0 |

### 9.1 Device Utilization

| Resource | Basic | Performance | Extended |
|---|---:|---:|---:|
| LUT utilization | 9.95% | 10.25% | 10.38% |
| Register utilization | 5.88% | 6.11% | 5.88% |
| Slice utilization | 8.39% | 8.99% | 8.79% |

### 9.2 Performance Monitoring Overhead

| Resource | Absolute Increase | Relative Increase |
|---|---:|---:|
| Slice LUTs | 63 | 3.04% |
| Flip-flops | 96 | 3.93% |
| Occupied Slices | 49 | 7.16% |

The identical increase of 96 flip-flops in the encryption and decryption implementations is consistent with the integration of performance measurement registers.

The reported differences represent net utilization changes between complete implemented designs.

### 9.3 Extended Decryption Overhead

| Resource | Absolute Increase | Relative Increase |
|---|---:|---:|
| Slice LUTs | 89 | 4.30% |
| Flip-flops | 2 | 0.082% |
| Occupied Slices | 32 | 4.68% |
| Block RAM | 0 | No increase |
| DSP Blocks | 0 | No increase |

The Extended Decryption implementation removes the fixed single-block ciphertext limitation while maintaining a hardware resource footprint close to the Basic implementation.

The additional hardware cost is primarily reflected in LUT utilization rather than register or memory utilization.

These differences describe the complete implemented architectures and should not be interpreted as isolated resource counts of the two-pass control logic.

## 10. Timing Analysis

### 10.1 Encryption Timing

| Metric | Basic | Performance | Extended |
|---|---:|---:|---:|
| Clock period | 10 ns | 10 ns | 10 ns |
| WNS | 2.052 ns | 2.533 ns | 2.052 ns |
| TNS | 0 ns | 0 ns | 0 ns |
| WHS | 0.021 ns | 0.009 ns | 0.021 ns |
| THS | 0 ns | 0 ns | 0 ns |
| Timing constraints | Met | Met | Met |

### 10.2 Decryption Timing

| Metric | Basic | Performance | Extended |
|---|---:|---:|---:|
| Clock period | 10 ns | 10 ns | 10 ns |
| WNS | 2.868 ns | 2.543 ns | 2.595 ns |
| TNS | 0 ns | 0 ns | 0 ns |
| WHS | 0.034 ns | 0.011 ns | 0.026 ns |
| THS | 0 ns | 0 ns | 0 ns |
| Timing constraints | Met | Met | Met |

All six implementations satisfy the user-specified timing constraints at 100 MHz.

The observed timing differences are influenced by logic optimization, placement, routing, fan-out, and physical resource packing.

A higher timing slack in one implementation does not necessarily indicate a fundamentally faster cryptographic architecture.

## 11. Estimated Maximum Clock Frequency

An approximate maximum clock frequency can be derived from the post-route setup slack:

```text
Estimated minimum period = Target clock period - WNS

Estimated Fmax [MHz] = 1000 / Estimated minimum period [ns]
```

| Variant | Encryption | Decryption |
|---|---:|---:|
| Basic | 125.82 MHz | 140.21 MHz |
| Performance | 133.92 MHz | 134.10 MHz |
| Extended | 125.82 MHz | 135.04 MHz |

The Extended Decryption implementation has an estimated maximum frequency approximately 3.7% lower than the Basic decryption implementation.

Nevertheless, both satisfy the intended 100 MHz operating frequency.

These values are analytical estimates and not independently verified maximum operating frequencies.

## 12. Estimated Power Consumption

### 12.1 Encryption

| Power Component | Basic | Performance | Extended |
|---|---:|---:|---:|
| Static power | 72 mW | 72 mW | 72 mW |
| Dynamic power | 40 mW | 40 mW | 40 mW |
| Total on-chip power | 112 mW | 112 mW | 112 mW |

### 12.2 Decryption

| Power Component | Basic | Performance | Extended |
|---|---:|---:|---:|
| Static power | 72 mW | 72 mW | 72 mW |
| Dynamic power | 48 mW | 48 mW | 48 mW |
| Total on-chip power | 119 mW | 120 mW | 120 mW |

Minor differences between the displayed component sums and total power values result from report rounding.

All reported power estimates have a low confidence level.

The results do not establish statistically significant differences in actual physical power consumption.

## 13. Power Versus Energy

Power and energy represent different engineering metrics.

Power describes the rate of energy consumption, whereas energy describes the total consumption over an execution interval.

```text
Energy = Integral of power over execution time
```

For approximately constant average power:

```text
Energy ≈ Average power × Execution time
```

Although the Extended Decryption implementation has an estimated power consumption close to the Basic implementation, successful decryption requires two processing passes.

Consequently, energy consumption per successfully decrypted message may increase.

Actual energy measurements require workload-specific execution times and physical power measurements.

## 14. Functional Capability Comparison

| Capability | Basic | Performance | Extended |
|---|---|---|---|
| ASCON encryption | Yes | Yes | Yes |
| Authenticated decryption | Yes | Yes | Yes |
| Processing block size | 128 bits | 128 bits | 128 bits |
| Single decryption core | Yes | Yes | Yes |
| Multi-block ciphertext decryption | No | No | Yes |
| Fixed ciphertext length limit in wrapper | 16 bytes | 16 bytes | None |
| Decryption processing passes | 1 | 1 | 2 |
| Dedicated performance counters | No | Yes | No |
| Complete-message buffering | No | No | No |
| Trusted Replay required | No | No | Yes |
| Timing constraints at 100 MHz | Met | Met | Met |

The absence of a fixed ciphertext length limit refers to the Extended wrapper architecture. Practical message lengths remain subject to host resources, protocol operation, and applicable algorithm limits.

## 15. Two-Pass Authenticated-Decryption Architecture

### 15.1 Verification Pass

The complete authenticated transaction is processed using the ASCON decryption core.

Plaintext output remains suppressed while the associated data and ciphertext are processed.

The received authentication tag is checked before the release pass is permitted.

### 15.2 Release Pass

Following successful authentication, the host replays the same transaction.

The same ASCON decryption core is initialized again and processes the associated data and ciphertext.

Plaintext is released block by block.

Authentication is checked again at the end of the release pass.

### 15.3 Hardware Memory Requirements

The architecture avoids storing the complete ciphertext or plaintext message inside the FPGA.

Instead, the implementation retains the internal ASCON state, block-level registers, transaction metadata, and control state.

The FPGA message-storage requirement therefore does not grow proportionally with the total message length.

The host remains responsible for retaining or reliably reproducing the transaction for replay.

## 16. Security Assumptions and Limitations

The Extended Decryption architecture relies on a Trusted Replay assumption.

The following information must remain consistent between the verification and release passes:

- Secret key.
- Nonce.
- Associated data.
- Ciphertext.
- Authentication tag.
- Block ordering.
- Block lengths.
- Transaction metadata.

The FPGA wrapper does not independently guarantee that the replayed transaction is identical to the previously authenticated transaction.

A malicious or modified replay may cause plaintext to be released before the second authentication check fails.

A final authentication failure cannot retract previously released plaintext.

Consequently, the architecture must not be presented as providing unrestricted authenticated plaintext release against an untrusted host.

The security model requires a trusted replay source and reliable transaction handling.

## 17. Architectural Trade-offs

| Engineering Aspect | Basic | Performance | Extended |
|---|---|---|---|
| Hardware simplicity | Reference | Additional measurement logic | Additional replay control |
| Hardware overhead | Reference | Small | Small |
| Performance visibility | Limited | Dedicated counters | Limited |
| Decryption flexibility | Single block | Single block | Multi-block |
| Successful decryption passes | One | One | Two |
| FPGA message-storage scaling | Bounded by supported block | Bounded by supported block | Independent of message length |
| Host responsibilities | Transaction control | Control and measurement | Control and trusted replay |

The three implementations address different engineering objectives.

The Performance implementation prioritizes execution observability, whereas the Extended Decryption implementation prioritizes message-length flexibility and bounded FPGA storage.

## 18. Processing Latency and Throughput

The Performance branch provides hardware-based cycle measurements.

The Extended Decryption branch processes successful authenticated-decryption transactions twice.

Its end-to-end execution time includes:

- Initialization.
- Associated data processing.
- Ciphertext processing.
- Authentication.
- Transaction replay.
- Plaintext readback.
- GPIO communication and host software overhead.

Two processing passes do not necessarily imply an exact doubling of total execution time, because initialization, communication, authentication, and output handling contribute differently to the overall latency.

A quantitative throughput comparison requires equivalent workloads and consistent measurement boundaries.

No measured Extended Decryption throughput or execution-time results are claimed in this document.

## 19. Verification and Timing Limitations

The six implementations have completed the Vivado implementation flow and satisfy the reported user-specified timing constraints.

However, internal timing closure does not establish complete verification of the external GPIO interface.

The asynchronous interface relies on synchronized control strobes and stable bundled address and data signals.

Additional verification is required for:

- External interface timing.
- Clock domain crossing behavior.
- Physical Raspberry Pi communication.
- Extended Decryption hardware operation.
- Workload-specific power and energy consumption.
- Measured processing latency and throughput.

The Extended Decryption simulation results reported by the project author and the host-side Python mock tests support functional development but do not replace physical hardware validation.

## 20. Principal Engineering Findings

### Finding 1 — Encryption Reproducibility

The Basic and Extended encryption implementations produce identical reported resource utilization, timing slack, and estimated power results.

### Finding 2 — Low-Cost Performance Monitoring

The Performance implementation introduces approximately 3% additional LUT utilization and approximately 4% additional register utilization relative to Basic.

### Finding 3 — Low-Cost Extended Decryption

The Extended Decryption implementation increases LUT utilization by approximately 4.30% and register utilization by approximately 0.082% relative to Basic decryption.

### Finding 4 — Bounded FPGA Storage

Multi-block decryption is achieved without introducing Block RAM or complete-message storage inside the FPGA.

### Finding 5 — Timing Feasibility

All six implementations satisfy the specified 100 MHz timing constraints.

### Finding 6 — Architectural Trade-off

The principal cost of Extended Decryption is additional processing and communication time, together with the Trusted Replay security assumption, rather than substantial additional hardware area.

## 21. Future Research Directions

Potential extensions of the project include:

1. Integration of performance monitoring into the Extended Decryption architecture.
2. Measurement of execution latency and throughput for different message lengths.
3. Comparison of FPGA processing time and host communication overhead.
4. Physical power and energy measurements.
5. Investigation of replay-integrity enforcement mechanisms.
6. Comparison of single-core and dual-core architectures.
7. Optimization of critical paths and high-fan-out control signals.
8. Evaluation of alternative permutation architectures.
9. Implementation on FPGA platforms from additional manufacturers.
10. Cross-platform comparison of area, timing, power, and performance.

Future comparisons should retain equivalent workloads, clearly defined measurement boundaries, and traceable implementation configurations.

## 22. Source Reports

The comparison is based on the original Vivado reports and build metadata.

### Basic

- [Encryption Reports](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/tree/basic/reports/encryption/20261124_163808)
- [Decryption Reports](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/tree/basic/reports/decryption/20261124_165115)

### Performance

- [Encryption Reports](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/tree/performance/reports/encryption/20261129_144449)
- [Decryption Reports](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/tree/performance/reports/decryption/20261129_145935)

### Extended Decryption

- [Historical Extended encryption reports](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/tree/aa100275eaf79c1341068565ded2e8314ff31991/reports/encryption/20261201_195154)
- [Historical Extended decryption reports](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/tree/aa100275eaf79c1341068565ded2e8314ff31991/reports/decryption/20261201_201201)
- [Historical Extended implementation report summary](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/tree/aa100275eaf79c1341068565ded2e8314ff31991/reports/README.md)

The principal quantitative sources are:

- `build_info.txt`
- `impl_utilization.rpt`
- `impl_timing_summary.rpt`
- `impl_power.rpt`

## 23. Conclusion

The three implementation variants demonstrate a progression from a functional ASCON hardware reference architecture toward improved performance observability and extended authenticated-decryption capabilities.

The Performance implementation provides dedicated execution measurement functionality with a relatively small hardware resource overhead.

The Extended Decryption implementation removes the fixed single-block ciphertext limitation through a two-pass architecture that reuses a single ASCON core.

Compared with Basic decryption, the Extended implementation requires approximately 4.30% more LUT resources, almost no additional flip-flops, and no additional Block RAM.

All six implementations satisfy the specified 100 MHz timing constraints on the Artix-7 FPGA.

The results establish the implementation feasibility of the proposed architectures and provide a quantitative foundation for future performance measurements, security improvements, and cross-platform FPGA research.

Physical validation is complete: all 4,290 applicable two-pass decryption tests passed across resumed runs. See the [hardware verification archive](../reports/README.md). Direct cycle-level two-pass measurements and activity-matched physical power are outside the completed experiment.

### Note on Reported Slice Availability

Vivado 2024.1 reports 8,150 available slices, whereas the XC7A35T device organization corresponds to 5,200 physical slices.

The reason for this discrepancy has not been established. The original reports are preserved without modification.

Architectural comparisons are based on absolute occupied slice counts. Reported slice utilization percentages should not be interpreted as independently verified physical device utilization.
