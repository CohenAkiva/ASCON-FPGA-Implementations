# ASCON FPGA Implementations — Verification Summary

## 1. Purpose

This document summarizes the current verification status of the ASCON FPGA implementations and defines the remaining physical hardware verification activities.

It is maintained as a living document and will be updated following additional experimental work.

---

## 2. Verification Levels

The project uses the following verification levels:

| Level | Verification Method |
|---|---|
| Algorithm | Official Known Answer Tests (KATs) |
| RTL | ModelSim simulation and automated testbenches |
| Integration | Wrapper and cryptographic core verification |
| Security | Authentication failure and plaintext-release tests |
| Software | Python protocol and communication tests |
| Implementation | Vivado synthesis, timing, DRC, and bitstream generation |
| Hardware | Physical FPGA testing using Raspberry Pi 5 |
| Performance | Processing cycles, latency, throughput, and communication overhead |

---

## 3. Current Implementation Status

| Implementation | Operation | FPGA Implementation | Bitstream | Current Hardware Validation |
|---|---|---|---|---|
| Basic | Encryption | Completed | Available | Pending confirmation |
| Basic | Decryption | Completed | Available | Pending confirmation |
| Performance | Encryption | Completed | Available | Pending |
| Performance | Decryption | Completed | Available | Pending |
| Extended | Encryption | Completed | Available | Pending |
| Extended | Decryption | Completed | Available | Pending |

Historical hardware verification results are preserved in the original baseline version.

These results must not automatically be attributed to subsequent implementation revisions.

Release-specific simulation results and verification transcripts will be consolidated as part of the next verification stage.

---

## 4. Physical Hardware Verification Plan

### 4.1 Basic Encryption

- [ ] Program the FPGA using the archived bitstream.
- [ ] Verify Raspberry Pi communication.
- [ ] Verify register access and transaction control.
- [ ] Execute the complete applicable encryption KAT suite.
- [ ] Record and archive the results.

### 4.2 Basic Decryption

- [ ] Program the FPGA using the archived bitstream.
- [ ] Execute all supported positive KAT vectors.
- [ ] Execute negative authentication tests.
- [ ] Verify plaintext-release behavior.
- [ ] Document the 16-byte ciphertext limitation.
- [ ] Record and archive the results.

### 4.3 Performance Encryption

- [ ] Repeat the functional encryption tests.
- [ ] Verify LAST_CYCLES register access.
- [ ] Verify TOTAL_CYCLES register access.
- [ ] Compare hardware cycle counts with simulation results.
- [ ] Measure end-to-end transaction latency.
- [ ] Record and archive the results.

### 4.4 Performance Decryption

- [ ] Repeat the supported functional decryption tests.
- [ ] Execute negative authentication tests.
- [ ] Verify hardware performance counters.
- [ ] Compare hardware cycle counts with simulation results.
- [ ] Measure end-to-end transaction latency.
- [ ] Record and archive the results.

### 4.5 Extended Encryption

- [ ] Program the FPGA using the archived bitstream.
- [ ] Execute the complete applicable encryption KAT suite.
- [ ] Compare the results with Basic encryption.
- [ ] Record and archive the results.

### 4.6 Extended Decryption

- [ ] Verify the complete two-pass transaction protocol.
- [ ] Execute the complete applicable decryption KAT suite.
- [ ] Verify empty ciphertext processing.
- [ ] Verify partial-block processing.
- [ ] Verify full-block processing.
- [ ] Verify multi-block ciphertext processing.
- [ ] Verify multi-block associated-data processing.
- [ ] Execute negative authentication tests.
- [ ] Verify that plaintext is not accessible during the verification pass.
- [ ] Verify rejection of unauthorized release requests.
- [ ] Verify transaction reset and recovery.
- [ ] Test messages exceeding the lengths covered by the KAT suite.
- [ ] Record and archive the results.

The two-pass protocol must be evaluated under the documented Trusted Replay assumption.

---

## 5. Hardware Performance Measurements

The following measurements are planned:

- FPGA processing cycle counts.
- Cryptographic processing latency.
- End-to-end transaction latency.
- Effective payload throughput.
- Raspberry Pi communication overhead.
- Two-pass decryption processing overhead.

The current Extended Decryption variant does not include dedicated hardware performance counters.

A separately identified instrumented implementation may be required for direct cycle-level measurement of the two-pass protocol.

Simulation-derived results and physical measurements must be reported separately.

---

## 6. Experimental Result Recording

Each physical hardware verification session should record:

| Field | Description |
|---|---|
| Implementation | Basic, Performance, or Extended |
| Operation | Encryption or decryption |
| Version tag | Tested implementation version |
| Source revision | Git commit identifier |
| Bitstream checksum | SHA-256 |
| Host software revision | Tested Python implementation |
| FPGA board | Hardware platform |
| Clock frequency | Configured operating frequency |
| Test date | Verification date |
| Executed tests | Number of executed tests |
| Passed tests | Number of successful tests |
| Failed tests | Number of unsuccessful tests |
| Skipped tests | Number and reason for skipped tests |
| Execution time | Recorded test duration |
| Observations | Additional experimental findings |

Raw verification logs should be preserved in the corresponding implementation branch.

The main branch should contain consolidated summaries and references to the original experimental evidence.

---

## 7. Acceptance Criteria

A hardware implementation may be considered functionally verified within the tested scope when:

- All applicable positive test vectors pass.
- Negative authentication tests produce the expected rejection behavior.
- Plaintext-release behavior matches the documented architecture.
- No unexpected communication or transaction errors occur.
- The tested bitstream and host software revisions are identified.
- Verification results are recorded and reproducible.

Functional verification does not constitute formal cryptographic security certification.

---

## 8. Verification Limitations

The current verification scope does not establish:

- Resistance to side-channel attacks.
- Resistance to fault-injection attacks.
- Hardware-enforced replay integrity.
- Complete external GPIO timing sign-off.
- Maximum physically achievable clock frequency.
- Physically measured power and energy consumption.

These topics require additional dedicated investigation.

---

## 9. Verification Sources

- [Original Baseline](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/tree/basys3-original-baseline-v1.0)
- [Basic Implementation](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/tree/basys3-basic-v1.1)
- [Performance Implementation](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/tree/basys3-performance-v1.0)
- [Extended Decryption Implementation](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/tree/basys3-extended-decryption-v1.0)

---

## 10. Document Status

Preliminary verification summary and physical hardware verification plan.

Final experimental conclusions will be added following the completion of the planned hardware tests.

---

[Return to Technical Documentation](README.md)

[Return to Project README](../README.md)
