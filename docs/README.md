# ASCON FPGA Implementations — Technical Documentation

## 1. Introduction

This directory contains the central technical, engineering, and research documentation of the ASCON FPGA Implementations final project.

The documentation provides a project-wide perspective covering the cryptographic architecture, implementation methodology, verification strategy, experimental results, engineering decisions, and future research directions.

Unlike the implementation-specific branches, this documentation focuses on the project as a whole and on the relationships between its different hardware architectures.

---

## 2. Documentation Index

| Document | Description |
|---|---|
| [Project Overview](project_overview.md) | Research objectives, engineering requirements, project scope, and methodology |
| [ASCON Architecture](ascon_architecture.md) | Cryptographic processing, permutation architecture, RTL hierarchy, and hardware interfaces |
| [Implementation Comparison](implementation_comparison.md) | Comparative analysis of FPGA resource utilization, timing, performance, and estimated power |
| [Verification Summary](verification_summary.md) | Functional verification, simulation results, hardware testing, and verification limitations |
| [Development Environment](development_environment.md) | Hardware platforms, development tools, software environment, and reproducibility |
| [Research Roadmap](roadmap.md) | Planned architectural investigations, optimization, verification, and FPGA portability |

---

## 3. Implementation-Specific Documentation

Each implementation variant maintains its own technical documentation and development environment.

### Basic Implementation

The functional reference architecture without dedicated performance measurement counters.

- [Development branch](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/tree/basic)
- [Version v1.1](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/tree/basys3-basic-v1.1)

### Performance Implementation

The instrumented architecture for investigating FPGA processing latency, cycle counts, and measurement overhead.

- [Development branch](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/tree/performance)
- [Version v1.0](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/tree/basys3-performance-v1.0)

### Extended Decryption Implementation

The multi-block authenticated-decryption architecture based on a two-pass processing protocol under a Trusted Replay assumption.

- [Development branch](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/tree/extended-decryption)
- [Version v1.0](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/tree/basys3-extended-decryption-v1.0)

---

## 4. Historical Reference

The original Basys 3 baseline preserves earlier hardware implementations, verification results, development artifacts, and FPGA implementation reports.

[Original Baseline v1.0](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/tree/basys3-original-baseline-v1.0)

Historical verification results must be interpreted within the scope of the corresponding implementation and must not automatically be attributed to subsequent versions.

---

## 5. Documentation Hierarchy

The project documentation is organized into three complementary levels.

### Level 1 — Project-Level Documentation

Maintained in the `main` branch.

Focuses on:

- Research objectives.
- Common architecture.
- Comparative engineering analysis.
- Project-wide verification methodology.
- Future research directions.

### Level 2 — Implementation-Level Documentation

Maintained within each implementation branch.

Focuses on:

- RTL modules.
- State machines and control logic.
- Register maps.
- Simulation workflows.
- FPGA constraints.
- Raspberry Pi software.
- Automated build procedures.
- Implementation reports and bitstreams.

### Level 3 — Experimental Evidence

Maintained within the relevant implementation branches and version tags.

Includes:

- Known Answer Test vectors.
- Testbenches.
- Recorded verification results.
- Synthesis reports.
- Post-route implementation reports.
- Timing and power reports.
- Generated bitstreams.
- Build metadata and checksums.

---

## 6. Documentation and Research Principles

The project follows the following engineering documentation principles:

1. Maintain a clear distinction between implemented functionality and planned research.
2. Preserve the original experimental evidence.
3. Identify the source revision associated with implementation results.
4. Distinguish simulation-derived results from physical hardware measurements.
5. Document security assumptions and architectural limitations explicitly.
6. Compare implementations using consistent experimental conditions.
7. Avoid attributing historical verification results to untested hardware revisions.
8. Preserve reproducible implementation configurations using Git branches and version tags.
9. Identify unresolved technical discrepancies rather than silently modifying original reports.
10. Maintain traceability between architectural decisions and experimental results.

---

## 7. FPGA Platforms

Platform-specific information is maintained separately from the general cryptographic architecture.

See the [FPGA Platforms Documentation](../boards/README.md).

The initial platform is the Digilent Basys 3 development board, based on the Xilinx Artix-7 FPGA family.

The DE10-Lite port and cross-vendor FPGA experiments are complete; further vendors remain optional research.

---

## 8. Documentation Status

This documentation is maintained as part of an active engineering research project.

The current Basys 3 implementation variants have completed FPGA synthesis, implementation, and bitstream generation.

Physical KAT verification and Performance measurements are complete on both boards. Complete interface timing characterization and further architectural investigations are outside the completed functional scope.

The documentation will be updated as new experimental results become available.

---

[Return to Project Overview](../README.md)
