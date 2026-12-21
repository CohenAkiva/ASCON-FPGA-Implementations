## Altera Extended Decryption — implementation and hardware validation completed

- Completed the adapted wrapper-level ModelSim regressions (full 1,089-vector Two-Pass suite, 9 integration tests and 6 extra tests, operator reported). Rechecked the six host protocol unit tests and Python syntax.
- Archived the clean-source Quartus build [`20261221_151008`](../reports/decryption/20261221_151008) from `f4e726c830c37d83a0516afc7fcb14857f03b082`; the operator reproduced its summary metrics in the manual Quartus project. Verified the archived SOF checksum and all 26 fitted QSF pin locations.
- Recorded 3,681 logic elements, 2,446 registers, 77.94 MHz lowest reported Fmax, positive reported 50 MHz internal timing slacks, and an estimated 152.14 mW thermal power (low confidence).
- Archived all six [hardware reports](../reports/decryption/hardware). The original run was interrupted by board power loss at Count 807, preserving 3,166 passes and the timeout; after reprogramming the same SOF, the diagnostic retry passed and continuation supplied 1,124 more passes. Complete unique coverage: 4,290/4,290 applicable tests across the 1,089 KAT vectors, without counting overlapping smoke/retry results.
- Rechecked the repository's source and constraint set against the build's source commit. No changes to RTL, Python, simulation, constraints, Tcl, original reports or programming image in this documentation update. Encryption remains reused from the validated Altera Basic implementation.
- Trust model and engineering limits remain documented: identical trusted replay, no full external timing, reset-release, electrical/CDC or side-channel sign-off.

See [report summaries](../reports/README.md) and [bitstream provenance](../bitstreams/README.md).

---

> Entries below are historical records; pending statements describe the earlier state, not this completed functional-validation state.

## Altera Extended Decryption — KEY0 reset adapter

- External wrapper: `RESET_N` (active-low KEY0) with `RESET <= not RESET_N` internally; all cryptographic logic and two-pass control logic are unchanged.
- Adapted all three wrapper testbenches to the external active-low port without changing their original reset stimulus, KAT selection or assertions.
- Updated the two Python scripts' platform/reset messaging and report metadata to DE10-Lite and 50 MHz. GPIO numbers and the two-pass host protocol are unchanged.
- QSF/SDC and Quartus build Tcl remain unchanged. New HDL simulation, compilation, timing and physical verification are pending.

---

## Extended Decryption branch — decryption-only scope

- Retain shared ASCON package/permutation/round, authenticated-decryption core, two-pass wrapper, all decryption testbenches, scripts, constraints, KAT and host protocol tests.
- Remove encryption-only RTL, testbench, software, build script, constraints, historical encryption-specific KAT fix note and duplicated encryption artifacts from this branch. Refer to [altera-basic](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/tree/46cf6f807110e810af06049d43c3e3ceb76c79d3) for the maintained encryption implementation and validation.
- Preserve original Basys3 encryption build, checksums, hardware reports and detailed documentation in [the original historical commit](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/tree/aa100275eaf79c1341068565ded2e8314ff31991); no history is rewritten.
- Verified the retained decryption source dependencies, six host protocol unit tests and Python syntax in a source-only environment. No new hardware or FPGA compilation was performed during this organizational change.

---

> Entries below record the historical release state at the time of writing; pending/completed statements in those entries are not the current branch status.

## Altera Extended Decryption — reuse validated Basic encryption

- Verified that encryption RTL, wrapper, simulation testbench, Python and KAT inputs match `altera-basic`; QSF/SDC assignments match as well.
- Reuse the Basic SOF, implementation reports and successful hardware tests by reference rather than generating duplicate evidence. Preserve encryption sources and optional build scripts.
- New build, simulation and physical verification apply to Extended two-pass decryption only.

---

## Altera Extended Decryption — port preparation

**Branch:** `altera-extended-decryption`  
**Platform:** DE10-Lite / Altera MAX 10  
**Status:** Preparation only; no Altera Extended build or regression run yet.

- Based on the completed Basys3 Extended Decryption source, commit `aa100275eaf79c1341068565ded2e8314ff31991`.
- Reused the Altera Basic .gitignore, QSF/SDC assignments, encryption reset adapter, encryption wrapper testbench and encryption host script.
- Prepared matching Quartus Tcl build scripts and artifact folders. Preserved the two-pass wrapper and decryption-specific verification/host software.
- Replaced board-specific active documentation and removed old Basys3 build artifacts from this branch only. The original branch retains them.
- Pending: decryption RESET_N adaptation, testbench and host review, simulation, Quartus builds and physical verification.

---

## basys3-extended-decryption-v1.0 — 2026-12-01

**Branch:** `extended-decryption`

**Platform:** Digilent Basys3 — Xilinx Artix-7

**Release status:** FPGA implementation completed; physical hardware validation pending.

### Added

- Two-pass authenticated-decryption architecture.
- Multi-block ciphertext processing without a fixed message-length limit imposed by the wrapper.
- Dedicated verification and authorized plaintext-release passes.
- Authentication-based authorization of the release pass.
- Plaintext suppression during the verification pass.
- Block-by-block plaintext release during trusted replay.
- Extended wrapper-level testbenches.
- Full two-pass KAT testbench configured for all 1,089 supplied test vectors.
- Combined extended wrapper simulation script.
- Raspberry Pi two-pass transaction management.
- Automated positive and negative decryption test reporting.
- Hardware-independent Python protocol unit tests.
- Automated Vivado build scripts for both FPGA configurations.
- Timestamped implementation reports and programming bitstreams.
- SHA-256 bitstream checksum documentation.
- Binary-level encryption reproducibility analysis.
- Comparative engineering analysis of Basic, Performance, and Extended Decryption implementations.

