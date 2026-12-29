# ASCON FPGA Implementations

![HDL](https://img.shields.io/badge/HDL-VHDL--2008-blue)
![Algorithm](https://img.shields.io/badge/Algorithm-ASCON-green)
![FPGA](https://img.shields.io/badge/FPGA-Xilinx%20Artix--7-orange)
![Tools](https://img.shields.io/badge/Tools-Vivado%20%7C%20ModelSim-blue)
![Host](https://img.shields.io/badge/Host-Raspberry%20Pi%205-red)
![Project](https://img.shields.io/badge/Project-Engineering%20Research-purple)

## 1. Project Overview

This Electrical and Computer Engineering final project investigates the design, implementation, verification, and performance evaluation of ASCON authenticated encryption and decryption architectures on FPGA platforms.

The project combines cryptographic algorithm implementation, digital hardware design, hardware-software integration, functional verification, and comparative engineering analysis.

The initial implementation platform is the Digilent Basys 3 development board, based on the Xilinx Artix-7 FPGA family. A Raspberry Pi 5 serves as an external control, communication, and verification platform.

The research is organized around multiple independently maintained hardware implementations, each addressing a different engineering objective:

- Establishing a functional reference architecture.
- Introducing hardware performance measurement capabilities.
- Extending authenticated decryption to multi-block ciphertext transactions.
- Investigating alternative cryptographic hardware architectures.
- Evaluating portability across FPGA families and development toolchains.

The long-term objective is to understand the architectural trade-offs between functionality, hardware resource utilization, processing performance, security, and implementation portability.

---

## 2. Project Objectives

1. Implement ASCON authenticated encryption and decryption using synthesizable VHDL.
2. Develop reusable cryptographic permutation components.
3. Verify functional correctness using official Known Answer Tests (KATs).
4. Establish reliable communication between an FPGA and an external Raspberry Pi controller.
5. Investigate FPGA resource utilization, timing, latency, throughput, and power consumption.
6. Evaluate the hardware cost of performance measurement instrumentation.
7. Support authenticated decryption of multi-block ciphertext transactions.
8. Investigate shared-engine and separate-engine cryptographic architectures.
9. Explore implementation portability across FPGA vendors.
10. Establish reproducible development, verification, and documentation workflows.

---

## 3. Implementation Variants

The repository maintains three implementation variants on both Basys 3 (Artix-7) and DE10-Lite (MAX 10). Extended reuses Basic encryption; each platform has five unique reference hardware configurations.

Each implementation branch contains its RTL, simulation, board constraints, host software, build scripts, implementation reports, bitstreams and hardware-test evidence. Extended encryption reuses the corresponding Basic branch.

| Implementation | Primary Objective | Branch | Version |
|---|---|---|---|
| Basic | Functional reference architecture | [basic](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/tree/basic) | [v1.1](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/tree/basys3-basic-v1.1) |
| Performance | Hardware performance instrumentation | [performance](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/tree/performance) | [v1.0](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/tree/basys3-performance-v1.0) |
| Extended Decryption | Multi-block authenticated decryption | [extended-decryption](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/tree/extended-decryption) | [v1.0](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/tree/basys3-extended-decryption-v1.0) |

Additional DE10-Lite implementations: [Basic](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/tree/altera-basic), [Performance](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/tree/altera-performance), [Extended Decryption](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/tree/altera-extended-decryption).

The `main` branch serves as the central project documentation and comparative research hub.

It does not represent an additional synthesizable hardware implementation.

### 3.1 Basic Implementation

The Basic implementation establishes the reference architecture for evaluating subsequent hardware modifications.

Its main characteristics are:

- Independent encryption and decryption implementations.
- Reusable ASCON permutation components.
- Multi-block encryption.
- Multi-block associated-data processing.
- Authenticated decryption of ciphertext transactions up to 16 bytes.
- GPIO-based communication with the Raspberry Pi.
- No dedicated hardware performance counters.

The Basic implementation provides a reference for resource utilization, timing, and architectural complexity.

[Basic implementation documentation](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/tree/basic)

### 3.2 Performance Implementation

The Performance implementation extends the reference architecture with dedicated performance measurement capabilities.

Its main characteristics are:

- Hardware cycle-counting instrumentation.
- Command-level processing measurements.
- Accumulated transaction processing measurements.
- Internal core latency and activity measurements.
- Dedicated performance verification testbenches.
- Comparative evaluation of instrumentation overhead.

Wrapper-level cycle counters are accessible through the external GPIO interface.

Core-level measurement signals are currently observed through simulation and are not mapped to the external register interface.

The Performance implementation retains the Basic decryption wrapper's 16-byte ciphertext transaction limitation.

[Performance implementation documentation](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/tree/performance)

### 3.3 Extended Decryption Implementation

The Extended Decryption implementation investigates authenticated decryption of ciphertext transactions that exceed the capacity of a single 128-bit data block.

It introduces a two-pass authenticated-decryption protocol:

1. **Verification Pass:** Process the complete authenticated transaction without releasing plaintext.
2. **Release Pass:** Replay the verified transaction and release plaintext block by block.

The architecture reuses the existing decryption core and does not require a full-message plaintext buffer inside the FPGA.

The implementation supports empty, partial-block, full-block, and multi-block ciphertext transactions.

The encryption implementation remains unchanged relative to the Basic reference architecture.

The two-pass protocol operates under a Trusted Replay assumption, described in Section 6.

[Extended Decryption implementation documentation](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/tree/extended-decryption)

---

## 4. ASCON Hardware Architecture

The implemented authenticated-encryption architecture uses a 320-bit internal cryptographic state, organized into five 64-bit words.

The ASCON permutation consists of three transformations:

| Transformation | Function |
|---|---|
| pC | Round constant addition |
| pS | Nonlinear substitution |
| pL | Linear diffusion |

The hardware architecture separates the cryptographic algorithm into reusable functional modules.

### Architectural Layers

    Application and Verification Software
                     |
             Raspberry Pi 5
                     |
            GPIO / PMOD Interface
                     |
              FPGA Wrapper
                     |
         Encryption or Decryption Core
                     |
           ASCON Permutation Engine
                     |
              ASCON Round Logic
                     |
               320-bit State

### Common RTL Components

| Module | Responsibility |
|---|---|
| `ascon_pack` | Common types, constants, and supporting functions |
| `ASCON_ROUND` | Combinational permutation round |
| `ASCON_PERMUTATION` | Iterative permutation execution |
| `ASCON_TOP_LEVEL` | Authenticated encryption control |
| `ASCON_DECRYPT_TOP_LEVEL` | Authenticated decryption control |
| `wrapper` | Board-level communication and transaction management |

The permutation architecture supports:

- 12-round permutations for initialization and finalization.
- 8-round permutations for intermediate processing.
- 128-bit data processing blocks.
- Iterative round execution.
- Shared cryptographic component definitions.

The encryption and decryption designs are currently implemented as separate FPGA builds.

A unified encryption/decryption engine remains a future architectural investigation.

---

## 5. Hardware and Software Platform

| Parameter | Configuration |
|---|---|
| FPGA board | Digilent Basys 3 |
| FPGA family | Xilinx Artix-7 |
| FPGA device | XC7A35T |
| Vivado device identifier | `xc7a35tcpg236-1` |
| Target clock frequency | 100 MHz |
| Clock period | 10 ns |
| Hardware description language | VHDL-2008 |
| FPGA implementation tool | AMD Vivado 2024.1 |
| RTL simulation | ModelSim |
| External controller | Raspberry Pi 5 |
| Host programming language | Python 3 |
| Communication interface | GPIO through PMOD connectors |
| External data width | 8 bits per direction |
| Address width | 6 bits |

The external communication architecture uses byte-oriented register access and separate read and write control signals.

Two-stage synchronization is applied to the asynchronous control strobes.

Complete external interface timing characterization remains part of the planned verification work.

---

## 6. Extended Authenticated Decryption

Conventional authenticated decryption requires authentication verification before plaintext can be safely released.

Buffering an entire plaintext message inside an FPGA introduces storage requirements that increase with message length.

The Extended Decryption implementation investigates an alternative architecture based on two processing passes.

### Two-Pass Processing

    Ciphertext + Associated Data + Authentication Tag
                            |
                            v
                   Pass 1: Verification
                            |
                   Authentication Result
                      /             \
                   Invalid          Valid
                      |               |
                   Reject             v
                              Pass 2: Replay
                                      |
                              Plaintext Release

The first pass verifies the complete transaction without making plaintext available through the external interface.

Following successful verification, the second pass processes the same transaction and releases plaintext blocks.

### Trusted Replay Assumption

The external controller must replay exactly the same:

- Cryptographic key.
- Nonce.
- Associated data.
- Ciphertext.
- Authentication tag.
- Block ordering, lengths, and transaction metadata.

The current FPGA architecture does not independently enforce complete replay identity.

A final authentication failure during the release pass cannot retract plaintext blocks that have already been released.

Consequently, this architecture must not be interpreted as providing security against an adversarial replay controller.

Hardware-enforced replay integrity remains a future research objective.

---

## 7. Comparative FPGA Implementation Results

The Basys3 comparison below contains six logical rows (five unique configurations, as Extended encryption reuses Basic), implemented using Vivado 2024.1 at 100 MHz. The DE10-Lite results use Quartus at 50 MHz and are archived in their corresponding branches.

The following results were obtained from the archived post-route implementation reports.

### 7.1 Encryption Resource Utilization

| Resource | Basic | Performance | Extended |
|---|---:|---:|---:|
| Slice LUTs | 1,899 | 1,956 | 1,899 |
| Flip-flops | 2,425 | 2,521 | 2,425 |
| Occupied slices | 667 | 686 | 667 |
| Block RAM | 0 | 0 | 0 |
| DSP blocks | 0 | 0 | 0 |

### 7.2 Decryption Resource Utilization

| Resource | Basic | Performance | Extended |
|---|---:|---:|---:|
| Slice LUTs | 2,069 | 2,132 | 2,158 |
| Flip-flops | 2,444 | 2,540 | 2,446 |
| Occupied slices | 684 | 733 | 716 |
| Block RAM | 0 | 0 | 0 |
| DSP blocks | 0 | 0 | 0 |

### 7.3 Timing Results

| Implementation | Encryption WNS | Decryption WNS |
|---|---:|---:|
| Basic | +2.052 ns | +2.868 ns |
| Performance | +2.533 ns | +2.543 ns |
| Extended | +2.052 ns | +2.595 ns |

All five unique Basys3 builds satisfy the reported user-specified internal timing constraints at the 100 MHz target frequency.

Total Negative Slack (TNS) and Total Hold Slack (THS) are zero for these builds.

These results do not establish complete external GPIO timing sign-off or independently measured maximum operating frequencies.

### 7.4 Estimated On-Chip Power

| Implementation | Encryption | Decryption |
|---|---:|---:|
| Basic | 112 mW | 119 mW |
| Performance | 112 mW | 120 mW |
| Extended | 112 mW | 120 mW |

These values are low-confidence Vivado power estimates, not physical board power measurements.

Small differences between the estimates should not be interpreted as experimentally established power differences.

### 7.5 Architectural Observations

Relative to the Basic implementation:

- Performance encryption introduces 57 additional LUTs and 96 additional flip-flops.
- Performance decryption introduces 63 additional LUTs and 96 additional flip-flops.
- Extended decryption introduces 89 additional LUTs and only 2 additional flip-flops.
- Extended decryption requires no additional Block RAM or DSP resources.
- Extended encryption retains the same reported utilization and timing results as Basic encryption.

The Extended Decryption architecture increases decryption LUT utilization by approximately 4.30% while extending the supported ciphertext transaction length.

These observations apply to the evaluated implementations and build configurations.

Absolute occupied slice counts are used for architectural comparisons because an unresolved discrepancy exists between Vivado-reported slice availability and the physical device organization.

[Detailed comparative implementation analysis](docs/implementation_comparison.md)

---

## 8. Performance Measurement

The Performance implementation introduces hardware instrumentation for evaluating cryptographic processing intervals.

The measurement architecture distinguishes between:

- Command processing cycles.
- Accumulated transaction processing cycles.
- Core service latency.
- Core active processing cycles.
- External communication overhead.

At a 100 MHz clock frequency, one clock cycle corresponds to 10 ns.

Representative encryption simulation results are presented below.

| Payload | Associated Data | Processing Cycles | Calculated Latency |
|---:|---:|---:|---:|
| 1 byte | 0 bytes | 35 | 350 ns |
| 16 bytes | 0 bytes | 47 | 470 ns |
| 17 bytes | 0 bytes | 47 | 470 ns |
| 32 bytes | 0 bytes | 59 | 590 ns |
| 32 bytes | 32 bytes | 95 | 950 ns |

These results are derived from simulation-based cycle measurements.

They exclude Raspberry Pi GPIO communication time and idle intervals between commands.

They must not be interpreted as measured end-to-end hardware latency.

[Performance measurement documentation](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/tree/performance)

---

## 9. Verification Methodology

The project employs multiple complementary verification methods.

### RTL Verification

- Cryptographic Known Answer Tests.
- Encryption and decryption core testbenches.
- Wrapper integration testbenches.
- Authentication failure and corrupted-input tests.
- Performance counter verification.
- Multi-block and partial-block processing tests.
- Two-pass protocol verification.

### Software Verification

- Python syntax validation.
- Host-side protocol unit tests.
- Mock FPGA interface testing.
- KAT parsing and automated result comparison.
- Positive and negative authentication test workflows.

### FPGA Implementation Verification

- RTL synthesis.
- Placement and routing.
- Resource utilization analysis.
- Timing analysis.
- Design rule checks.
- Bitstream generation.
- Build artifact identification and checksum recording.

### Physical Hardware Verification

The complete applicable physical KAT suites passed on both boards: 1,089 Basic encryption cases, 1,122 Basic decryption/authentication tests, 1,089 Performance encryption cases, 1,122 Performance decryption/authentication tests and 4,290 Extended decryption cases per board. Extended encryption reuses the tested Basic design. The DE10-Lite Extended campaign completed across resumed runs. Both compact ASIC-origin FPGA baseline and instrumented encryption configurations passed all 1,089 distinct vectors per board. See the [verification summary](docs/verification_summary.md) for original logs, scope and measured cycle statistics.

---

## 10. Implementation Reproducibility

Each current implementation variant includes automated Vivado build scripts, archived implementation reports, and generated bitstreams.

The project uses Git branches and version tags to preserve implementation configurations.

Build documentation records relevant information such as:

- Source revision.
- FPGA device.
- Development tool version.
- Clock constraints.
- Build identifier.
- Implementation results.
- Generated artifacts.

A binary comparison between the Basic and Extended encryption bitstreams established that their FPGA configuration payloads are byte-for-byte identical.

The complete bitstream files differ because of build header metadata.

This provides additional evidence of encryption implementation reproducibility across the two evaluated builds.

---

## 11. Repository Organization

The repository separates project-level documentation from implementation-specific source trees.

### Main Branch

Central project documentation, research objectives, architectural descriptions, comparative analysis, verification summaries, and development roadmap.

[ASIC implementations — separate branch](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/tree/asic-implementations): independent encryption cross-platform experiment with Shlomo Abrams, including official corrected RTL, Basic and Performance builds on Basys3 and DE10-Lite, and archived simulation and hardware results. The reference implementation branches remain unchanged.

### Implementation Branches

Each implementation branch maintains an independent development and verification environment:

    rtl/
    simulation/
    software/
    constraints/
    scripts/
    reports/
    bitstreams/
    verification/

This organization reduces source duplication within the main documentation branch and prevents historical implementations from being confused with current research variants.

---

## 12. Version History

| Version | Description |
|---|---|
| [Original Baseline v1.0](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/tree/basys3-original-baseline-v1.0) | Original organized and verified Basys 3 baseline |
| [Basic v1.0](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/tree/basys3-basic-v1.0) | Initial simplified reference implementation |
| [Basic v1.1](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/tree/basys3-basic-v1.1) | Updated reference implementation |
| [Performance v1.0](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/tree/basys3-performance-v1.0) | Instrumented hardware implementation |
| [Extended Decryption v1.0](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/tree/basys3-extended-decryption-v1.0) | Multi-block two-pass authenticated decryption |

Historical source files, verification results, and development artifacts remain accessible through Git history and the corresponding version tags.

---

## 13. Research Roadmap

| Research Activity | Status |
|---|---|
| ASCON encryption architecture | Implemented |
| ASCON decryption architecture | Implemented |
| Basys 3 reference implementation | Implemented |
| Hardware performance instrumentation | Implemented |
| Extended two-pass decryption | Implemented |
| Comparative FPGA resource analysis | Completed for current builds |
| Comparative timing analysis | Completed for current builds |
| Physical hardware KAT verification | Completed on both FPGA boards |
| Performance cycle and host-time measurements | Completed for Performance variants |
| Physical power and energy measurements | Planned |
| Hardware-enforced replay integrity | Planned |
| Unified encryption/decryption engine | Planned |
| Combined separate-engine architecture | Planned |
| Intel / Altera FPGA implementation | Completed — DE10-Lite |
| Additional FPGA vendor implementation | Planned |
| Cross-platform architectural comparison | FPGA experiments completed; ASIC timing closure/full common KAT pending |

Future investigations will evaluate hardware reuse, parallelism, resource sharing, processing efficiency, security properties, and portability.

---

## 14. Current Limitations

- The current implementation variants use separate encryption and decryption FPGA builds.
- Basic and Performance decryption wrappers are limited to 16 ciphertext bytes per transaction.
- Extended Decryption relies on a Trusted Replay assumption.
- Physical KAT acceptance is complete within the tested scope; it is not formal security certification or complete interface sign-off.
- Complete external GPIO timing constraints and characterization remain pending.
- Archived power estimates are not physical measurements.
- Simulation-derived processing latency does not include host communication overhead.
- Release-specific simulation transcript archiving remains incomplete.
- DE10-Lite implementation is complete; a third FPGA vendor is outside the current completed experiments.

---

## 15. Project Documentation

### Central Project Documentation

| Document | Description |
|---|---|
| [Documentation Index](docs/README.md) | Central technical documentation |
| [Project Overview](docs/project_overview.md) | Research objectives, scope, and methodology |
| [ASCON Architecture](docs/ascon_architecture.md) | Cryptographic architecture and hardware organization |
| [Implementation Comparison](docs/implementation_comparison.md) | Comparative engineering analysis |
| [Verification Summary](docs/verification_summary.md) | Completed hardware results and verification scope |
| [Development Environment](docs/development_environment.md) | Development tools and reproducibility |
| [Research Roadmap](docs/roadmap.md) | Planned research and development activities |
| [FPGA Platforms](boards/README.md) | Hardware platform documentation |
| [Basys 3 Hardware Platform](boards/basys3.md) | Hardware configuration and GPIO wiring |

### Implementation-Specific Documentation

| Implementation | Development Branch | Reference Version |
|---|---|---|
| Basic | [Branch](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/tree/basic) | [v1.1](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/tree/basys3-basic-v1.1) |
| Performance | [Branch](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/tree/performance) | [v1.0](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/tree/basys3-performance-v1.0) |
| Extended Decryption | [Branch](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/tree/extended-decryption) | [v1.0](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/tree/basys3-extended-decryption-v1.0) |

### Historical Reference

The [Original Baseline v1.0](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/tree/basys3-original-baseline-v1.0) preserves the original implementation and recorded hardware verification results.

---

## 16. Project Summary

This project establishes a modular FPGA-based platform for investigating ASCON authenticated encryption and decryption.

The three current implementation variants provide a foundation for studying functional correctness, hardware measurement instrumentation, authenticated-decryption scalability, and implementation trade-offs.

The development methodology emphasizes reproducible builds, structured verification, independent implementation variants, documented engineering results, and explicit identification of security and verification limitations.

The FPGA experimental stage is complete for the tested configurations. Current research focuses on interpreting the paired architecture results and preparing the joint paper; ASIC timing closure and further system-level investigations are separate activities.

---

**Project type:** Electrical and Computer Engineering Final Project

**Research area:** FPGA-based cryptographic hardware architectures

**Hardware description language:** VHDL-2008

**Initial FPGA platform:** Digilent Basys 3 — Xilinx Artix-7

**External controller:** Raspberry Pi 5

**Development tools:** Vivado, ModelSim, Python, Git and GitHub

**Project status:** Active research and development
