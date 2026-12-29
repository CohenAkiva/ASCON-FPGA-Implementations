# ASCON FPGA Implementations — Comparative Engineering Analysis

## 1. Introduction

This document presents a project-wide comparative engineering analysis of the three current ASCON FPGA implementation variants:

- Basic Implementation.
- Performance Implementation.
- Extended Decryption Implementation.

Each variant contains independent encryption and authenticated-decryption implementations, resulting in six evaluated FPGA builds.

The objective is to investigate the relationships between architectural functionality, hardware resource utilization, timing characteristics, processing performance, estimated power consumption, and security assumptions.

The analysis establishes a quantitative reference for future architectural optimization and cross-platform FPGA research.

---

## 2. Research Questions

The comparative investigation addresses the following engineering questions:

1. What hardware resources are required to implement the reference ASCON encryption and decryption architectures?
2. What additional hardware resources are required to integrate performance measurement instrumentation?
3. Can multi-block authenticated decryption be supported without FPGA storage requirements proportional to message length?
4. How do encryption and decryption differ in hardware resource requirements and timing characteristics?
5. What trade-offs arise between hardware area, processing performance, functional flexibility, and security?
6. How reproducible are the implementation results when the underlying RTL and constraints remain unchanged?

---

## 3. Experimental Methodology

The Basic implementation serves as the reference architecture.

The Performance implementation introduces measurement instrumentation.

The Extended Decryption implementation introduces multi-block authenticated-decryption control without retaining the Performance variant's dedicated measurement counters.

The experimental relationships can be represented as follows:

    Basic Reference Architecture
                 |
                 +-------------------------+
                 |                         |
                 v                         v
       Performance Variant       Extended Decryption
                 |                         |
       Measurement Overhead       Two-Pass Processing
                 |                         |
                 v                         v
       Resource Comparison        Resource Comparison
       Timing Comparison          Timing Comparison
       Performance Visibility     Message-Length Flexibility

The Performance and Extended Decryption implementations are separate architectural extensions of the Basic reference.

They should not be interpreted as successive cumulative versions containing all previously introduced features.

---

## 4. Common Experimental Environment

| Parameter | Configuration |
|---|---|
| FPGA board | Digilent Basys 3 |
| FPGA family | Xilinx Artix-7 |
| FPGA device | XC7A35T |
| Vivado part identifier | xc7a35tcpg236-1 |
| Hardware description language | VHDL-2008 |
| Implementation tool | AMD Vivado 2024.1 |
| Target clock frequency | 100 MHz |
| Target clock period | 10 ns |
| External controller | Raspberry Pi 5 |
| Communication interface | GPIO through PMOD |
| Comparison stage | Post-route implementation |

The principal implementation conditions are consistent across the six builds.

Complete equivalence of all optimization settings, implementation strategies, and placement conditions has not been independently established.

The results represent observed implementation outcomes rather than a statistical experiment across multiple placement and routing runs.

---

## 5. Experimental Source Builds

| Variant | Operation | Build ID |
|---|---|---|
| Basic | Encryption | 20261124_163808 |
| Basic | Decryption | 20261124_165115 |
| Performance | Encryption | 20261129_144449 |
| Performance | Decryption | 20261129_145935 |
| Extended | Encryption | 20261201_195154 |
| Extended | Decryption | 20261201_201201 |

The corresponding implementation configurations are preserved under the following Git tags:

| Variant | Version Tag |
|---|---|
| Basic | `basys3-basic-v1.1` |
| Performance | `basys3-performance-v1.0` |
| Extended Decryption | `basys3-extended-decryption-v1.0` |

The archived build metadata identifies the source revision associated with each implementation run.

The version tags preserve the implementation source trees, documentation, and experimental artifacts.

---

## 6. Functional Capability Comparison

