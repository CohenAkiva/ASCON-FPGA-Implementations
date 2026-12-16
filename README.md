# ASCON FPGA Implementations — Basic (Altera MAX 10)

## 1. Project Overview

This project presents a hardware implementation of the ASCON-AEAD128 authenticated encryption algorithm as part of a final-year engineering project.

The main objective is to design, implement, verify, and evaluate ASCON on different FPGA platforms, examining hardware resource utilization, timing performance, power consumption, and architectural trade-offs.

The `altera-basic` branch ports the Basic reference RTL from the Xilinx Basys3 `basic` branch to the Terasic DE10-Lite. The current milestone is successful automated encryption and decryption reference builds in Quartus, each generated from a clean committed source tree. Physical hardware verification remains pending. The Xilinx reference branches remain the historical comparison baseline.

## 2. Project Objectives

- Implement ASCON authenticated encryption and decryption in VHDL.
- Verify algorithm correctness using official Known Answer Tests (KATs).
- Implement a reusable permutation engine supporting p8 and p12.
- Establish communication between an FPGA and a Raspberry Pi.
- Evaluate hardware resource utilization, timing, and estimated power consumption.
- Establish a reproducible baseline for future architectural improvements and FPGA platforms.

## 3. Basic Implementation

The Basic version includes:

- ASCON round transformation.
- Iterative permutation engine.
- Authenticated encryption core.
- Authenticated decryption core.
- Independent encryption and decryption wrappers.
- GPIO-based communication with Raspberry Pi 5.
- Functional and negative testbenches.
- Python hardware verification scripts.
- Automated Quartus encryption and decryption build and reporting scripts.

This version does not include dedicated hardware performance counters.

The encryption wrapper supports multi-block messages. The Basic decryption wrapper supports multi-block associated data and ciphertext lengths of up to 16 bytes per authenticated transaction.

Plaintext is made available through the decryption wrapper only after successful authentication.

Extended authenticated decryption is developed separately in the `extended-decryption` branch.

## 4. Hardware and Development Environment

| Parameter | Configuration |
|---|---|
| FPGA board | Terasic DE10-Lite |
| FPGA family | Altera MAX 10 |
| FPGA device | 10M50DAF484C7G |
| Hardware description language | VHDL (existing VHDL-2008 simulation flow) |
| Synthesis and implementation | Quartus Prime Lite 25.1std.0 Build 1129 |
| Simulation | ModelSim |
| Target clock frequency | 50 MHz |
| Clock period | 20 ns |
| External controller | Raspberry Pi 5 |
| Communication interface | GPIO through JP1 (planned; wiring pending) |
| Host programming language | Python 3 |

## 5. System Architecture

```text
Raspberry Pi 5
      |
      | GPIO / JP1 (planned)
      |
FPGA Wrapper
      |
      +-- Register Interface
      +-- Communication Control
      +-- Input / Output Registers
      +-- Transaction Control
      |
ASCON AEAD Core
      |
ASCON_PERMUTATION
      |
ASCON_ROUND
```

The encryption and decryption implementations share the same round transformation, permutation engine, and common VHDL package.

Each implementation uses a dedicated AEAD core and wrapper.

Encryption and decryption must be built separately because both wrappers use the entity name `wrapper`.

## 6. Repository Structure

```text
ASCON-FPGA-Implementations/
|
|-- README.md
|
|-- rtl/
|   |-- README.md
|   |-- common/
|   |-- encryption/
|   |-- decryption/
|   +-- interfaces/
|
|-- simulation/
|   |-- README.md
|   |-- encryption/
|   +-- decryption/
|
|-- software/
|   |-- README.md
|   |-- encryption/
|   +-- decryption/
|
|-- constraints/
|   |-- README.md
|   |-- de10_lite_encrypt.qsf
|   |-- de10_lite_encrypt.sdc
|   |-- de10_lite_decrypt.qsf
|   +-- de10_lite_decrypt.sdc
|
|-- scripts/
|   |-- README.md
|   |-- build_encrypt.tcl
|   +-- build_decrypt.tcl
|
|-- reports/
|   |-- README.md
|   |-- encryption/
|   |   +-- 20261216_164705/
|   +-- decryption/
|       +-- 20261216_180843/
|
|-- bitstreams/
|   |-- README.md
|   |-- encryption/
|   |   +-- 20261216_164705/
|   +-- decryption/
|       +-- 20261216_180843/
|
|-- verification/
|   +-- KAT/
|
+-- docs/
```

