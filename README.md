# ASCON FPGA Implementations — Extended Decryption

![Language](https://img.shields.io/badge/HDL-VHDL--2008-blue)
![FPGA](https://img.shields.io/badge/FPGA-Artix--7-red)
![Board](https://img.shields.io/badge/Board-Basys3-orange)
![Vivado](https://img.shields.io/badge/Vivado-2024.1-purple)
![Clock](https://img.shields.io/badge/Target%20Clock-100%20MHz-blue)
![Architecture](https://img.shields.io/badge/Architecture-Two--Pass-teal)
![Implementation](https://img.shields.io/badge/Implementation-Completed-green)
![Hardware Validation](https://img.shields.io/badge/Hardware%20Validation-Pending-yellow)

## 1. Project Overview

This repository is part of an engineering final project focused on the design, implementation, verification, and comparative evaluation of the ASCON lightweight authenticated-encryption algorithm on FPGA platforms.

The project investigates hardware architectures for authenticated encryption and decryption, with particular emphasis on:

- Functional correctness.
- Hardware resource efficiency.
- Timing performance.
- Authentication and plaintext-release mechanisms.
- Hardware–software communication.
- Implementation reproducibility.
- Architectural trade-offs.
- Future portability across FPGA platforms.

The current implementation targets the Digilent Basys3 development board, based on the Xilinx Artix-7 FPGA family.

The long-term objective is to evaluate ASCON implementations across multiple FPGA platforms and hardware architectures under consistent engineering and verification conditions.

## 2. Extended Decryption Branch

This branch extends the Basic ASCON implementation by introducing a two-pass authenticated-decryption architecture.

The primary objective is to remove the fixed single-block ciphertext limitation of the Basic decryption wrapper without introducing a message-sized plaintext buffer inside the FPGA.

The extended architecture supports multi-block ciphertext processing while preventing plaintext release during the initial authentication pass.

The main architectural characteristics are:

- Preservation of the shared ASCON cryptographic RTL.
- Preservation of the original encryption implementation.
- Reuse of a single authenticated-decryption core.
- Two-pass processing of the encrypted transaction.
- Authentication before authorized plaintext release.
- Block-by-block plaintext release during the second pass.
- No fixed message-length limit imposed by a message-sized wrapper buffer.
- No additional Block RAM or DSP utilization.
- Compatibility with the existing Basys3 GPIO interface.

The implementation operates under an explicit **Trusted Replay assumption**, described in Section 7.

## 3. Implementation Variants

The repository maintains three principal implementation variants.

| Branch | Purpose |
|---|---|
| `basic` | Reference implementation focused on functional operation and hardware resource efficiency |
| `performance` | Extended instrumentation for hardware cycle-count measurements and performance evaluation |
| `extended-decryption` | Two-pass authenticated decryption supporting multi-block ciphertext transactions |

### Architectural Comparison

| Feature | Basic | Performance | Extended Decryption |
|---|---|---|---|
| ASCON encryption | Yes | Yes | Yes |
| ASCON authenticated decryption | Yes | Yes | Yes |
| Shared cryptographic RTL | Yes | Yes | Yes |
| Maximum ciphertext length imposed by decryption wrapper | 16 bytes | 16 bytes | No fixed wrapper-imposed limit |
| Decryption processing passes | 1 | 1 | 2 |
| Hardware cycle counters | No | Yes | No |
| Authentication before authorized plaintext release | Yes | Yes | Yes, under Trusted Replay |
| Message-sized FPGA plaintext buffer | No | No | No |
| Trusted Replay requirement | No | No | Yes |

The Extended Decryption implementation is derived from the Basic architecture rather than the Performance architecture.

This design choice isolates the resource overhead associated with the extended decryption mechanism from the overhead associated with performance instrumentation.

## 4. Target Platform and Development Environment

| Parameter | Configuration |
|---|---|
| Development board | Digilent Basys3 |
| FPGA family | Xilinx Artix-7 |
| FPGA device | XC7A35T |
| FPGA part | xc7a35tcpg236-1 |
| Hardware description language | VHDL-2008 |
| FPGA development environment | AMD Vivado 2024.1 |
| Functional simulation environment | ModelSim |
| Target clock frequency | 100 MHz |
| Clock period | 10 ns |
| External controller | Raspberry Pi 5 |
| Hardware communication | GPIO through PMOD connectors |
| Host programming language | Python 3 |
| Build automation | Tcl |
| Version control | Git and GitHub |

## 5. System Architecture

The system consists of an external host controller, a byte-oriented FPGA communication interface, an ASCON cryptographic core, and a shared permutation engine.

```text
+--------------------------------------+
|            Raspberry Pi 5            |
|                                      |
|   Python Software / KAT Execution    |
|   Transaction and Replay Management  |
+------------------+-------------------+
                   |
                   | GPIO / PMOD
                   | Address, Data, Control
                   |
+------------------v-------------------+
|              Basys3 FPGA             |
|                                      |
|  +--------------------------------+  |
|  |       Communication Wrapper    |  |
|  |                                |  |
|  |  Register Interface            |  |
|  |  Control FSM                   |  |
|  |  GPIO Synchronization          |  |
|  |  Authentication / Release Logic|  |
|  +---------------+----------------+  |
|                  |                   |
|  +---------------v----------------+  |
|  |       ASCON Top-Level Core     |  |
|  |                                |  |
|  |  Encryption or Decryption      |  |
|  |  Initialization                |  |
|  |  Associated Data Processing    |  |
|  |  Message Processing            |  |
|  |  Finalization                  |  |
|  +---------------+----------------+  |
|                  |                   |
|  +---------------v----------------+  |
|  |       ASCON Permutation        |  |
|  |                                |  |
|  |  320-bit Internal State        |  |
|  |  Iterative Round Processing    |  |
|  |  8-Round / 12-Round Operation  |  |
|  +---------------+----------------+  |
|                  |                   |
|  +---------------v----------------+  |
|  |          ASCON Round           |  |
|  |                                |  |
|  |  Constant Addition             |  |
|  |  Substitution Layer            |  |
|  |  Linear Diffusion Layer        |  |
|  +--------------------------------+  |
+--------------------------------------+
```

Encryption and decryption are implemented as separate FPGA configurations.

Both implementations reuse the same shared permutation and round-processing RTL.

## 6. Two-Pass Authenticated-Decryption Architecture

### 6.1 Motivation

Authenticated decryption requires verification of the authentication tag before plaintext can be considered authentic.

For multi-block messages, the authentication result becomes available only after the complete transaction has been processed.

A conventional authentication-before-release architecture may therefore require storage of the complete decrypted message until authentication is completed.

Such a buffer increases hardware memory requirements as the supported message length increases.

The Extended Decryption architecture addresses this limitation by processing the transaction twice.

### 6.2 Pass 1 — Authentication

During the first pass:

1. The ASCON decryption core is initialized.
2. Associated data is processed.
3. All ciphertext blocks are processed.
4. External plaintext access remains disabled.
5. The authentication tag is verified.
6. The wrapper records the authentication result.

If authentication fails, the release pass is not authorized.

### 6.3 Pass 2 — Authorized Plaintext Release

Following successful authentication:

1. The ASCON decryption core is reinitialized.
2. The trusted host replays the same transaction.
3. Associated data is processed again.
4. Ciphertext blocks are processed again.
5. Plaintext is released block by block.
6. The final authentication result is checked again.

The same cryptographic core is reused for both passes.

### 6.4 Processing Flow

```text
          Encrypted Transaction
                    |
                    v
        +-----------------------+
        | Pass 1: Verification  |
        |                       |
        | Process complete AD   |
        | Process ciphertext    |
        | Suppress plaintext    |
        | Verify final TAG      |
        +-----------+-----------+
                    |
                    v
             Authentication
                Successful?
               /           \
             No             Yes
             |               |
             v               v
       +-----------+   +-----------------------+
       | Reject    |   | Pass 2: Trusted Replay|
       | No output |   |                       |
       +-----------+   | Reinitialize core     |
                       | Replay identical data |
                       | Release plaintext     |
                       | Check final TAG       |
                       +-----------+-----------+
                                   |
                                   v
                           Released Plaintext
```

### 6.5 Architectural Trade-Off

The two-pass mechanism trades additional processing time and host communication for reduced FPGA memory requirements.

Instead of storing the entire plaintext message inside the FPGA, the implementation relies on the trusted host to retain and replay the transaction.

The hardware memory requirement does not grow proportionally with the complete ciphertext length.

The architecture does not require two independent ASCON decryption engines.

The actual end-to-end latency and throughput overhead remain subjects for future physical measurement.

## 7. Security Model and Trusted Replay Assumption

The Extended Decryption implementation operates under a Trusted Replay assumption.

The external host is responsible for ensuring that both processing passes use exactly the same:

- Cryptographic key.
- Nonce.
- Associated data.
- Ciphertext.
- Authentication tag.
- Block ordering.
- Block lengths.
- Transaction control metadata.

The first pass authenticates the complete transaction before the second pass is authorized.

However, the FPGA wrapper does not independently enforce complete identity between the first-pass and second-pass inputs.

Consequently, a modified second-pass transaction may cause plaintext to be released before a subsequent authentication failure is detected.

The final authentication check cannot retract plaintext that has already been released.

Therefore:

- The external replay controller must be trusted.
- Replay data must remain unchanged between passes.
- The architecture must not be interpreted as secure against an adversarial replay controller.
- Successful functional verification does not constitute a complete cryptographic security assessment.

Future research may investigate hardware-enforced replay integrity and alternative authentication-before-release architectures.

## 8. Repository Structure

```text
ASCON-FPGA-Implementations/
|
+-- README.md
+-- .gitignore
|
+-- rtl/
|   +-- README.md
|   +-- common/
|   |   +-- ascon_pack.vhd
|   |   +-- ASCON_ROUND.vhd
|   |   +-- ASCON_PERMUTATION.vhd
|   +-- encryption/
|   |   +-- ASCON_TOP_LEVEL.vhd
|   +-- decryption/
|   |   +-- ASCON_DECRYPT_TOP_LEVEL.vhd
|   +-- interfaces/
|       +-- wrapper_encrypt.vhd
|       +-- wrapper_decrypt_two_pass_draft.vhd
|
+-- simulation/
|   +-- README.md
|   +-- encryption/
|   +-- decryption/
|
+-- constraints/
|   +-- README.md
|   +-- basys3_encrypt.xdc
|   +-- basys3_decrypt.xdc
|
+-- software/
|   +-- README.md
|   +-- encryption/
|   +-- decryption/
|   +-- tests/
|
+-- scripts/
|   +-- README.md
|   +-- build_encrypt.tcl
|   +-- build_decrypt.tcl
|
+-- reports/
|   +-- README.md
|   +-- encryption/
|   +-- decryption/
|
+-- bitstreams/
|   +-- README.md
|   +-- encryption/
|   +-- decryption/
|
+-- verification/
|   +-- KAT/
|
+-- docs/
    +-- CHANGELOG.md
    +-- FULL_KAT_TESTBENCH_FIX.md
    +-- implementation_comparison.md
```

The encryption and decryption wrappers retain the same top-level entity name, `wrapper`.

They must therefore be compiled in separate simulation libraries or separate FPGA projects.

## 9. RTL Organization

### Shared Cryptographic Components

| File | Responsibility |
|---|---|
| `ascon_pack.vhd` | Shared types, constants, and cryptographic functions |
| `ASCON_ROUND.vhd` | Combinational implementation of an ASCON round |
| `ASCON_PERMUTATION.vhd` | Iterative permutation engine |

### Cryptographic Top-Level Components

| File | Responsibility |
|---|---|
| `ASCON_TOP_LEVEL.vhd` | Authenticated-encryption processing |
| `ASCON_DECRYPT_TOP_LEVEL.vhd` | Authenticated-decryption processing and tag verification |

### External Communication Wrappers

| File | Responsibility |
|---|---|
| `wrapper_encrypt.vhd` | Encryption register interface and transaction control |
| `wrapper_decrypt_two_pass_draft.vhd` | Extended decryption register interface, authentication control, and plaintext-release management |

The Extended Decryption branch preserves the shared cryptographic components and encryption RTL from the Basic implementation.

The principal hardware modification is concentrated in the decryption wrapper.

Further architectural details are available in the [RTL Architecture Documentation](rtl/README.md).

## 10. FPGA Implementation Results

Both FPGA configurations were successfully synthesized, implemented, routed, and converted into programming bitstreams using Vivado 2024.1.

### 10.1 Build Identification

| Parameter | Encryption | Extended Decryption |
|---|---|---|
| Build ID | 20261201_195154 | 20261201_201201 |
| Vivado project | ASCON_Extended_Encryption | ASCON_Extended_Decryption |
| Target frequency | 100 MHz | 100 MHz |
| Synthesis | Completed | Completed |
| Implementation | Completed | Completed |
| Bitstream generation | Completed | Completed |

### 10.2 Post-Implementation Resource Utilization

| Resource | Encryption | Extended Decryption |
|---|---:|---:|
| Slice LUTs | 1,899 | 2,158 |
| Slice registers | 2,425 | 2,446 |
| Occupied slices | 667 | 716 |
| Block RAM | 0 | 0 |
| DSP blocks | 0 | 0 |
| Bonded IOBs | 26 | 26 |

### 10.3 Resource Utilization Relative to Device Capacity

| Resource | Available | Encryption | Extended Decryption |
|---|---:|---:|---:|
| LUTs | 20,800 | 9.13% | 10.38% |
| Flip-flops | 41,600 | 5.83% | 5.88% |
| Block RAM tiles | 50 | 0% | 0% |
| DSP blocks | 90 | 0% | 0% |

Absolute occupied slice counts are used for architectural comparisons.

A discrepancy concerning available slice counts in the Vivado utilization reports is documented separately in the implementation reports.

### 10.4 Post-Route Timing Results

| Metric | Encryption | Extended Decryption |
|---|---:|---:|
| Target clock period | 10 ns | 10 ns |
| Worst Negative Slack (WNS) | +2.052 ns | +2.595 ns |
| Total Negative Slack (TNS) | 0 ns | 0 ns |
| Worst Hold Slack (WHS) | +0.021 ns | +0.026 ns |
| Total Hold Slack (THS) | 0 ns | 0 ns |
| Worst Pulse Width Slack | +4.500 ns | +4.500 ns |
| Estimated maximum frequency | 125.82 MHz | 135.04 MHz |
| User-specified timing constraints | Met | Met |
| Design rule violations | 0 | 0 |

The estimated maximum frequencies are derived from the post-route setup slack at the 100 MHz target frequency.

These estimates are not independently validated operating frequencies.

External GPIO interface timing remains subject to further verification.

### 10.5 Estimated On-Chip Power

| Metric | Encryption | Extended Decryption |
|---|---:|---:|
| Total on-chip power | 112 mW | 120 mW |
| Static power | 72 mW | 72 mW |
| Dynamic power | 40 mW | 48 mW |

These values are Vivado estimates with low confidence due to the absence of representative simulation-derived switching activity.

They should not be interpreted as physical power measurements.

## 11. Comparative Engineering Analysis

### 11.1 Encryption Implementations

| Metric | Basic | Performance | Extended |
|---|---:|---:|---:|
| LUTs | 1,899 | 1,956 | 1,899 |
| Flip-flops | 2,425 | 2,521 | 2,425 |
| Occupied slices | 667 | 686 | 667 |
| WNS (ns) | 2.052 | 2.533 | 2.052 |
| WHS (ns) | 0.021 | 0.009 | 0.021 |
| Estimated Fmax (MHz) | 125.82 | 133.92 | 125.82 |
| Estimated power (mW) | 112 | 112 | 112 |

The Extended encryption implementation reproduces the Basic encryption implementation results.

### 11.2 Decryption Implementations

| Metric | Basic | Performance | Extended |
|---|---:|---:|---:|
| LUTs | 2,069 | 2,132 | 2,158 |
| Flip-flops | 2,444 | 2,540 | 2,446 |
| Occupied slices | 684 | 733 | 716 |
| WNS (ns) | 2.868 | 2.543 | 2.595 |
| WHS (ns) | 0.034 | 0.011 | 0.026 |
| Estimated Fmax (MHz) | 140.21 | 134.10 | 135.04 |
| Estimated power (mW) | 119 | 120 | 120 |

### 11.3 Two-Pass Hardware Overhead

The incremental hardware overhead of the Extended Decryption architecture is evaluated relative to Basic Decryption.

| Resource | Basic | Extended | Difference | Relative Overhead |
|---|---:|---:|---:|---:|
| LUTs | 2,069 | 2,158 | +89 | +4.30% |
| Flip-flops | 2,444 | 2,446 | +2 | +0.082% |
| Occupied slices | 684 | 716 | +32 | +4.68% |
| Block RAM | 0 | 0 | 0 | — |
| DSP blocks | 0 | 0 | 0 | — |

The extended architecture supports multi-block authenticated decryption with a relatively small increase in implemented logic resources.

No additional Block RAM or DSP resources are required.

The Extended Decryption implementation continues to meet the specified 100 MHz timing constraints.

These results demonstrate hardware resource efficiency for the evaluated architecture, but do not establish end-to-end throughput or energy efficiency.

Detailed comparative results are available in the [Implementation Comparison](docs/implementation_comparison.md).

## 12. Encryption Implementation Reproducibility

An additional binary comparison was performed between the Basic and Extended encryption bitstreams.

Although the complete bitstream files have different SHA-256 checksums, their FPGA configuration payloads were found to be exactly identical.

| Comparison | Result |
|---|---|
| Shared cryptographic RTL | Identical |
| Encryption RTL | Identical |
| Encryption XDC constraints | Identical |
| Implemented resource utilization | Identical |
| Reported timing results | Identical |
| Estimated on-chip power | Identical |
| Complete bitstream files | Different |
| Configuration payloads | Exactly identical |

Both configuration payloads contain:

- 2,192,012 bytes.
- 17,536,096 bits.

The common configuration payload SHA-256 checksum is:

```text
fee0f3b3a99c9b02a43b52dae9fadc40b440dc724c18c0da42713524342732a6
```

The payloads also passed direct byte-by-byte equality comparison.

The differences between the complete bitstream files are confined to the header region, with the parsed generation dates and times differing between builds.

This result provides binary-level evidence of implementation reproducibility across the two evaluated encryption builds.

It also confirms that the extended decryption development did not alter the generated encryption configuration payload.

Further details are available in the [Bitstream Documentation](bitstreams/README.md).

## 13. Functional Verification

The project uses several complementary verification methods.

### 13.1 Known Answer Tests

The verification environment uses the supplied ASCON Known Answer Test dataset:

```text
verification/KAT/LWC_AEAD_KAT_128_128.txt
```

The dataset contains 1,089 test vectors.

The verification environment includes encryption, authenticated-decryption, wrapper-level, and negative authentication tests.

### 13.2 Extended Decryption Verification

The extended wrapper testbenches cover:

- Empty plaintext and ciphertext transactions.
- Single-block transactions.
- Multi-block transactions.
- Partial final blocks.
- Associated data processing.
- Valid authentication tags.
- Invalid authentication tags.
- Modified ciphertext.
- Modified associated data.
- Rejection of unauthorized release commands.
- Plaintext suppression during verification.
- Plaintext release following successful authentication.
- Consecutive transactions.
- Reset behavior.
- Invalid block-length handling.

The full two-pass wrapper KAT testbench is configured to process all 1,089 supplied test vectors.

Functional simulations were completed during development by the project author. Release-specific simulation transcript archiving and consolidated verification reporting remain pending.

### 13.3 Python Protocol Unit Tests

The Python communication software includes a hardware-independent Mock-based verification environment.

| Test | Result |
|---|---|
| KAT parser | Passed |
| Multiple message lengths | Passed |
| Negative test input generation | Passed |
| Rejected authentication | Passed |
| Release-pass failure handling | Passed |
| Repeated transactions | Passed |

All six unit tests passed.

The tests include 40 combinations of associated-data and ciphertext lengths.

Mock-based verification validates software protocol behavior and does not replace cryptographic RTL simulation or physical GPIO testing.

## 14. Running Simulations

Run the simulation commands from the repository root in ModelSim.

### Encryption Wrapper Verification

```tcl
do simulation/encryption/run_v2_full.do
```

### Authenticated-Decryption Core Verification

```tcl
do simulation/decryption/run_decrypt.do
```

### Negative Authentication Verification

```tcl
do simulation/decryption/run_decrypt_negative.do
```

### Extended Decryption Wrapper Verification

```tcl
do simulation/decryption/run_wrapper_decrypt_two_pass.do
```

### Combined Extended Wrapper Verification

```tcl
do simulation/decryption/run_all_wrapper_two_pass.do
```

The combined wrapper script executes the directed wrapper tests, additional integration tests, and full two-pass KAT testbench.

Core-level and encryption verification scripts are executed separately.

See the [Simulation Documentation](simulation/README.md) for compilation requirements, testbench organization, and verification coverage.

## 15. Automated FPGA Build Flow

The repository includes Tcl scripts for reproducible FPGA builds.

The scripts automate:

1. Git branch and project validation.
2. Source file validation.
3. Build metadata recording.
4. Local source snapshot creation.
5. RTL and XDC import.
6. Synthesis.
7. Implementation and routing.
8. Timing and resource report generation.
9. Bitstream generation.

### Encryption Build

Create a new empty Vivado RTL project with the following configuration:

```text
Project: ASCON_Extended_Encryption
Part: xc7a35tcpg236-1
```

Run the following command in the Vivado Tcl Console:

```tcl
source {C:/FPGA_Projects/ASCON-FPGA-Implementations/scripts/build_encrypt.tcl}
```

### Extended Decryption Build

Create a separate empty Vivado RTL project:

```text
Project: ASCON_Extended_Decryption
Part: xc7a35tcpg236-1
```

Run:

```tcl
source {C:/FPGA_Projects/ASCON-FPGA-Implementations/scripts/build_decrypt.tcl}
```

Adjust the repository path according to the local installation.

The build scripts require the `extended-decryption` branch and separate, correctly named Vivado projects.

Generated artifacts are organized into timestamped directories.

See the [Build Automation Documentation](scripts/README.md).

## 16. FPGA Bitstreams

The generated programming files are available in the following directories.

### Encryption

```text
bitstreams/encryption/20261201_195154/
    ascon_extended_encrypt.bit
```

### Extended Decryption

```text
bitstreams/decryption/20261201_201201/
    ascon_extended_decrypt.bit
```

Both bitstreams have a file size of 2,192,115 bytes.

File existence, size consistency, and SHA-256 checksum calculation have been completed.

The bitstreams are available for subsequent programming through Vivado Hardware Manager.

Physical validation of the current Extended Decryption release remains pending.

See the [Bitstream Documentation](bitstreams/README.md) for reference checksums and programming instructions.

## 17. Raspberry Pi Software

The Raspberry Pi 5 acts as the external transaction controller and verification host.

The communication software manages:

- GPIO initialization.
- Register reads and writes.
- Cryptographic key and nonce transfer.
- Associated data and ciphertext transfer.
- Authentication tag transfer.
- Transaction initialization.
- Status polling.
- Two-pass transaction replay.
- Plaintext retrieval.
- Known Answer Test execution.
- Negative authentication testing.

### Software Dependencies

On the Raspberry Pi:

```bash
sudo apt update
sudo apt install python3-gpiozero python3-lgpio
```

### Hardware-Independent Unit Tests

From the repository root:

```bash
python -m unittest discover -s software/tests -v
```

### Extended Decryption Software

The main decryption software files are:

```text
software/decryption/test_ascon_decrypt_pi.py
software/decryption/test_ascon_decrypt_report.py
```

The first script provides a single-vector hardware verification procedure and reusable two-pass communication functions.

The second script provides automated KAT execution and verification report generation.

Physical execution requires the correctly programmed Basys3 FPGA, compatible GPIO connections, and a common ground reference.

See the [Software Documentation](software/README.md) and [FPGA Constraints Documentation](constraints/README.md) before connecting or operating the hardware.

## 18. Verification and Release Status

| Verification Activity | Status |
|---|---|
| Shared RTL comparison against Basic | Completed |
| Encryption RTL comparison against Basic | Completed |
| XDC comparison against Basic | Completed |
| Functional simulations during development | Completed by author |
| Release-specific simulation transcript archiving | Pending |
| Python syntax validation | Passed |
| Python Mock protocol tests | 6/6 passed |
| Encryption synthesis | Passed |
| Extended decryption synthesis | Passed |
| Encryption implementation | Passed |
| Extended decryption implementation | Passed |
| User-specified 100 MHz timing constraints | Met |
| Implementation DRC | Passed |
| Resource utilization analysis | Completed |
| Comparative implementation analysis | Completed |
| Bitstream generation | Completed |
| Bitstream checksum recording | Completed |
| Encryption configuration payload comparison | Passed |
| Physical FPGA programming for this release | Pending |
| Physical Two-Pass decryption verification | Pending |
| Raspberry Pi GPIO integration testing | Pending |
| Complete external interface timing validation | Pending |
| Physical power and energy measurements | Pending |

The current branch represents a functionally developed and FPGA-implemented architecture with documented engineering results.

It is not yet a fully hardware-validated release.

## 19. Current Limitations

The current implementation has the following limitations:

- Extended decryption depends on a trusted external replay controller.
- Replay identity is not independently enforced by the FPGA.
- The two-pass mechanism introduces additional cryptographic processing and host communication.
- Complete physical hardware validation remains pending.
- External GPIO timing has not been fully characterized.
- Reported power values are estimates rather than measurements.
- Maximum operating frequencies have not been independently validated.
- Release-specific simulation transcripts require consolidation and archiving.
- Portability to additional FPGA families has not yet been demonstrated.

These limitations are documented explicitly to distinguish verified engineering results from future research objectives.

## 20. Future Development

Future project development may include:

### Hardware Verification

- Programming and testing the current Extended Decryption bitstreams.
- Raspberry Pi GPIO integration.
- Full hardware KAT execution.
- Multi-block and long-message hardware testing.
- Negative authentication testing on physical hardware.

### Performance Evaluation

- End-to-end encryption and decryption latency measurements.
- Throughput evaluation across different message lengths.
- Quantification of two-pass processing overhead.
- Separation of cryptographic processing time from GPIO communication overhead.
- Physical power and energy measurements.

### Architectural Research

- Hardware-enforced replay integrity.
- Alternative authentication-before-release mechanisms.
- Buffered versus replay-based decryption architectures.
- Single-engine versus multiple-engine implementations.
- Resource, latency, throughput, and energy trade-offs.

### Multi-Platform Implementation

- Porting the ASCON architecture to additional FPGA platforms.
- Adapting constraints and build automation to different FPGA vendors.
- Comparing implementation results under equivalent verification conditions.
- Evaluating architectural portability and device-specific optimization.

## 21. Documentation Index

| Documentation | Description |
|---|---|
| [RTL Architecture](rtl/README.md) | Hardware architecture, module hierarchy, and two-pass control mechanism |
| [Simulation and Verification](simulation/README.md) | Testbenches, simulation scripts, KAT coverage, and verification procedures |
| [FPGA Constraints](constraints/README.md) | Clock constraints, PMOD assignments, and Raspberry Pi GPIO mapping |
| [Raspberry Pi Software](software/README.md) | Communication protocol, register map, software operation, and unit tests |
| [Build Automation](scripts/README.md) | Automated Vivado build procedures and artifact generation |
| [Implementation Reports](reports/README.md) | Resource utilization, timing, power estimates, and implementation analysis |
| [Bitstream Documentation](bitstreams/README.md) | Programming files, checksums, and binary reproducibility analysis |
| [Implementation Comparison](docs/implementation_comparison.md) | Comparative analysis of Basic, Performance, and Extended architectures |
| [Project Changelog](docs/CHANGELOG.md) | Development history and implementation changes |
| [KAT Testbench Fix](docs/FULL_KAT_TESTBENCH_FIX.md) | Historical documentation of the full KAT testbench correction |

## 22. Reference Implementations

The previous implementation variants remain available in their respective repository branches:

- [Basic Implementation](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/tree/basic)
- [Performance Implementation](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/tree/performance)
- [Extended Decryption Implementation](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/tree/extended-decryption)

Basic reference release:

```text
basys3-basic-v1.1
```

Planned Extended Decryption release tag:

```text
basys3-extended-decryption-v1.0
```

The original Vivado reports retain the build-time Git commit identifiers and working-tree status.

The final release commit consolidates the implementation, software, documentation, and generated artifacts.

## 23. Summary

The Extended Decryption branch demonstrates a two-pass authenticated-decryption architecture that supports multi-block ciphertext processing without requiring a message-sized plaintext buffer inside the FPGA.

The architecture reuses a single ASCON decryption core and introduces a relatively small hardware resource overhead compared with the Basic implementation:

- 89 additional LUTs.
- 2 additional flip-flops.
- 32 additional occupied slices.
- No additional Block RAM.
- No additional DSP blocks.

Both encryption and extended decryption implementations meet the specified 100 MHz timing constraints.

The encryption configuration payload is exactly identical to the Basic encryption configuration payload, providing binary-level evidence of implementation reproducibility.

The project provides a documented foundation for subsequent hardware validation, performance characterization, security-oriented architectural research, and comparative implementation across additional FPGA platforms.

Physical hardware validation remains pending, and the Extended Decryption security model explicitly depends on the Trusted Replay assumption.

---

**Engineering Final Project — ASCON FPGA Implementations**

**Current Platform:** Digilent Basys3 / Xilinx Artix-7

**Current Architecture:** Extended Two-Pass Authenticated Decryption

**Development Tools:** VHDL-2008, Vivado 2024.1, ModelSim, Python, Tcl and Git