| Capability | Basic | Performance | Extended |
|---|---|---|---|
| Authenticated encryption | Yes | Yes | Yes |
| Authenticated decryption | Yes | Yes | Yes |
| Multi-block encryption | Yes | Yes | Yes |
| Multi-block associated data | Yes | Yes | Yes |
| Multi-block ciphertext decryption | No | No | Yes |
| Processing block width | 128 bits | 128 bits | 128 bits |
| Decryption wrapper ciphertext limit | 16 bytes | 16 bytes | No fixed wrapper limit |
| Successful decryption passes | 1 | 1 | 2 |
| Dedicated performance counters | No | Yes | No |
| External cycle-count access | No | Yes | No |
| Full-message FPGA buffering | No | No | No |
| Trusted Replay required | No | No | Yes |
| Target clock frequency | 100 MHz | 100 MHz | 100 MHz |

The absence of a fixed ciphertext transaction limit in the Extended wrapper does not imply unlimited practical message length.

Supported transaction lengths remain subject to host resources, communication protocol behavior, and applicable cryptographic algorithm limits.

---

## 7. FPGA Resource Metrics

The following resource categories are used for the comparative analysis.

| Resource | Engineering Interpretation |
|---|---|
| Slice LUTs | Combinational logic and Boolean function implementation |
| Flip-flops | Sequential state, data registers, and control registers |
| Occupied slices | Physical packing of FPGA logic resources |
| Block RAM | Dedicated internal memory resources |
| DSP blocks | Dedicated arithmetic processing resources |
| Bonded I/O | External signal connectivity |

The primary comparisons use final post-route utilization rather than logical primitive counts reported during synthesis.

### 7.1 Device Resources

| Resource | Available |
|---|---:|
| Slice LUTs | 20,800 |
| Slice registers | 41,600 |
| Block RAM tiles | 50 |
| DSP blocks | 90 |
| Bonded I/O | 106 |

### 7.2 Reported Slice Availability Discrepancy

Vivado 2024.1 reports 8,150 available slices in the archived utilization reports.

However, the XC7A35T device organization corresponds to 5,200 physical slices.

The reason for this discrepancy has not been established.

The original reports are retained without modification.

Absolute occupied slice counts are therefore used throughout this comparison rather than independently unverified slice utilization percentages.

---

## 8. Complete Resource Comparison

### 8.1 Encryption

| Resource | Basic | Performance | Extended |
|---|---:|---:|---:|
| Slice LUTs | 1,899 | 1,956 | 1,899 |
| Flip-flops | 2,425 | 2,521 | 2,425 |
| Occupied slices | 667 | 686 | 667 |
| Block RAM | 0 | 0 | 0 |
| DSP blocks | 0 | 0 | 0 |

### 8.2 Decryption

| Resource | Basic | Performance | Extended |
|---|---:|---:|---:|
| Slice LUTs | 2,069 | 2,132 | 2,158 |
| Flip-flops | 2,444 | 2,540 | 2,446 |
| Occupied slices | 684 | 733 | 716 |
| Block RAM | 0 | 0 | 0 |
| DSP blocks | 0 | 0 | 0 |

### 8.3 Device Utilization

| Implementation | Operation | LUT Utilization | Register Utilization |
|---|---|---:|---:|
| Basic | Encryption | 9.13% | 5.83% |
| Basic | Decryption | 9.95% | 5.88% |
| Performance | Encryption | 9.40% | 6.06% |
| Performance | Decryption | 10.25% | 6.11% |
| Extended | Encryption | 9.13% | 5.83% |
| Extended | Decryption | 10.38% | 5.88% |

All six implementations occupy a relatively small portion of the available LUT and register resources.

This provides a potential resource budget for future architectural extensions.

However, available resource capacity alone does not guarantee successful implementation of additional hardware, because timing, routing, control sets, and physical packing must also be considered.

---

## 9. Performance Instrumentation Overhead

The Performance implementation is compared with the Basic reference to evaluate the hardware cost of measurement instrumentation.

Relative resource overhead is calculated as:

    Relative overhead [%] =
        (Modified utilization - Reference utilization)
        / Reference utilization × 100