## 7. Functional Verification

The inherited Basic RTL passed five ModelSim simulation suites on November 24, 2026. These are historical functional results, not new Quartus or DE10-Lite test runs. The port retains the Basic RTL and testbenches.

| Simulation | Status |
|---|---|
| Encryption wrapper — full KAT verification | PASS |
| Decryption core — KAT verification | PASS |
| Decryption core — negative verification | PASS |
| Decryption wrapper — integration tests | PASS |
| Decryption wrapper — additional tests | PASS |

The verification environment covers:

- Official Known Answer Tests.
- Empty messages.
- Partial and full data blocks.
- Associated data processing.
- Authentication tag verification.
- Invalid authentication tags.
- Modified ciphertext and associated data.
- Consecutive transactions.
- Reset behavior.
- Invalid block length handling.

The decryption core and wrapper are verified separately because the Basic wrapper imposes additional message-length restrictions.

See [Simulation Documentation](simulation/README.md) for testbench descriptions and execution instructions.

## 8. FPGA Implementation Results

Both Basic configurations were compiled on December 16, 2026, using Quartus Prime Lite 25.1std.0. The active reference builds are:

| Direction | Build ID | Source commit |
|---|---|---|
| Encryption | 20261216_164705 | `3626e78e135cc16ce6e56c972ebd2f03eec4bffb` |
| Decryption | 20261216_180843 | `5eeefbefdbbd06517bcfeaffe1309488439f8cfb` |

The respective working trees were clean at build start. Earlier trial builds are not duplicated in the active artifact directories. The encryption and decryption builds use the same shared Basic RTL, the same 50 MHz constraint and the same external port/pin mapping.

### Resource Utilization

| Resource | Encryption | Decryption |
|---|---:|---:|
| Logic elements (LEs) | 3,360 / 49,760 (6.75%) | 3,642 / 49,760 (7.32%) |
| Combinational functions | 2,700 | 2,977 |
| Registers | 2,425 | 2,444 |
| User I/O pins | 26 | 26 |
| Embedded memory bits | 0 | 0 |
| Embedded multipliers / PLLs | 0 / 0 | 0 / 0 |

The decryption wrapper and core together require 282 more fitted LEs (+8.39%) and 19 more registers (+0.78%). Do not equate MAX 10 LEs with Artix-7 Slice LUTs when comparing devices.

### Timing Performance

| Metric | Encryption | Decryption |
|---|---:|---:|
| Constrained clock | 50 MHz (20 ns) | 50 MHz (20 ns) |
| Worst reported setup slack | +9.554 ns | +7.220 ns |
| Worst reported hold slack | +0.147 ns | +0.147 ns |
| Reported setup TNS | 0.000 ns | 0.000 ns |
| Native TimeQuest Fmax (slow 85°C) | 95.73 MHz | 78.25 MHz |

Both builds meet the reported internal constrained timing at the 50 MHz target. Fmax is a model-based result for eligible clock paths, not a measured or guaranteed operating frequency. External timing, CDC and electrical review remain open.

### Estimated Power Consumption

| Metric | Encryption | Decryption |
|---|---:|---:|
| Total thermal power | 143.94 mW | 145.95 mW |
| Core static | 90.15 mW | 90.16 mW |
| Core dynamic | 26.88 mW | 28.89 mW |
| I/O | 26.91 mW | 26.91 mW |
| Estimation confidence | Low | Low |

These are Power Analyzer estimates, not measured board power. Insufficient user-provided switching activity limits confidence in both results.

### Design Checks and Limitations

Compilation and report generation succeeded for both directions. Review unresolved I/O electrical requirements, bundled-data timing, CDC and reset behavior before connecting the hardware. No ASCON test on the DE10-Lite or Raspberry Pi interface is claimed to have passed yet.

