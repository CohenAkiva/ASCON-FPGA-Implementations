# ASCON FPGA Implementations — Project Overview

## 1. Project Definition

This Electrical and Computer Engineering final project investigates the implementation of ASCON authenticated encryption and decryption algorithms using FPGA-based digital hardware architectures.

The project addresses the complete engineering development process, from cryptographic algorithm analysis and RTL design to functional verification, FPGA implementation, hardware-software integration, and comparative performance evaluation.

The initial platform is Digilent Basys 3; the same reference architectures have also been implemented and functionally verified on Terasic DE10-Lite.

The project is not limited to demonstrating cryptographic functionality. Its broader objective is to investigate how architectural decisions influence hardware complexity, processing performance, security properties, and implementation efficiency.

---

## 2. Engineering Motivation

Lightweight cryptography addresses the need for secure communication and data processing in systems with constrained computational and hardware resources.

Potential application domains include:

- Embedded systems.
- Internet of Things devices.
- Industrial communication systems.
- Resource-constrained electronic devices.
- Hardware-based security systems.
- Low-power computing platforms.

FPGA technology provides a flexible environment for investigating cryptographic hardware architectures.

Unlike fixed-function implementations, FPGA-based designs allow architectural modifications, resource sharing, processing parallelism, and alternative control mechanisms to be evaluated experimentally.

ASCON provides a suitable cryptographic foundation for investigating these engineering trade-offs.

---

## 3. Main Research Objective

The primary research objective is to design, implement, verify, and compare FPGA-based ASCON authenticated encryption and decryption architectures under consistent experimental conditions.

The investigation focuses on the relationships between:

- Functional capabilities.
- Hardware resource requirements.
- Processing latency.
- Throughput.
- Clock frequency.
- Power and energy consumption.
- Security assumptions.
- Hardware-software communication.
- Architectural scalability.
- Cross-platform portability.

The project seeks to establish a structured experimental framework rather than identify a single universally optimal implementation.

Different architectures may be preferable under different system requirements and resource constraints.

---

## 4. Research Questions

### RQ1 — Reference Hardware Architecture

How can ASCON authenticated encryption and decryption be implemented using modular and reusable VHDL components?

The investigation includes:

- Cryptographic state representation.
- Permutation round implementation.
- Iterative permutation execution.
- Algorithm-level control.
- Hardware interface design.
- Functional verification.

### RQ2 — Performance Instrumentation

What hardware overhead is introduced by dedicated performance measurement mechanisms?

The investigation evaluates:

- Additional LUT requirements.
- Additional flip-flop requirements.
- Changes in occupied slices.
- Timing differences.
- Measurement accessibility.
- Counter accuracy and measurement boundaries.

The Basic and Performance implementations provide the experimental basis for this comparison.

### RQ3 — Authenticated Decryption Scalability

How can authenticated decryption support longer ciphertext transactions without requiring an internal plaintext buffer proportional to message length?

The Extended Decryption implementation investigates a two-pass processing architecture.

The evaluation considers:

- Hardware resource overhead.
- Additional processing requirements.
- Plaintext release control.
- Transaction management.
- Authentication failure behavior.
- Trusted Replay assumptions.

### RQ4 — Hardware Resource Sharing

What are the engineering trade-offs between independent encryption and decryption architectures and a unified architecture that shares cryptographic hardware resources?

Future investigations will evaluate:

- Reuse of the permutation engine.
- Shared cryptographic state resources.
- Additional control logic.
- Multiplexing overhead.
- Hardware utilization.
- Processing latency.
- Operational flexibility.

### RQ5 — Separate-Engine and Shared-Engine Architectures

How does a combined architecture containing separate encryption and decryption engines compare with a unified shared-engine architecture?

Potential comparison criteria include:

- Total hardware area.
- Simultaneous processing capability.
- Resource sharing efficiency.
- Processing throughput.
- Control complexity.
- Power consumption.
- Energy efficiency.