### 9.1 Encryption Overhead

| Resource | Basic | Performance | Increase | Relative Increase |
|---|---:|---:|---:|---:|
| LUTs | 1,899 | 1,956 | 57 | 3.00% |
| Flip-flops | 2,425 | 2,521 | 96 | 3.96% |
| Occupied slices | 667 | 686 | 19 | 2.85% |

### 9.2 Decryption Overhead

| Resource | Basic | Performance | Increase | Relative Increase |
|---|---:|---:|---:|---:|
| LUTs | 2,069 | 2,132 | 63 | 3.04% |
| Flip-flops | 2,444 | 2,540 | 96 | 3.93% |
| Occupied slices | 684 | 733 | 49 | 7.16% |

### 9.3 Engineering Interpretation

The Performance implementation introduces approximately:

- 3% additional LUT utilization.
- 4% additional flip-flop utilization.

The identical increase of 96 flip-flops in both encryption and decryption is consistent with the introduction of performance measurement registers.

The increase represents the net utilization difference between complete implemented designs.

It should not be interpreted as an independently isolated count of every instrumentation register.

The decryption implementation exhibits a greater increase in occupied slices than encryption despite similar LUT and register overhead.

This demonstrates that occupied slice utilization depends not only on the total number of logical resources but also on their physical packing, connectivity, and control requirements.

The current results support the feasibility of integrating dedicated processing measurement capabilities with relatively small hardware overhead.

---

## 10. Extended Decryption Overhead

The Extended Decryption implementation is compared with Basic decryption to evaluate the hardware cost of supporting multi-block ciphertext transactions.

| Resource | Basic | Extended | Increase | Relative Increase |
|---|---:|---:|---:|---:|
| LUTs | 2,069 | 2,158 | 89 | 4.30% |
| Flip-flops | 2,444 | 2,446 | 2 | 0.082% |
| Occupied slices | 684 | 716 | 32 | 4.68% |
| Block RAM | 0 | 0 | 0 | No increase |
| DSP blocks | 0 | 0 | 0 | No increase |

### 10.1 Engineering Interpretation

The Extended Decryption architecture removes the fixed 16-byte ciphertext transaction limitation while maintaining a hardware footprint close to the Basic reference.

The additional hardware cost is primarily reflected in combinational logic utilization.

The net increase of only two flip-flops indicates that the final implemented register utilization remains almost unchanged.

This does not mean that the two-pass control mechanism contains only two additional registers.

The observed difference includes synthesis optimization, register reuse, removed logic, and changes in the complete wrapper implementation.

The absence of additional Block RAM supports the architectural objective of avoiding full-message FPGA storage.

### 10.2 Comparison with Performance Decryption

| Resource | Performance | Extended | Extended Minus Performance |
|---|---:|---:|---:|
| LUTs | 2,132 | 2,158 | +26 |
| Flip-flops | 2,540 | 2,446 | -94 |
| Occupied slices | 733 | 716 | -17 |

The Performance and Extended Decryption implementations introduce different types of hardware functionality.

Performance instrumentation introduces measurement registers and associated control logic.

Extended Decryption introduces transaction sequencing, authentication state management, and plaintext-release control.

The resource differences are consistent with these architectural objectives.

However, this comparison does not isolate the hardware cost of individual RTL components.

---

## 11. Encryption Versus Decryption

Encryption and decryption share the same fundamental ASCON round and permutation architecture.

Nevertheless, their complete FPGA implementations exhibit different resource requirements.

### 11.1 Absolute Resource Differences

| Variant | Additional Decryption LUTs | Additional Decryption Flip-flops | Additional Decryption Slices |
|---|---:|---:|---:|
| Basic | 170 | 19 | 17 |
| Performance | 176 | 19 | 47 |
| Extended | 259 | 21 | 49 |

### 11.2 Relative Resource Differences

The encryption implementation within each variant is used as the reference.