See [Implementation Reports](reports/README.md) for provenance, full corner-specific timing, artifact hashes, and reproducibility notes.

## 9. Automated FPGA Build

Run the appropriate script from the repository root, with Quartus and Git available on PATH:

```cmd
quartus_sh -t scripts/build_encrypt.tcl
quartus_sh -t scripts/build_decrypt.tcl
```

Each script creates a fresh direction-specific Quartus project outside the repository, records Git metadata, snapshots the actual input files, compiles the design, runs Power Analyzer and extra Timing Analyzer reports, and copies the reports and SOF into matching timestamped directories.

No pre-created Quartus GUI project is required. Both scripts work with the Altera branch. Commit the intended inputs before generating reference outputs.

See [Build Automation Documentation](scripts/README.md) for complete instructions.

## 10. Raspberry Pi Hardware Verification

Python scripts are provided for GPIO communication, encryption verification, authenticated decryption verification, and KAT-based hardware testing.

The software uses the `gpiozero` library with the LGPIO pin factory for Raspberry Pi 5 compatibility.

Physical ASCON verification on the DE10-Lite remains pending. The earlier Basys3 hardware results do not constitute MAX 10 verification. Check the electrical interface, reset arrangement and physical connector mapping before connecting the boards.

See:

- [Software Documentation](software/README.md)
- [FPGA Constraints and Pin Mapping](constraints/README.md)
- [Bitstream Documentation](bitstreams/README.md)

## 11. Project Variants

| Branch | Purpose |
|---|---|
| `main` | General project documentation and overview |
| `basic` | Xilinx Basys3 reference encryption and authenticated decryption implementation |
| `altera-basic` | DE10-Lite port of the Basic implementation (in progress) |
| `performance` | Implementation with hardware performance monitoring |
| `extended-decryption` | Two-pass authenticated decryption for multi-block ciphertext |

The Basic architecture serves as the reference for evaluating the resource and timing overhead of subsequent implementations.

## 12. Current Verification Status

| Development stage | Status |
|---|---|
| Basic RTL and functional simulation | Inherited; five historical suites passed |
| Negative authentication testing | Inherited simulation results |
| Python test scripts | Inherited; DE10-Lite adaptation/validation pending |
| Altera encryption and decryption analysis, synthesis and fitting | Completed |
| Altera encryption and decryption SOF generation | Confirmed locally |
| Internal constrained timing at 50 MHz | Passed for reported paths |
| Automated report generation | Completed; review pending |
| Clean committed-source reference builds | Completed — ENC `20261216_164705`, DEC `20261216_180843` |
| External timing, CDC and electrical review | Pending |
| Altera encryption programming and hardware KAT verification | Pending |
| Altera decryption programming and positive/negative hardware KAT verification | Pending |
| Physical power measurements | Pending |

## 13. Future Development

Planned development includes:

- Validate the DE10-Lite interface and execute encryption hardware KATs.
- Verify Basic decryption and rejection of invalid authentication tags in hardware.
- Hardware-based latency and cycle-count measurement.
- Throughput and efficiency analysis.
- Extended authenticated decryption using a two-pass architecture.
- High-fanout control signal optimization.
- Critical path optimization.
- Improved power estimation using switching activity.
- Physical hardware verification.
- Implementation on additional FPGA platforms.
- Cross-platform resource and performance comparison.

## 14. Documentation

| Document | Description |
|---|---|
| [RTL](rtl/README.md) | Hardware architecture and module hierarchy |
| [Simulation](simulation/README.md) | Functional verification and testbenches |
| [Software](software/README.md) | Raspberry Pi communication and Python tests |
| [Constraints](constraints/README.md) | FPGA pin mapping and timing constraints |
| [Scripts](scripts/README.md) | Automated Quartus build process |
| [Reports](reports/README.md) | Detailed implementation results |
| [Bitstreams](bitstreams/README.md) | FPGA programming and verification instructions |

## 15. Reference Standard

NIST SP 800-232 — Ascon-Based Lightweight Cryptography Standards for Constrained Devices.

https://doi.org/10.6028/NIST.SP.800-232

---

**Altera Basic Port — Final-Year Engineering Project**