### Changed

- Replaced the Basic decryption wrapper with `wrapper_decrypt_two_pass_draft.vhd`.
- Extended the decryption command and status register functionality.
- Adapted the decryption software to support verification and trusted replay.
- Updated directed and integration-level wrapper testbenches.
- Reorganized simulation documentation.
- Updated the main project README and supporting engineering documentation.

### Preserved

- Shared ASCON cryptographic package.
- ASCON round implementation.
- ASCON permutation engine.
- Encryption top-level RTL.
- Authenticated-decryption top-level RTL.
- Encryption communication wrapper.
- Basic encryption Python software.
- Basys3 XDC constraints and GPIO pin assignments.
- Existing KAT dataset.
- Single-core cryptographic architecture.

### Implementation Results

Both FPGA configurations were successfully synthesized, implemented, routed, and converted into programming bitstreams using Vivado 2024.1.

| Metric | Encryption | Extended Decryption |
|---|---:|---:|
| LUTs | 1,899 | 2,158 |
| Flip-flops | 2,425 | 2,446 |
| Occupied slices | 667 | 716 |
| Block RAM | 0 | 0 |
| DSP blocks | 0 | 0 |
| WNS | +2.052 ns | +2.595 ns |
| WHS | +0.021 ns | +0.026 ns |
| Target clock | 100 MHz | 100 MHz |
| Design rule violations | 0 | 0 |

Both implementations meet the user-specified timing constraints at the 100 MHz target frequency.

### Hardware Overhead Relative to Basic Decryption

| Resource | Additional Units | Relative Increase |
|---|---:|---:|
| LUTs | 89 | 4.30% |
| Flip-flops | 2 | 0.082% |
| Occupied slices | 32 | 4.68% |
| Block RAM | 0 | — |
| DSP blocks | 0 | — |

The extended architecture introduces multi-block authenticated-decryption functionality with a relatively small increase in hardware logic resources.

### Encryption Reproducibility

The Basic and Extended encryption implementations produced identical FPGA configuration payloads.

- Configuration payload size: 2,192,012 bytes.
- Direct byte-by-byte comparison: Passed.
- Configuration payload SHA-256 comparison: Passed.
- Complete bitstream files: Different due to header metadata.

Common configuration payload SHA-256:

```text
fee0f3b3a99c9b02a43b52dae9fadc40b440dc724c18c0da42713524342732a6
```

This result provides binary-level evidence of implementation reproducibility across the evaluated encryption builds.

### Verification

- Functional simulations completed during development by the project author.
- Python syntax validation passed.
- All six Python Mock protocol unit tests passed.
- Forty associated-data and ciphertext length combinations covered by protocol tests.
- Encryption and decryption synthesis completed.
- Encryption and decryption implementation completed.
- User-specified timing constraints met.
- Implementation design rule checks passed.
- Both bitstreams generated successfully.
- Bitstream file sizes verified and SHA-256 checksums recorded.
- Encryption configuration payload equality verified.

### Security Considerations

The extended decryption architecture operates under the Trusted Replay assumption.

The external controller must replay exactly the same transaction during the authorized release pass.

The FPGA does not independently enforce complete replay identity.

A final authentication failure during the second pass cannot retract plaintext that has already been released.

The implementation must not be interpreted as providing security against an adversarial replay controller.

### Known Limitations and Pending Work

- Physical programming and verification of the current Extended bitstreams.
- Raspberry Pi GPIO integration testing.
- Complete hardware KAT execution.
- Release-specific simulation transcript archiving.
- External interface timing characterization.
- End-to-end latency and throughput measurements.
- Physical power and energy measurements.
- Hardware-enforced replay integrity research.
- Portability to additional FPGA platforms.

### Build Artifacts

| Operation | Build ID |
|---|---|
| Encryption | 20261201_195154 |
| Extended Decryption | 20261201_201201 |

Detailed documentation:

- [RTL Architecture](../rtl/README.md)
- [Simulation and Verification](../simulation/README.md)
- [FPGA Constraints](../constraints/README.md)
- [Raspberry Pi Software](../software/README.md)
- [Build Automation](../scripts/README.md)
- [Implementation Reports](../reports/README.md)
- [Bitstream Documentation](../bitstreams/README.md)
- [Implementation Comparison](implementation_comparison.md)

---

# Change log / audit

- **Unchanged byte-for-byte**: common ASCON package, round, permutation; encryption and decryption top-level; selected functional testbenches; KAT vectors; XDC and Raspberry Pi scripts.
- **Edited**: wrapper_encrypt.vhd and wrapper_decrypt.vhd: only external performance counter machinery removed.
- **Moved to archive**: original wrappers and counter-dependent encryption testbenches.
- **Added**: separate basic compile/run scripts and explanatory README.
- **Removed from active RTL**: duplicate common modules previously under rtl/encryption/.

Original `baseline-v1.0` archive remains untouched.

## Restored original exhaustive encryption testbench
- Restored `simulation/encryption/tb_wrapper_v2_full.vhd` and `run_v2_full.do` byte-for-byte from baseline-v1.0.
- Moved reduced testbench and run script to `archive/reduced_testbench/`.
- Full original testbench enumerates 1089 KAT cases; execution on simplified wrapper remains to be verified.