| Variant | LUT Increase | Flip-flop Increase | Slice Increase |
|---|---:|---:|---:|
| Basic | 8.95% | 0.78% | 2.55% |
| Performance | 9.00% | 0.75% | 6.85% |
| Extended | 13.64% | 0.87% | 7.35% |

### 11.3 Engineering Interpretation

The evaluated decryption implementations consistently require more LUT resources than their corresponding encryption implementations.

Potential architectural contributors include:

- Authentication tag comparison.
- Ciphertext-dependent state updates.
- Partial-block reconstruction.
- Authentication status management.
- Plaintext-release control.
- Additional wrapper transaction logic.

These factors provide plausible architectural explanations for the observed differences.

The current utilization data does not independently quantify the contribution of each mechanism.

Hierarchical utilization analysis and controlled RTL modifications would be required to isolate their individual hardware costs.

---

## 12. Encryption Reproducibility

The Extended encryption implementation retains the Basic encryption RTL and corresponding constraints.

The archived implementation results are identical for the following reported metrics:

| Metric | Basic Encryption | Extended Encryption |
|---|---:|---:|
| LUTs | 1,899 | 1,899 |
| Flip-flops | 2,425 | 2,425 |
| Occupied slices | 667 | 667 |
| WNS | 2.052 ns | 2.052 ns |
| WHS | 0.021 ns | 0.021 ns |
| Estimated total power | 112 mW | 112 mW |

### 12.1 Bitstream Comparison

A subsequent binary comparison of the Basic and Extended encryption bitstreams was performed during project development.

The complete bitstream files differ because of build header metadata.

However, the extracted FPGA configuration payloads were reported to be byte-for-byte identical.

| Parameter | Result |
|---|---|
| Complete bitstream size | 2,192,115 bytes per file |
| Configuration payload size | 2,192,012 bytes per file |
| Configuration payload length | 17,536,096 bits |
| Configuration payload comparison | Identical |

The reported SHA-256 checksum of the identical configuration payload is:

    fee0f3b3a99c9b02a43b52dae9fadc40b440dc724c18c0da42713524342732a6

This provides stronger evidence of configuration reproducibility than matching utilization and timing reports alone.

The comparison applies to the evaluated Basic and Extended encryption artifacts.

It does not establish that all future builds will produce identical configuration payloads.

Physical hardware operation was verified separately; see the [completed verification summary](verification_summary.md).

---

## 13. Timing Analysis

All six builds were evaluated against a 10 ns clock period corresponding to a target frequency of 100 MHz.

### 13.1 Timing Metrics

| Metric | Description |
|---|---|
| WNS | Worst Negative Slack, representing the worst reported setup slack |
| TNS | Total Negative Slack across failing setup endpoints |
| WHS | Worst Hold Slack |
| THS | Total Hold Slack across failing hold endpoints |

Positive setup and hold slack indicate that the corresponding reported timing requirements are satisfied.

### 13.2 Encryption Timing Results

| Metric | Basic | Performance | Extended |
|---|---:|---:|---:|
| Clock period | 10 ns | 10 ns | 10 ns |
| WNS | 2.052 ns | 2.533 ns | 2.052 ns |
| TNS | 0 ns | 0 ns | 0 ns |
| WHS | 0.021 ns | 0.009 ns | 0.021 ns |
| THS | 0 ns | 0 ns | 0 ns |
| Specified timing constraints | Met | Met | Met |

### 13.3 Decryption Timing Results

| Metric | Basic | Performance | Extended |
|---|---:|---:|---:|
| Clock period | 10 ns | 10 ns | 10 ns |
| WNS | 2.868 ns | 2.543 ns | 2.595 ns |
| TNS | 0 ns | 0 ns | 0 ns |
| WHS | 0.034 ns | 0.011 ns | 0.026 ns |
| THS | 0 ns | 0 ns | 0 ns |
| Specified timing constraints | Met | Met | Met |

