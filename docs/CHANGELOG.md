## Altera Basic functional hardware verification — archive 2026-12-20

**Branch:** `altera-basic`

**Status:** Both Basic KEY0 reference configurations passed full hardware KAT regressions on DE10-Lite with Raspberry Pi 5 at 50 MHz.

- Operator confirmed final encryption SOF `20261217_152102` and decryption SOF `20261217_152459` were used. Subsequent local SHA-256 checks matched both archived references; decryption Programmer screenshot showed 100% Successful and matching Checksum/Usercode `0050A265`. No historical encryption screenshot was available.
- Encryption: 1,089/1,089 full regression, 11 additional smoke executions.
- Decryption: 561 valid-TAG and 561 corrupted-TAG full-regression executions, 22 additional smoke executions.
- Total: 2,211 full-regression executions (2,244 including repeated smoke tests), zero failures in all seven original reports.
- Archived all seven unmodified logs under the respective `reports/*/hardware/` directories; verified KAT coverage, detailed decryption records, summaries and byte-for-byte archive identities.
- The host-generated October 6 timestamps in the detailed decryption logs precede the December 17 builds; original log timestamps were preserved and the discrepancy recorded. Build association is operator-confirmed, not embedded in the logs.
- No RTL, Python, QSF/SDC, build script, reference SOF or native Quartus report changes were required. Only archived hardware evidence and documentation were added/updated.
- Updated wrapper simulation regressions, full external interface electrical/timing/CDC and reset-release analysis, and physical power measurement remain pending. Functional test success is not complete engineering or security sign-off.