These combined architectures remain planned research activities.

### RQ6 — FPGA Platform Portability

How do FPGA device architecture, synthesis tools, and implementation algorithms influence the results obtained from equivalent cryptographic RTL designs?

Future cross-platform investigations will consider:

- Logic resource organization.
- Register availability.
- Placement and routing behavior.
- Timing performance.
- Hardware resource packing.
- Tool-specific optimizations.
- Implementation portability.

---

## 5. Project Scope

### 5.1 Current Implementation Scope

The current project includes:

- ASCON authenticated encryption.
- ASCON authenticated decryption.
- A reusable 320-bit permutation architecture.
- A combinational permutation round.
- Iterative 8-round and 12-round permutation execution.
- Independent encryption and decryption FPGA builds.
- Raspberry Pi GPIO communication.
- Dedicated performance measurement instrumentation.
- Two-pass multi-block authenticated decryption.
- RTL simulation and automated verification.
- FPGA synthesis, implementation, and bitstream generation.
- Comparative implementation analysis.

### 5.2 Future Research Scope

Planned research activities include:

- Physical validation of the current implementation variants.
- End-to-end communication and processing measurements.
- Unified encryption/decryption architectures.
- Combined separate-engine architectures.
- Hardware-enforced replay integrity.
- Architectural optimization.
- Physical power and energy measurements.
- Additional FPGA platform implementations.
- Cross-vendor comparative analysis.

---

## 6. Functional Requirements

| ID | Requirement |
|---|---|
| FR-01 | Implement the selected ASCON authenticated-encryption algorithm in synthesizable VHDL |
| FR-02 | Support authenticated encryption and authentication tag generation |
| FR-03 | Support authenticated decryption and authentication tag verification |
| FR-04 | Support associated-data processing |
| FR-05 | Support empty and partial data blocks |
| FR-06 | Support multi-block encryption |
| FR-07 | Provide multi-block decryption in the Extended Decryption variant |
| FR-08 | Prevent externally accessible plaintext during the verification pass |
| FR-09 | Provide an external byte-oriented communication interface |
| FR-10 | Support automated functional verification using KAT vectors |
| FR-11 | Provide processing-cycle measurement capabilities in the Performance variant |
| FR-12 | Support repeatable FPGA implementation workflows |

The Extended Decryption plaintext-release requirement is evaluated under the documented Trusted Replay assumption.

---

## 7. Non-Functional Requirements

### Modularity

The architecture should separate cryptographic processing, permutation execution, transaction management, and platform-specific communication.

### Reusability

Common cryptographic modules should be reusable across implementation variants wherever practical.

### Synthesizability

Hardware modules must be suitable for FPGA synthesis and implementation.

### Verifiability

Functional behavior must be testable through simulation, automated testbenches, and hardware verification procedures.

### Reproducibility

Implementation configurations, tool versions, source revisions, constraints, and experimental results must be documented.

### Portability

Platform-independent cryptographic logic should be separated from board-specific interfaces and constraints wherever practical.

### Security Transparency

Security assumptions and limitations must be explicitly documented.

### Maintainability

Source code, documentation, verification files, and implementation artifacts should follow a consistent repository organization.

---

## 8. Engineering Development Methodology

The project follows an iterative hardware development methodology.

    Algorithm Analysis
            |
            v
    Architecture Definition
            |
            v
    RTL Implementation
            |
            v
    Functional Simulation
            |
            v
    FPGA Synthesis
            |
            v
    Placement and Routing
            |
            v
    Timing and Resource Analysis
            |
            v
    Bitstream Generation
            |
            v
    Physical Hardware Verification
            |
            v
    Comparative Engineering Analysis
            |
            v
    Architectural Improvement

Each development stage provides feedback for subsequent architectural decisions.

Implementation variants are preserved independently to support controlled comparisons and reproducibility.

---

## 9. Experimental Implementation Variants