### 13.4 Setup Slack Changes Relative to Basic

| Implementation | Encryption WNS Change | Decryption WNS Change |
|---|---:|---:|
| Performance | +0.481 ns | -0.325 ns |
| Extended | 0 ns | -0.273 ns |

Performance encryption exhibits a higher reported setup slack than Basic encryption despite introducing additional hardware.

This does not establish that performance instrumentation intrinsically improves the cryptographic datapath.

Timing results are influenced by:

- Logic optimization.
- Physical placement.
- Signal routing.
- Fan-out.
- Resource packing.
- Critical-path selection.

The results should therefore be interpreted as observed characteristics of the evaluated builds.

---

## 14. Estimated Maximum Clock Frequency

An approximate minimum clock period can be derived from the reported setup slack.

    Estimated minimum period [ns] =
        Target clock period [ns] - WNS [ns]

    Estimated Fmax [MHz] =
        1000 / Estimated minimum period [ns]

| Variant | Encryption | Decryption |
|---|---:|---:|
| Basic | 125.82 MHz | 140.21 MHz |
| Performance | 133.92 MHz | 134.10 MHz |
| Extended | 125.82 MHz | 135.04 MHz |

The Extended Decryption implementation exhibits an estimated maximum clock frequency approximately 3.7% lower than Basic decryption.

Nevertheless, both implementations satisfy the specified 100 MHz timing constraint.

These values are first-order analytical estimates.

They are not independently verified maximum operating frequencies.

A rigorous frequency evaluation would require additional implementation runs with progressively tighter clock constraints, complete timing analysis, and physical hardware testing.

---

## 15. Critical-Path Considerations

FPGA timing depends on both combinational logic delay and physical routing delay.

A design with fewer logic levels does not necessarily exhibit a shorter critical path.

High-fan-out control signals, physical placement, and routing congestion may substantially influence timing performance.

The current implementation results motivate further investigation of:

- Cryptographic state feedback paths.
- Permutation control signals.
- High-fan-out register enables.
- Authentication-related logic.
- Wrapper control paths.
- Routing delay relative to logic delay.

Future optimization should be guided by the actual post-route critical paths rather than by resource counts alone.

---

## 16. Estimated Power Consumption

### 16.1 Encryption

| Power Component | Basic | Performance | Extended |
|---|---:|---:|---:|
| Static power | 72 mW | 72 mW | 72 mW |
| Dynamic power | 40 mW | 40 mW | 40 mW |
| Total on-chip power | 112 mW | 112 mW | 112 mW |

### 16.2 Decryption

| Power Component | Basic | Performance | Extended |
|---|---:|---:|---:|
| Static power | 72 mW | 72 mW | 72 mW |
| Dynamic power | 48 mW | 48 mW | 48 mW |
| Total on-chip power | 119 mW | 120 mW | 120 mW |

Minor differences between displayed component sums and total power values result from report rounding.

All reported power estimates have a low confidence level.

### 16.3 Engineering Interpretation

The current power reports do not establish a meaningful physical power difference between Basic, Performance, and Extended Decryption.

The reported estimates are influenced by assumptions concerning switching activity, clock operation, environmental conditions, and resource utilization.

They do not represent complete development-board power consumption or Raspberry Pi power consumption.

Reliable power comparison requires representative workloads and physical measurements or improved activity-based estimation.

---

## 17. Power Versus Energy

Power describes the rate of energy consumption.

Energy describes the total consumption over an execution interval.

    Energy = Integral of power over execution time

For approximately constant average power:

    Energy ≈ Average power × Execution time

The Extended Decryption architecture requires two processing passes for a successfully authenticated and released transaction.

Consequently, similar instantaneous power estimates do not imply similar energy consumption per transaction.

The additional cryptographic processing and communication may increase total energy consumption.

Future energy comparisons should distinguish:

- FPGA core processing energy.
- FPGA wrapper and interface energy.
- External host energy.
- Idle energy.
- Complete transaction energy.

