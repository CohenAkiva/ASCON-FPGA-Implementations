# ASCON FPGA Implementations — Research and Development Roadmap

## 1. Purpose

This document defines the planned research and development stages of the ASCON FPGA Implementations project.

The roadmap is a living document and will be updated according to experimental findings, engineering decisions, and project requirements.

---

## 2. Current Development Status

The project has established three implementation variants on the Digilent Basys 3 platform:

- [x] Basic encryption and decryption architecture.
- [x] Performance measurement architecture.
- [x] Extended two-pass decryption architecture.
- [x] FPGA synthesis and implementation of all six configurations.
- [x] Bitstream generation.
- [x] Preliminary comparative engineering analysis.
- [x] Implementation-specific version management.
- [ ] Complete physical verification of the current implementation versions.

The current implementations provide the experimental foundation for subsequent research stages.

---

## 3. Stage 1 — Physical Hardware Verification

**Priority: Immediate**

Objectives:

- [ ] Validate Basic encryption.
- [ ] Validate Basic decryption.
- [ ] Validate Performance encryption.
- [ ] Validate Performance decryption.
- [ ] Validate Extended encryption.
- [ ] Validate Extended decryption.
- [ ] Execute applicable positive and negative test vectors.
- [ ] Verify Raspberry Pi communication.
- [ ] Archive physical verification results.

Expected outcome:

A reproducible set of physically verified FPGA reference implementations.

Detailed test requirements are maintained in the [Verification Summary](verification_summary.md).

---

## 4. Stage 2 — Experimental Performance Evaluation

Objectives:

- [ ] Validate hardware cycle counters.
- [ ] Compare simulation and hardware cycle measurements.
- [ ] Measure cryptographic processing latency.
- [ ] Measure end-to-end transaction latency.
- [ ] Evaluate effective payload throughput.
- [ ] Characterize GPIO communication overhead.
- [ ] Evaluate the processing overhead of two-pass decryption.
- [ ] Update the comparative engineering analysis.

Measurements should distinguish cryptographic processing performance from complete system communication performance.

Expected outcome:

A quantitative understanding of the performance characteristics and trade-offs of the current implementations.

---

## 5. Stage 3 — Combined Encryption and Decryption Architectures

Investigate two alternative architectures supporting both encryption and decryption within a single FPGA configuration.

### Architecture A — Separate Engines

Independent encryption and decryption processing engines integrated into a common FPGA design.

### Architecture B — Shared Engine

A unified cryptographic architecture that reuses common processing resources for encryption and decryption.

### Research Objectives

- [ ] Identify common datapath components.
- [ ] Identify operation-specific logic.
- [ ] Define a common transaction interface.
- [ ] Implement the separate-engine architecture.
- [ ] Implement the shared-engine architecture.
- [ ] Verify both architectures.
- [ ] Compare hardware utilization.
- [ ] Compare processing latency and throughput.
- [ ] Evaluate timing and control complexity.
- [ ] Investigate resource-sharing efficiency.

Expected outcome:

An experimentally supported comparison between independent and shared cryptographic processing architectures.

---

## 6. Stage 4 — Architectural Optimization

Potential investigation areas include:

- Critical-path optimization.
- High-fan-out control signal reduction.
- Register and datapath reuse.
- Finite-state machine optimization.
- Permutation architecture optimization.
- Area and throughput trade-offs.
- External communication efficiency.
- Replay-integrity enforcement.
- Power and energy efficiency.

Optimization decisions should be guided by measured results rather than resource utilization alone.

The specific optimization targets will be selected following physical verification and comparative evaluation.

---

## 7. Stage 5 — Cross-Platform FPGA Implementation

Extend the project to additional FPGA platforms.

| Platform | Status |
|---|---|
| AMD/Xilinx Artix-7 — Basys 3 | Current reference platform |
| Intel/Altera FPGA | Planned |
| Additional FPGA vendor | Planned |

### Research Objectives

- [ ] Select additional FPGA devices and development boards.
- [ ] Establish the corresponding development environments.
- [ ] Evaluate VHDL source portability.
- [ ] Adapt platform-specific constraints.
- [ ] Implement equivalent cryptographic architectures.
- [ ] Perform functional verification.
- [ ] Compare implementation results across FPGA families.

### Comparison Metrics

- Native logic resource utilization.
- Register utilization.
- Dedicated memory utilization.
- Timing characteristics.
- Processing latency.
- Effective throughput.
- Estimated and measured power.
- Energy efficiency.
- Development tool behavior.
- Architectural portability.

Cross-platform comparisons must account for differences in FPGA logic-cell organization and implementation methodologies.

---

## 8. Stage 6 — Research Consolidation

Following the completion of the relevant experimental stages:

- [ ] Consolidate verification results.
- [ ] Consolidate implementation reports.
- [ ] Update comparative engineering analysis.
- [ ] Evaluate the original research questions.
- [ ] Document architectural decisions and trade-offs.
- [ ] Document experimental limitations.
- [ ] Prepare final project conclusions.
- [ ] Prepare the final academic project report.
- [ ] Preserve reproducible implementation versions.

---

## 9. Continuous Engineering Activities

The following activities should continue throughout the project:

- Version control.
- Technical documentation.
- Regression testing.
- Experimental result preservation.
- Reproducibility management.
- Security assumption documentation.
- Research methodology refinement.

Documentation should support engineering development without unnecessarily delaying experimental progress.

---

## 10. Research Principles

- Preserve verified reference implementations.
- Associate experimental results with specific source revisions.
- Distinguish measured results from analytical estimates.
- Distinguish simulation results from physical hardware measurements.
- Compare architectures under equivalent experimental conditions whenever possible.
- Document limitations and security assumptions explicitly.
- Avoid unsupported performance and security claims.
- Maintain reproducible experimental workflows.

---

## 11. Current Priority

The immediate project priority is physical hardware verification of the current Basys 3 implementation variants.

Subsequent architectural development will be guided by the results of these experiments.

---

[Return to Technical Documentation](README.md)

[Return to Project README](../README.md)