See [hardware results](../reports/README.md#hardware-verification) for test counts, logs, hashes and provenance.

---

The following entries describe historical milestones and their status at the time.

## DE10-Lite KEY0 reset adaptation and rebuilt references — 2026-12-17

**Branch:** `altera-basic`

**Status:** Both clean-source KEY0 reference builds complete; updated simulation regressions and physical verification pending.

- Changed both wrapper ports to active-low `RESET_N` and added the internal inversion `RESET <= not RESET_N;`, preserving the original active-high reset logic.
- Both QSF files assign RESET_N to onboard KEY0, package pin B8, using 3.3 V Schmitt Trigger. No additional reset synchronizer was implemented; the original reset release approach and its limitations are retained.
- Adapted the three wrapper testbenches to invert their original reset stimulus, and the three Python scripts to identify the DE10-Lite/KEY0 (including 50 MHz in the decryption test and report). BCM pins, transaction protocol, SDC and TCL are unchanged.
- Common ASCON package, round, permutation and AEAD core RTL remain unchanged.
- Encryption reference: `20261217_152102`, source `8dda83dae8b0473432127f2627d28d6c9606a6ce`, 3,369 LEs, 2,425 registers, 109.33 MHz Fmax, 151.52 mW estimated thermal power.
- Decryption reference: `20261217_152459`, source `d3b7c7bad617e6a7768806800691c99e0514b0a6`, 3,644 LEs, 2,444 registers, 79.88 MHz Fmax, 152.12 mW estimated thermal power.
- Both compilations completed with zero errors; the internal reported timing at 50 MHz is positive. Power confidence is low. GPIO electrical warning 169177, incomplete interface timing constraints, reset release and CDC review remain open.
- Both clean builds generated all required reports and SOFs; hashes are documented in [bitstreams](../bitstreams/README.md).
- The December 16 reference artifacts are superseded by these KEY0 builds; preserve the prior references in Git history rather than duplicate them in the active artifact tree.

See [reports](../reports/README.md), [constraints](../constraints/README.md), and [simulation](../simulation/README.md).

---

All entries below describe historical milestones, including the pre-KEY0 reference builds.

## DE10-Lite Basic decryption reference build — 2026-12-16

**Branch:** `altera-basic`

**Status:** Clean-source reference builds of both encryption and decryption completed. Hardware verification pending.

- Manually compiled and reviewed Basic decryption in Quartus using the inherited common RTL and the same external wrapper pin assignments as encryption.
- Added `constraints/de10_lite_decrypt.qsf` and `constraints/de10_lite_decrypt.sdc` and adapted `scripts/build_decrypt.tcl` from the working Quartus encryption flow.
- Decryption reference build: `20261216_180843`, source commit `5eeefbefdbbd06517bcfeaffe1309488439f8cfb`.
- Decryption fitted utilization: 3,642 LEs, 2,444 registers, 26 pins; no dedicated RAM, multiplier or PLL usage.
- Decryption native Fmax: 78.25 MHz. Reported worst setup and hold slack: +7.220 ns and +0.147 ns at the 50 MHz target.
- Decryption estimated thermal power: 145.95 mW (low confidence).
- Reference SOF SHA-256: `a915838de10f708ca2f83d731e0038d30f12893aa8c2b984dc31b7243bbe03f5`.
- Trial `20261216_180407` was built with staged but uncommitted inputs; archived locally outside the active repository. The subsequent reference build used a clean committed source tree and produced identical reported resource, timing and power metrics. Full SOF hashes differ; internal configuration payload equality is not established.
- Preserved the encryption reference build (`20261216_164705`) and all Basic RTL, testbench and Python code.
- Updated the existing documentation to cover both directions with one active reference build per direction.

Remaining work: verify GPIO electrical conditions, JP1 physical numbering, bundled-data timing, reset and CDC; program each SOF; execute positive and negative Raspberry Pi hardware verification. Do not treat a successful compilation as hardware sign-off.

See [reference results](../reports/README.md) and [bitstream documentation](../bitstreams/README.md).

---

The following earlier entries are historical milestones; their pending items describe their status at the time, not the current status.

## DE10-Lite Basic encryption reference build — 2026-12-16

**Branch:** `altera-basic`

**Status:** Clean-source reference build completed; hardware verification pending.

- Reference build: `20261216_164705`, source commit `3626e78e135cc16ce6e56c972ebd2f03eec4bffb`.
- Quartus Prime Lite 25.1std.0; MAX 10 `10M50DAF484C7G`; 50 MHz target.
- Verified post-fit resource use: 3,360 LEs (6.75%), 2,425 registers and 26 user pins.
- Worst reported setup and hold slack: +9.554 ns and +0.147 ns.
- Total estimated thermal power: 143.94 mW, low estimation confidence.
- Repeated the trial build from a clean committed source tree; observed matching reported utilization, internal timing and power.
- Verified SHA-256 of the reference SOF: `85df17a0a382301c49ae0053b4854cbbdad2e1b1d3bbd6bc65bb39934257dda7`.
- Full SOF hashes differ between builds; no internal payload equivalence claimed.
- Replaced the active trial artifacts with the clean-source reference; the trial remains in [Git history](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/commit/3626e78e135cc16ce6e56c972ebd2f03eec4bffb).
- External interface electrical/CDC/reset review, physical encryption KATs, and Altera decryption remain pending.

See [reference reports](../reports/README.md) and [bitstream documentation](../bitstreams/README.md).

---

## DE10-Lite Basic encryption port — 2026-12-16 (trial milestone)

**Branch:** `altera-basic`

**Platform:** Terasic DE10-Lite — Altera MAX 10, `10M50DAF484C7G`

**Status:** Automated encryption trial build completed. No new release tag or hardware validation is claimed.

### Added / Changed

- Encryption-specific QSF and SDC for the 50 MHz board clock, package-pin assignments, I/O settings and initial strobe synchronization constraints.
- Quartus Tcl build automation replacing the encryption Vivado script on this branch.
- Timestamped encryption reports, power and timing console logs, and SOF artifact (`20261216_160616`).
- Documentation for Quartus, TimeQuest, MAX 10 resources and planned Raspberry Pi interface.
- Active Xilinx constraints and archived Xilinx binary/report files removed from the Altera working tree; the original Xilinx branches preserve the comparison history.

### Preserved

- Basic common RTL, encryption/decryption cores and wrappers.
- Functional testbenches, KAT dataset and Python GPIO test scripts.
- Historical Basys3 development records below.

### Pending

- Review trial reports and electrical warning 169177; verify physical GPIO mapping, bundled-data timing and reset.
- Commit reviewed build inputs and regenerate a clean-source reference build.
- Program and verify encryption on DE10-Lite, including the full supported KAT dataset.
- Adapt decryption build and constraints and execute positive and negative hardware verification.
- Record representative power activity and cross-platform performance comparisons.

The trial metadata records base commit `d49288115ff5f49844abe837b06cb3a687f7ba98` with modified/untracked build inputs. A local snapshot preserves the actual input files. This is not an exact clean-commit reference build.

See [current Altera reports](../reports/README.md) and [build instructions](../scripts/README.md).

---

# Historical Basys3 development records

The following entries preserve the original project history. Their build and release status, relative links and verification statements describe those earlier branches at the time of writing, not the current Altera port.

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
- `implementation_comparison.md` (historical Extended Decryption branch document)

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