No measured energy-per-transaction results are currently claimed.

---

## 18. Processing Latency and Throughput

### 18.1 Measurement Definitions

The Performance implementation provides processing-cycle measurements.

At the target clock frequency:

    Clock frequency = 100 MHz

    Clock period = 10 ns

Processing latency is calculated as:

    Latency [ns] = Processing cycles × 10

Effective payload throughput is calculated as:

    Throughput [bit/s] =
        Payload length [bits] / Processing latency [s]

### 18.2 Representative Encryption Results

The following results are derived from the recorded Performance implementation simulation measurements.

| Payload | Associated Data | Wrapper Cycles | Calculated Latency | Effective Throughput |
|---:|---:|---:|---:|---:|
| 1 byte | 0 bytes | 35 | 350 ns | 22.86 Mbit/s |
| 16 bytes | 0 bytes | 47 | 470 ns | 272.34 Mbit/s |
| 16 bytes | 32 bytes | 83 | 830 ns | 154.22 Mbit/s |
| 17 bytes | 0 bytes | 47 | 470 ns | 289.36 Mbit/s |
| 32 bytes | 0 bytes | 59 | 590 ns | 433.90 Mbit/s |
| 32 bytes | 32 bytes | 95 | 950 ns | 269.47 Mbit/s |

These results represent calculated processing performance based on simulation-derived cycle counts.

They exclude external GPIO communication and idle intervals between commands.

### 18.3 Workload Dependency

The results demonstrate that effective payload throughput depends on message length and associated-data length.

For short messages, initialization and finalization overhead represent a substantial portion of the total processing time.

For longer messages, fixed transaction overhead is distributed across more payload bits.

Associated-data processing increases the total processing time without increasing the encrypted payload length.

Therefore, throughput comparisons must specify the complete workload rather than report a single architecture-wide throughput value.

### 18.4 Extended Decryption Performance

Successful Extended Decryption transactions require:

1. Verification-pass initialization.
2. Associated-data processing.
3. Ciphertext processing.
4. Authentication.
5. Release-pass initialization.
6. Replay of associated data and ciphertext.
7. Plaintext readback.
8. Final authentication verification.

The architecture requires additional processing and communication compared with a single-pass transaction.

However, two cryptographic passes do not necessarily imply exactly twice the complete system execution time.

The current Extended Decryption variant does not contain the dedicated Performance measurement counters.

A quantitative latency and throughput comparison remains future experimental work.

---

## 19. FPGA Storage Scalability

The Extended Decryption architecture addresses the relationship between message length and FPGA storage requirements.

A full-message buffering architecture would require plaintext storage proportional to the message length.

For a message containing N bytes, the plaintext storage requirement alone would be approximately:

    Plaintext storage = 8 × N bits

The two-pass architecture instead retains:

- The 320-bit cryptographic state.
- Fixed-size key and nonce registers.
- Fixed-size input and output block registers.
- Authentication information.
- Transaction metadata.
- Control state.

The FPGA storage requirement does not grow proportionally with total message length.

The external controller must retain or reliably reproduce the transaction for the second pass.

### 19.1 Architectural Storage Comparison

| Property | Full-Message Buffering | Two-Pass Trusted Replay |
|---|---|---|
| FPGA plaintext storage | Proportional to message length | Fixed-size block storage |
| Cryptographic passes | One | Two |
| External replay | Not required | Required |
| Host storage responsibility | Application-dependent | Transaction must be reproducible |
| Plaintext release | After authentication | During verified replay |
| Trusted Replay assumption | Not required for release | Required |

This comparison describes architectural principles.

A separate full-message buffering implementation has not yet been developed and experimentally evaluated within the project.

---

## 20. Security Trade-offs

The Extended Decryption architecture relies on a Trusted Replay assumption.

The external controller must replay the same:

- Key.
- Nonce.
- Associated data.
- Ciphertext.
- Authentication tag.
- Block ordering.
- Block lengths.
- Transaction metadata.