| Variant | Experimental Purpose |
|---|---|
| Original Baseline | Historical reference and initial hardware verification |
| Basic | Simplified functional reference architecture |
| Performance | Evaluation of performance instrumentation |
| Extended Decryption | Evaluation of multi-block authenticated decryption |
| Unified Engine | Future investigation of shared cryptographic hardware |
| Combined Separate Engines | Future investigation of independent processing engines |

The Original Baseline, Basic, Performance, and Extended Decryption configurations are preserved through Git version tags.

The Unified Engine and Combined Separate Engines are planned architectures and do not currently represent completed experimental implementations.

---

## 10. Evaluation Metrics

### 10.1 Hardware Resource Utilization

| Metric | Engineering Significance |
|---|---|
| LUTs | Combinational logic requirements |
| Flip-flops | Sequential state and register requirements |
| Occupied slices | Physical logic packing |
| Block RAM | Dedicated memory requirements |
| DSP blocks | Dedicated arithmetic resources |
| I/O resources | External interface requirements |
| Control sets | Register control and packing characteristics |

Absolute occupied slice counts are preferred for the current Basys 3 architectural comparisons because the reported slice availability discrepancy remains unresolved.

### 10.2 Timing Metrics

| Metric | Description |
|---|---|
| Clock period | Target operating clock period |
| WNS | Worst setup timing slack |
| TNS | Total negative setup slack |
| WHS | Worst hold timing slack |
| THS | Total negative hold slack |
| Critical path | Timing path limiting the evaluated clock constraint |

Positive timing slack demonstrates compliance with the evaluated timing constraints.

It does not independently establish the maximum physically achievable operating frequency.

### 10.3 Processing Latency

Processing latency is calculated from the measured number of clock cycles:

    Latency = Number of cycles / Clock frequency

The measurement boundaries must be defined explicitly.

Core processing latency, wrapper processing latency, and end-to-end transaction latency represent different system measurements.

### 10.4 Throughput

Effective payload throughput is calculated as:

    Throughput = Processed payload bits / Processing time

Throughput comparisons must identify:

- Payload length.
- Associated-data length.
- Clock frequency.
- Measurement boundaries.
- Authentication overhead.
- Communication overhead.
- Number of processing passes.

### 10.5 Power and Energy

Power evaluation distinguishes between:

- Static power.
- Dynamic power.
- Total estimated on-chip power.
- Physically measured system power.

Energy per transaction is calculated from the power consumed over the transaction duration.

For constant average power:

    Energy = Average power × Transaction duration

Energy efficiency may also be expressed as energy per processed payload bit.

Current Vivado power estimates provide preliminary engineering information. Physical power and energy measurements remain planned.

### 10.6 Security and Functional Scalability

Additional evaluation criteria include:

- Supported transaction lengths.
- Authentication failure handling.
- Plaintext release conditions.
- Internal storage requirements.
- Replay assumptions.
- Transaction integrity.
- Resource growth with message length.

---

## 11. Controlled Comparison Methodology

Architectural comparisons should maintain consistent experimental conditions wherever possible.

The current Basys 3 comparison uses:

| Parameter | Configuration |
|---|---|
| FPGA device | xc7a35tcpg236-1 |
| Development board | Digilent Basys 3 |
| Implementation tool | Vivado 2024.1 |
| Hardware description language | VHDL-2008 |
| Clock constraint | 100 MHz |
| Comparison stage | Post-route implementation |

The comparison methodology distinguishes between architectural changes and implementation-dependent effects.

Placement, routing, synthesis optimization, resource packing, and fan-out can influence the final results even when most RTL modules remain unchanged.

A resource or timing difference must therefore be interpreted within the complete implementation context.

Cross-vendor comparisons will require additional consideration because different FPGA families use different logic resource organizations.

Raw resource counts from different FPGA architectures must not automatically be treated as directly equivalent.

---

## 12. Verification Strategy

The verification strategy includes multiple complementary levels.

### Algorithm-Level Verification

Comparison of encryption, decryption, and authentication results against Known Answer Test vectors.