The FPGA does not independently enforce complete replay identity.

A modified replay may cause plaintext to be released before the final authentication check fails.

A subsequent authentication failure cannot retract previously released plaintext.

Therefore, the Extended Decryption implementation must not be interpreted as providing unrestricted authenticated plaintext release against an adversarial replay controller.

Its engineering contribution is the investigation of bounded FPGA storage under an explicitly defined trust model.

Future security research should investigate replay-integrity enforcement and alternative authenticated plaintext-release mechanisms.

---

## 21. Comparative Engineering Summary

| Engineering Aspect | Basic | Performance | Extended |
|---|---|---|---|
| Primary objective | Functional reference | Measurement visibility | Decryption scalability |
| Hardware complexity | Reference | Additional counters | Additional transaction control |
| LUT overhead | Reference | Approximately 3% | 4.30% for decryption |
| Register overhead | Reference | Approximately 4% | 0.082% for decryption |
| Dedicated FPGA memory | None | None | None |
| Performance observability | Limited | Dedicated instrumentation | Limited |
| Multi-block decryption | No | No | Yes |
| Successful decryption passes | One | One | Two |
| Trusted Replay required | No | No | Yes |
| Specified 100 MHz timing constraints | Met | Met | Met |

The three implementations address different engineering objectives.

No single implementation is universally preferable.

The Basic implementation is suitable as a functional and architectural reference.

The Performance implementation provides improved execution observability.

The Extended Decryption implementation provides greater message-length flexibility under the documented Trusted Replay assumption.

---

## 22. Principal Research Findings

### Finding 1 — Modular Architecture

The common ASCON round and permutation architecture supports multiple implementation variants.

This enables architectural extensions without requiring a complete redesign of the underlying cryptographic processing engine.

### Finding 2 — Low-Cost Performance Instrumentation

The Performance implementation introduces approximately 3% additional LUT utilization and approximately 4% additional flip-flop utilization.

The results demonstrate that processing-cycle measurement capabilities can be integrated with relatively small net hardware overhead.

### Finding 3 — Low-Cost Extended Decryption

The Extended Decryption implementation introduces 89 additional LUTs and a net increase of two flip-flops relative to Basic decryption.

The architecture removes the fixed single-block ciphertext limitation without introducing additional Block RAM.

### Finding 4 — Bounded FPGA Storage

The two-pass protocol avoids full-message plaintext buffering inside the FPGA.

Its primary architectural trade-off is additional processing and communication together with the Trusted Replay security assumption.

### Finding 5 — Encryption Reproducibility

The Basic and Extended encryption implementations exhibit identical reported resource utilization, timing, and estimated power.

The subsequent configuration-payload comparison provides additional evidence of implementation reproducibility.

### Finding 6 — Timing Feasibility

All six evaluated implementations satisfy the reported user-specified 100 MHz timing constraints.

This establishes implementation feasibility under the evaluated constraints but does not constitute complete external-interface timing sign-off.

### Finding 7 — Workload-Dependent Performance

Effective payload throughput depends on payload length, associated-data length, initialization overhead, finalization overhead, and measurement boundaries.

A single throughput value is insufficient to characterize complete authenticated-encryption performance.

---

## 23. Experimental Limitations

The current comparison has the following limitations:

- The results represent individual implementation runs rather than statistical distributions across multiple runs.
- Complete equivalence of all placement and optimization settings has not been independently established.
- External GPIO timing constraints remain incomplete.
- Two-stage control synchronization does not independently establish complete multi-bit interface correctness.
- Maximum clock frequencies are analytical estimates.
- Power values are low-confidence implementation-tool estimates.
- Performance measurements are simulation-derived rather than physical end-to-end measurements.
- Extended Decryption passed all 4,290 applicable hardware tests on each board (DE10-Lite across resumed runs).
- Extended Decryption latency and throughput have not yet been quantitatively compared with the other variants.
- The reported available slice count discrepancy remains unresolved.
- The two-pass architecture relies on Trusted Replay.
- DE10-Lite comparison is complete in the Altera branches; further vendors are optional.