### RTL-Level Verification

Verification of individual modules, state machines, control signals, and integrated cryptographic processing.

### Interface-Level Verification

Verification of register access, byte ordering, synchronization, transaction control, and status reporting.

### Security-Oriented Verification

Verification of authentication failures, corrupted inputs, invalid commands, and controlled plaintext release.

### Software-Level Verification

Verification of Python communication routines, KAT parsing, transaction sequencing, and host-side protocol behavior.

### Implementation-Level Verification

Evaluation of synthesis, placement and routing, timing reports, design rule checks, and generated bitstreams.

### Physical Hardware Verification

Programming the FPGA and executing functional and performance tests using the Raspberry Pi host.

Verification results must be associated with the specific hardware and software revision under test.

Historical hardware results are not automatically evidence of correctness for subsequently modified implementations.

---

## 13. Research Hypotheses

The following hypotheses guide the ongoing engineering investigation.

| Hypothesis | Current Status |
|---|---|
| Modular cryptographic components can support multiple implementation variants | Supported by current implementations |
| Dedicated performance instrumentation introduces measurable hardware overhead | Supported by current resource comparisons |
| Two-pass decryption can extend transaction length without a full-message FPGA plaintext buffer | Supported by the current architecture and implementation results, subject to Trusted Replay |
| A shared encryption/decryption engine may reduce duplicated cryptographic resources | Requires investigation |
| Separate engines may provide greater processing concurrency | Requires investigation |
| Equivalent RTL produces different implementation characteristics across FPGA families | Observed on Artix-7 and MAX 10 |
| Hardware resource optimization may introduce timing, control, or security trade-offs | Requires continued evaluation |

These hypotheses are not universal conclusions.

Their validity must be evaluated within the corresponding experimental configurations.

---

## 14. Expected Project Deliverables

### Hardware Deliverables

- Synthesizable VHDL source files.
- Modular cryptographic components.
- Encryption and decryption architectures.
- FPGA communication interfaces.
- Performance instrumentation.
- Extended authenticated-decryption architecture.
- FPGA constraints and bitstreams.

### Verification Deliverables

- VHDL testbenches.
- Simulation scripts.
- Known Answer Test vectors.
- Python verification software.
- Positive and negative test procedures.
- Recorded verification results.

### Experimental Deliverables

- Synthesis reports.
- Post-route implementation reports.
- Resource utilization comparisons.
- Timing analysis.
- Processing latency and throughput analysis.
- Power and energy evaluation.

### Documentation Deliverables

- Architectural descriptions.
- Interface specifications.
- Engineering comparison reports.
- Verification summaries.
- Development history.
- Reproducible build documentation.
- Final project report.

---

## 15. Current Research Status

The Basic, Performance, and Extended Decryption variants have completed FPGA synthesis, implementation, and bitstream generation.

Comparative hardware resource and timing results are available for six independent FPGA builds.

The Extended Decryption architecture demonstrates multi-block transaction processing through a two-pass protocol under the documented Trusted Replay assumption.

Physical validation of Extended Decryption completed on both boards: 4,290 applicable tests passed per board under the trusted-replay assumption.

Unified encryption/decryption architectures, combined separate-engine architectures and hardware-enforced replay integrity remain future research activities. The DE10-Lite port is complete.

---

## 16. Project Significance

The project establishes an experimental framework for investigating cryptographic hardware architectures rather than focusing exclusively on a single implementation.

Its engineering contribution combines:

- Cryptographic algorithm implementation.
- Modular digital hardware design.
- Hardware-software integration.
- Functional and security-oriented verification.
- Performance measurement instrumentation.
- Authenticated-decryption scalability.
- Comparative FPGA implementation analysis.
- Reproducible engineering workflows.

The framework provides a foundation for evaluating additional architectural alternatives and FPGA technologies during the remaining research stages.

---

[Return to Technical Documentation](README.md)

[Return to Project README](../README.md)