These limitations define the scope within which the current experimental findings should be interpreted.

---

## 24. Future Comparative Experiments

### Experiment A — Instrumented Extended Decryption

Integrate the Performance measurement architecture into the Extended Decryption implementation.

Evaluate:

- Additional LUT and register utilization.
- Verification-pass latency.
- Release-pass latency.
- Total cryptographic processing cycles.
- Communication overhead.

### Experiment B — Message-Length Scaling

Evaluate multiple associated-data and payload lengths using equivalent workloads.

Record:

- Processing cycles.
- Transaction latency.
- Effective payload throughput.
- Host communication time.
- Authentication overhead.
- Memory requirements.

### Experiment C — Shared Versus Separate Engines

Implement and compare:

- Independent encryption and decryption builds.
- A combined design with separate encryption and decryption engines.
- A unified design with shared cryptographic hardware.

Evaluate resource utilization, processing concurrency, timing, control complexity, and energy efficiency.

### Experiment D — Maximum Frequency Evaluation

Repeat FPGA implementation with progressively tighter clock constraints.

Evaluate achievable timing closure and the relationship between architectural modifications and physical implementation results.

### Experiment E — Physical Power and Energy

Measure representative hardware workloads and calculate energy per transaction and energy per payload bit.

### Experiment F — Cross-Platform Comparison

Port the common cryptographic architecture to additional FPGA families.

Compare:

- Native logic resource utilization.
- Register utilization.
- Memory requirements.
- Clock frequency.
- Processing latency.
- Throughput.
- Power and energy.
- Toolchain-specific implementation behavior.

Cross-platform resource counts must be interpreted according to the architecture of each FPGA family.

---

## 25. Experimental Source Reports

The principal quantitative sources are the archived Vivado implementation reports and build metadata.

### Basic Implementation

- [Encryption Reports](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/tree/basys3-basic-v1.1/reports/encryption/20261124_163808)
- [Decryption Reports](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/tree/basys3-basic-v1.1/reports/decryption/20261124_165115)

### Performance Implementation

- [Encryption Reports](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/tree/basys3-performance-v1.0/reports/encryption/20261129_144449)
- [Decryption Reports](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/tree/basys3-performance-v1.0/reports/decryption/20261129_145935)
- [Performance Measurement Documentation](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/tree/basys3-performance-v1.0)

### Extended Decryption Implementation

- [Encryption Reports](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/tree/basys3-extended-decryption-v1.0/reports/encryption/20261201_195154)
- [Decryption Reports](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/tree/basys3-extended-decryption-v1.0/reports/decryption/20261201_201201)
- [Original Comparative Analysis](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/blob/basys3-extended-decryption-v1.0/docs/implementation_comparison.md)

The principal report files include:

- `build_info.txt`
- `impl_utilization.rpt`
- `impl_timing_summary.rpt`
- `impl_power.rpt`

The encryption configuration-payload comparison is an additional development-stage result reported by the project author.

The original archived comparative analysis predates that additional comparison.

---

## 26. Conclusion

The current ASCON FPGA implementations establish a quantitative experimental foundation for investigating cryptographic hardware architecture trade-offs.

The Performance implementation demonstrates the feasibility of dedicated measurement instrumentation with relatively small hardware overhead.

The Extended Decryption implementation demonstrates the feasibility of multi-block ciphertext processing without full-message FPGA storage under a Trusted Replay assumption.

All six evaluated FPGA builds satisfy the specified 100 MHz timing constraints.

The observed resource utilization leaves a substantial potential resource budget for future architectural extensions.

The completed physical KAT and Performance measurements support the comparative FPGA analysis. Further research may address replay integrity, shared engines, and additional controlled experiments.

---

[Return to Technical Documentation](README.md)

[Return to Project README](../README.md)
