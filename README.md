# ASCON FPGA Implementations — Performance

> **Altera Performance port — automated and manual encryption/decryption builds completed; full hardware KAT regressions passed (operator-reported 2026-12-20).** This branch targets Terasic DE10-Lite / MAX 10 `10M50DAF484C7G`, 50 MHz, active-low KEY0 reset, Raspberry Pi 5 GPIO. It is derived from [performance (Basys3)](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/tree/performance). Both wrappers, board constraints, wrapper testbenches, Quartus scripts and Python utilities have been adapted. The operator reported passing the three selected adapted wrapper simulations (1,089 full encryption KATs, 24 encryption performance KATs, 8 decryption integration tests); independent transcripts have not been archived. See [simulation](simulation/README.md), [constraints](constraints/README.md), [Quartus build instructions](scripts/README.md) and [hardware test instructions](software/README.md).

## Current MAX 10 reference builds

| Metric | Encryption | Decryption |
|---|---:|---:|
| Build ID | `20261220_162028` | `20261220_162618` |
| Logic elements (post-fit) | 3,525 | 3,796 |
| Combinational functions | 2,864 | 3,137 |
| Registers | 2,521 | 2,540 |
| Fmax, slow 85°C (MHz) | 100.59 | 73.14 |
| Setup slack, slow 85°C (ns) | 10.059 | 6.328 |
| Hold slack, slow 85°C (ns) | 0.340 | 0.341 |
| Estimated total thermal power (mW) | 153.01 | 154.12 |

Both automated builds completed from clean working trees with Quartus Prime Lite 25.1std.0. All reported CLK setup/hold and minimum pulse width slacks are nonnegative across the three reported corners at 50 MHz. Fmax is an internal timing estimate, not a measured frequency; power estimates have low confidence. See [full report index and limitations](reports/README.md) and [reference SOFs and checksums](bitstreams/README.md). The manual Quartus exercises reproduced the archived reference resource, timing and power metrics for both configurations; no additional manual artifacts are archived in this branch. Hardware testing used the automatic reference images as reported by the operator.


## Current MAX 10 hardware verification

**2,211 / 2,211 full regression tests passed**, and 2,244 executions including smoke repetitions. Encryption covered all 1,089 KATs; decryption covered all 561 supported KAT vectors (ciphertext lengths 0–16 bytes) with one valid and one corrupted tag each. The latter released no plaintext. All 561 paired tests had equal total cycle counts, without establishing constant-time or side-channel resistance.

| Metric | Encryption | Valid-tag decryption | Invalid-tag decryption |
|---|---:|---:|---:|
| Full regression tests passed | 1,089 / 1,089 | 561 / 561 | 561 / 561 |
| Total input payload bytes | 17,424 | 4,488 | 4,488 |
| Total released/output payload bytes | 17,424 | 4,488 | 0 |
| Total wrapper cycles | 65,043 | 30,231 | 30,231 |
| Minimum cycles | 35 | 35 | 35 |
| Maximum cycles | 95 | 83 | 83 |
| Average cycles | 59.73 | 53.89 | 53.89 |
| Average FPGA latency (ns) | 1,194.55 | 1,077.75 | 1,077.75 |
| Aggregate input/payload throughput (Mbit/s) | 107.15 | 59.38 | 59.38 |
| Aggregate released/output payload throughput (Mbit/s) | 107.15 | 59.38 | 0.00 |
| Summed measured host transaction time (ms) | 2,193,544.863 | 1,179,542.344 | 1,179,484.126 |

All twelve original TXT/CSV reports are indexed in [reports/README.md](reports/README.md), with exact build provenance, offline evidence checks, nominal clock calculations and the noted Raspberry Pi timestamp discrepancy. For hardware reproduction use the current [software guide](software/README.md) and [configuration images](bitstreams/README.md).

---

**Historical Basys3 material below:** the following inherited documentation describes the original Xilinx Performance implementation, including 100 MHz timing, Vivado commands, BIT files and historical measurements. It is retained for architectural comparison only. Use the current MAX 10 instructions and results linked above rather than applying these historical board-specific instructions to DE10-Lite.

## Project Overview

This Electrical and Computer Engineering final project focuses on the design, implementation, verification, and performance evaluation of ASCON-AEAD128 authenticated encryption and decryption hardware using VHDL.

The Performance implementation extends the Basic architecture with dedicated hardware instrumentation for measuring FPGA processing cycles, command execution latency, and cryptographic core activity.

The initial implementation platform is the Digilent Basys3 FPGA development board (AMD Xilinx Artix-7), with a Raspberry Pi 5 serving as an external GPIO-based control and verification host.

Encryption and authenticated decryption are implemented as separate FPGA configurations using shared ASCON permutation components.

The Basic reference implementation is preserved under the Git tag `basys3-basic-v1.1`.

---

## Project Objectives

1. Implement ASCON authenticated encryption and decryption in synthesizable VHDL.
2. Verify functional correctness using known-answer tests (KATs), integration testbenches, and authentication-failure tests.
3. Implement dedicated hardware performance-monitoring logic.
4. Measure command execution cycles and cryptographic core activity.
5. Integrate FPGA implementations with Raspberry Pi GPIO-based control and verification.
6. Evaluate hardware resource utilization, timing, latency, throughput, and estimated power.
7. Quantify the hardware overhead introduced by performance instrumentation.
8. Establish reproducible simulation and FPGA implementation workflows.
9. Investigate shared-engine and separate-engine architectures.
10. Explore portability across additional FPGA platforms and toolchains.

## Implementation Variants

| Variant | Description |
|---|---|
| Basic | Reference encryption and authenticated-decryption implementations without dedicated performance counters |
| Performance | Encryption and authenticated decryption with dedicated cycle-counting instrumentation |
| Extended Decryption | Separate investigation of authenticated decryption for longer ciphertext transactions |

This branch contains the **Performance implementation**.

Shared-engine and dual-engine architectural comparisons remain planned research activities.

---

## Development Platform

| Parameter | Configuration |
|---|---|
| FPGA board | Digilent Basys3 |
| FPGA family | AMD Xilinx Artix-7 |
| FPGA part | `xc7a35tcpg236-1` |
| Target clock frequency | 100 MHz |
| Target clock period | 10 ns |
| Hardware description language | VHDL-2008 |
| FPGA implementation tool | AMD Vivado 2024.1 |
| Vivado software build | 5076996 |
| Simulation tool | ModelSim |
| External verification host | Raspberry Pi 5 |
| External interface | Byte-oriented GPIO through PMOD connectors |

The target clock frequency is a design constraint, not an independently measured maximum operating frequency.

---

## ASCON Processing Architecture

The ASCON permutation operates on a 320-bit internal state consisting of five 64-bit words.

Each permutation round applies three transformations:

- **pC:** Addition of round constants.
- **pS:** Nonlinear substitution layer.
- **pL:** Linear diffusion layer.

The architecture separates the permutation round, permutation controller, AEAD control logic, FPGA interface, and performance-monitoring logic.

The shared permutation datapath is reused across successive clock cycles and supports the required 8-round and 12-round permutations.

### Architectural Hierarchy

```text
Raspberry Pi 5
      |
      | GPIO / PMOD
      |
FPGA Interface Wrapper
      |
      +----------------------------+
      |                            |
ASCON AEAD Core          ASCON_PERFORMANCE_MONITOR
      |                            |
ASCON_PERMUTATION           Command cycle counters
      |                     Core latency counters
ASCON_ROUND                 Core activity counters
      |
ascon_pack
```

This architecture represents either the encryption or the decryption configuration.

The two wrappers are built independently and are not instantiated together in the current implementation.

See [RTL Architecture](rtl/README.md) for additional details.

---

## Performance Monitoring Architecture

The dedicated `ASCON_PERFORMANCE_MONITOR` module provides synchronous, 32-bit cycle counters.

Two measurement levels are implemented:

1. Wrapper-level command processing.
2. Cryptographic core service intervals and active processing.

### Wrapper-Level Metrics

| Metric | Description |
|---|---|
| `LAST_CYCLES` | Processing cycles counted for the most recently completed command |
| `TOTAL_CYCLES` | Accumulated command processing cycles within the current transaction |

These counters are accessible through the external GPIO register interface.

| Address | Register | Format |
|---|---|---|
| 54–57 | `LAST_CYCLES` | 32-bit unsigned, little-endian |
| 58–61 | `TOTAL_CYCLES` | 32-bit unsigned, little-endian |

The accumulated counter excludes Raspberry Pi GPIO transfer time and idle intervals between commands.

### Core-Level Metrics

| Metric | Description |
|---|---|
| `CORE_LAST_LATENCY` | Counted elapsed cycles within the most recent core service interval |
| `CORE_LAST_ACTIVE` | Counted active processing cycles within the most recent core service interval |
| `CORE_TOTAL_ACTIVE` | Accumulated active core processing cycles within the current transaction |

The core-level measurements use the core handshake and activity signals rather than relying exclusively on wrapper FSM states.

The monitor captures pre-edge counter values at the corresponding stop events. Exact measurement boundaries are defined by the RTL and verified by the dedicated testbenches.

### Measurement Accessibility

| Measurement | Simulation | External GPIO |
|---|---|---|
| `LAST_CYCLES` | Available | Available |
| `TOTAL_CYCLES` | Available | Available |
| `CORE_LAST_LATENCY` | Available | Not mapped |
| `CORE_LAST_ACTIVE` | Available | Not mapped |
| `CORE_TOTAL_ACTIVE` | Available | Not mapped |

Core-level counters are currently observed through internal simulation signals.

Because these internal metrics are not exposed through the external interface, unused measurement logic may be removed during synthesis. Their physical preservation must not be assumed without examining the synthesized netlist.

### Counter Limitations

All measurement counters are 32-bit unsigned values.

At 100 MHz, a continuously incrementing 32-bit counter wraps after approximately 42.95 seconds.

The counters measure defined FPGA processing intervals rather than complete host-to-FPGA communication latency.

---

## Performance Evaluation Methodology

For a clock frequency of 100 MHz:

```text
Clock period = 10 ns

Processing time (ns) = Cycle count × 10

Processing time (µs) = Cycle count / 100
```

For a nonzero processing interval:

```text
Effective processing throughput (bit/s) =
    Payload bits × Clock frequency (Hz) / Measured cycles
```

Performance comparisons must specify:

- Whether the measurement uses wrapper-level or core-level counters.
- Associated-data length.
- Plaintext or ciphertext length.
- Initialization and finalization overhead.
- Whether authentication processing is included.
- Whether external communication time is included.

The resulting throughput describes the selected processing interval.

It must not be presented as end-to-end Raspberry Pi communication throughput unless GPIO transfer time is included.

The Performance variant introduces measurement capabilities. It does not inherently accelerate the ASCON algorithm.

---

## Functional Capabilities

### Encryption

- 128-bit key and nonce.
- Associated-data processing.
- Plaintext processing in blocks of up to 16 bytes.
- Multi-block message support.
- Ciphertext generation.
- 128-bit authentication-tag generation.
- Wrapper-level performance measurements.

### Authenticated Decryption

- 128-bit key and nonce.
- Associated-data processing.
- Ciphertext processing.
- Authentication-tag verification.
- Controlled plaintext release.
- Wrapper-level performance measurements.

The current decryption wrapper supports a maximum of 16 ciphertext bytes per transaction.

Multi-block associated data is supported. The standalone decryption core has broader processing capabilities than the current wrapper.

Recovered plaintext must not be treated as authenticated until tag verification succeeds.

Longer authenticated ciphertext transactions are investigated separately in the Extended Decryption branch.

---

## Simulation and Verification

The Performance implementation includes eight simulation workflows.

| Simulation workflow | Purpose | Recorded status |
|---|---|---|
| `run_monitor_core.do` | Performance monitor verification | Passed |
| `run_v2_full.do` | Full encryption KAT regression | Passed |
| `run_v2_perf.do` | Encryption performance regression | Passed |
| `run_core_metrics_encrypt.do` | Encryption core-level metrics | Passed |
| `run_decrypt.do` | Full decryption-core KAT regression | Passed |
| `run_decrypt_negative.do` | Authentication and corrupted-input tests | Passed |
| `run_wrapper_decrypt.do` | Decryption wrapper integration | Passed |
| `run_core_metrics_decrypt.do` | Decryption core-level metrics | Passed |

The simulation testbenches using VHDL-2008 hierarchical external aliases were updated to place the alias declarations inside the relevant scoreboard processes.

The recorded simulation-verification commit is:

```text
5d6ef72aeeade395f34c7c4200e302fb73da1f0e
```

These testbench changes did not modify synthesizable RTL.

### Recorded Functional Results

| Verification activity | Recorded result |
|---|---|
| Full encryption KAT | 1,089 passing cases |
| Full decryption-core KAT | 1,089 passing cases |
| Encryption performance regression | 24 passing cases |
| Decryption wrapper integration | 8 passing cases |
| Core-level performance monitoring | Encryption and decryption suites passed |
| Negative authentication testing | Valid and corrupted-input modes exercised |

Earlier development records also document 4,290 passing negative-suite cases across four modes.

The encryption regression script has been updated to include the required performance-monitor compilation dependency.

Independent execution of every script from a clean simulation library remains part of the final reproducibility review.

### Running the Simulations

From the repository root, execute the required script in the ModelSim Transcript window.

```tcl
do simulation/common/run_monitor_core.do

do simulation/encryption/run_v2_full.do
do simulation/encryption/run_v2_perf.do
do simulation/encryption/run_core_metrics_encrypt.do

do simulation/decryption/run_decrypt.do
do simulation/decryption/run_decrypt_negative.do
do simulation/decryption/run_wrapper_decrypt.do
do simulation/decryption/run_core_metrics_decrypt.do
```

Encryption and decryption wrapper simulations must be compiled separately because both wrappers declare an entity named `wrapper`.

Use a clean, correctly mapped simulation library when switching between implementations.

See [Simulation and Verification](simulation/README.md) for execution commands, test coverage, and detailed results.

---

## Representative Simulation Performance Results

The following examples illustrate recorded encryption cycle counts.

| KAT Count | AD bytes | Plaintext bytes | Wrapper total cycles | Core total active cycles |
|---|---:|---:|---:|---:|
| 1 | 0 | 0 | 35 | 33 |
| 34 | 0 | 1 | 35 | 33 |
| 529 | 0 | 16 | 47 | 45 |
| 561 | 32 | 16 | 83 | 79 |
| 562 | 0 | 17 | 47 | 44 |
| 1057 | 0 | 32 | 59 | 56 |
| 1089 | 32 | 32 | 95 | 90 |

### Representative Latency and Throughput

Using the recorded wrapper-level transaction cycle counts at 100 MHz:

| KAT Count | Payload bytes | Total cycles | Processing latency | Effective payload throughput |
|---|---:|---:|---:|---:|
| 34 | 1 | 35 | 350 ns | 22.86 Mbit/s |
| 529 | 16 | 47 | 470 ns | 272.34 Mbit/s |
| 561 | 16 | 83 | 830 ns | 154.22 Mbit/s |
| 562 | 17 | 47 | 470 ns | 289.36 Mbit/s |
| 1057 | 32 | 59 | 590 ns | 433.90 Mbit/s |
| 1089 | 32 | 95 | 950 ns | 269.47 Mbit/s |

These are simulation-derived cycle counts and calculated processing metrics, not physical FPGA timing measurements.

The differences between wrapper and core measurements reflect their respective measurement boundaries and control overhead.

The complete performance regression and measurement definitions are documented separately in the simulation environment.

---

## FPGA Implementation Results

New independent Vivado builds were completed for both Performance configurations on November 29, 2026.

### Build Provenance

| Parameter | Value |
|---|---|
| Git branch | `performance` |
| Source commit | `5d6ef72aeeade395f34c7c4200e302fb73da1f0e` |
| Vivado version | 2024.1 |
| FPGA part | `xc7a35tcpg236-1` |
| Target frequency | 100 MHz |
| Top-level entity | `wrapper` |

| Operation | Build ID | Vivado project |
|---|---|---|
| Encryption | `20261129_144449` | `ASCON_Performance_Encryption` |
| Decryption | `20261129_145935` | `ASCON_Performance_Decryption` |

The source commit must be interpreted together with the working-tree status recorded in the corresponding build metadata.

Both builds completed synthesis, implementation, routing, report generation, and bitstream generation.

### Post-Route Resource Utilization

| Resource | Encryption | Decryption |
|---|---:|---:|
| Slice LUTs | 1,956 | 2,132 |
| LUT utilization | 9.40% | 10.25% |
| Flip-Flops | 2,521 | 2,540 |
| Flip-Flop utilization | 6.06% | 6.11% |
| Occupied Slices | 686 | 733 |
| SLICEL | 555 | 621 |
| SLICEM | 131 | 112 |
| Control Sets | 70 | 85 |
| DSP | 0 | 0 |
| Block RAM | 0 | 0 |
| Bonded I/O | 26 | 26 |

These results describe the complete wrapper-based implementations rather than the standalone cryptographic cores.

### Post-Route Timing Results

| Timing metric | Encryption | Decryption |
|---|---:|---:|
| Target clock frequency | 100 MHz | 100 MHz |
| Clock period | 10 ns | 10 ns |
| Setup WNS | +2.533 ns | +2.543 ns |
| Setup TNS | 0 ns | 0 ns |
| Hold WHS | +0.009 ns | +0.011 ns |
| Hold THS | 0 ns | 0 ns |
| Setup failing endpoints | 0 | 0 |
| Hold failing endpoints | 0 | 0 |
| Estimated Fmax | 133.92 MHz | 134.10 MHz |
| DRC violations | 0 | 0 |

Both routed implementations meet the existing user-specified timing constraints.

The estimated maximum clock frequencies are derived from post-route setup slack:

```text
Estimated Fmax (MHz) = 1000 / (10 - WNS)
```

These values are analytical estimates, not independently verified operating frequencies.

### Estimated On-Chip Power

| Power metric | Encryption | Decryption |
|---|---:|---:|
| Total estimated power | 112 mW | 120 mW |
| Static power | 72 mW | 72 mW |
| Dynamic power | 40 mW | 48 mW |
| Estimation confidence | Low | Low |

Power values are Vivado estimates rather than physical FPGA or board power measurements.

### Implementation Reports

- [Encryption build reports](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/tree/performance/reports/encryption/20261129_144449/)
- [Decryption build reports](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/tree/performance/reports/decryption/20261129_145935/)
- [Detailed implementation analysis](reports/README.md)

Each build produces 17 Vivado reports and one build metadata file, for a total of 36 archived report and metadata files.

---

## Comparison with the Basic Implementation

The Basic reference implementation is preserved under:

`basys3-basic-v1.1`

The following comparison uses post-route implementation results.

| Metric | Basic ENC | Basic DEC | Performance ENC | Performance DEC |
|---|---:|---:|---:|---:|
| LUTs | 1,899 | 2,069 | 1,956 | 2,132 |
| Flip-Flops | 2,425 | 2,444 | 2,521 | 2,540 |
| Occupied Slices | 667 | 684 | 686 | 733 |
| Control Sets | 67 | 82 | 70 | 85 |
| WNS (ns) | 2.052 | 2.868 | 2.533 | 2.543 |
| WHS (ns) | 0.021 | 0.034 | 0.009 | 0.011 |
| TNS (ns) | 0 | 0 | 0 | 0 |
| THS (ns) | 0 | 0 | 0 | 0 |
| Estimated Fmax (MHz) | 125.82 | 140.21 | 133.92 | 134.10 |
| Estimated power (mW) | 112 | 119 | 112 | 120 |
| DSP | 0 | 0 | 0 | 0 |
| Block RAM | 0 | 0 | 0 | 0 |
| Bonded I/O | 26 | 26 | 26 | 26 |
| DRC violations | 0 | 0 | 0 | 0 |

### Performance Instrumentation Overhead

| Resource | Encryption increase | Decryption increase |
|---|---:|---:|
| LUTs | +57 (+3.00%) | +63 (+3.04%) |
| Flip-Flops | +96 (+3.96%) | +96 (+3.93%) |
| Occupied Slices | +19 (+2.85%) | +49 (+7.16%) |
| Control Sets | +3 (+4.48%) | +3 (+3.66%) |
| Additional I/O | 0 | 0 |

### Performance Monitor Hierarchical Utilization

| Resource | Encryption | Decryption |
|---|---:|---:|
| Monitor LUTs | 158 | 163 |
| Monitor Flip-Flops | 96 | 96 |

The additional 96 flip-flops are consistent with the three 32-bit command-level monitoring registers:

```text
active_count : 32 bits
last_count   : 32 bits
total_count  : 32 bits
----------------------
Total        : 96 bits
```

The monitor's hierarchical LUT utilization differs from the net LUT increase of the complete design because synthesis and physical implementation may optimize logic across module boundaries.

### Engineering Findings

- Total LUT and flip-flop overhead remains below 4% in both Performance configurations.
- The performance monitor adds exactly 96 flip-flops to each complete implementation relative to Basic.
- All four implementations meet the existing internal timing constraints at 100 MHz.
- The monitoring extension does not require additional GPIO pins.
- No DSP or block RAM resources are required.
- Encryption critical paths are dominated by routing delay.
- Decryption critical paths contain deeper combinational logic.
- The Basys3 device retains substantial unused resources for further development.

The differences in estimated maximum frequency do not establish that performance instrumentation directly accelerates or slows down the cryptographic algorithm.

Detailed hierarchical utilization, critical-path analysis, power estimates, and timing comparisons are available in [Implementation Reports](reports/README.md).

---

## Timing, CDC, and Power Limitations

The Raspberry Pi GPIO interface is asynchronous relative to the FPGA system clock.

The current XDC files define the internal clock, pin assignments, and electrical I/O standards but do not establish complete external interface timing constraints.

Both Performance implementations report:

- 17 input ports without input-delay constraints.
- 8 output ports without output-delay constraints.
- 25 `TIMING-18` methodology warnings.
- No reported DRC violations.
- No reported unconstrained internal endpoints.

Positive timing slack does not independently establish complete external GPIO timing closure or CDC safety.

The absence of reported CDC paths must not be interpreted as proof that all asynchronous interface risks have been eliminated.

Estimated on-chip power values are based on assumed switching activity and have low estimation confidence.

Further verification requires hardware testing, external interface analysis, and representative switching-activity measurements.

---

## Automated FPGA Build Workflow

Dedicated Vivado Tcl scripts are provided for both configurations:

```text
scripts/build_encrypt.tcl
scripts/build_decrypt.tcl
```

The automated build workflow includes:

1. Git executable and branch verification.
2. Source commit identification.
3. Vivado project and FPGA part verification.
4. Source-file and empty-project checks.
5. Local RTL and XDC snapshot creation.
6. VHDL-2008 configuration.
7. Synthesis and synthesis report generation.
8. Implementation and routing.
9. Post-route report generation.
10. Design checkpoint generation.
11. Bitstream generation.
12. Build metadata generation.

### Running the Encryption Build

Create a fresh, empty Vivado RTL project with the following settings:

```text
Project name: ASCON_Performance_Encryption
FPGA part:    xc7a35tcpg236-1
```

Run the following command in the Vivado Tcl Console, adjusting the repository path if necessary:

```tcl
source "C:/FPGA_Projects/ASCON-FPGA-Implementations/scripts/build_encrypt.tcl"
```

### Running the Decryption Build

Create a separate, fresh, empty Vivado RTL project:

```text
Project name: ASCON_Performance_Decryption
FPGA part:    xc7a35tcpg236-1
```

Run:

```tcl
source "C:/FPGA_Projects/ASCON-FPGA-Implementations/scripts/build_decrypt.tcl"
```

The scripts require the `performance` branch and the corresponding dedicated project.

Timestamped output directories prevent accidental overwriting of existing reference artifacts.

The Vivado projects, local source snapshots, and design checkpoints are maintained outside the Git repository.

See [Automated Build Scripts](scripts/README.md) for the complete workflow.

---

## Generated Bitstreams

The following bitstreams were generated by the November 29, 2026 builds.

| Operation | Bitstream | Reported size |
|---|---|---:|
| Encryption | [ascon_performance_encrypt.bit](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/blob/performance/bitstreams/encryption/20261129_144449/ascon_performance_encrypt.bit) | 2,192,115 bytes |
| Decryption | [ascon_performance_decrypt.bit](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/blob/performance/bitstreams/decryption/20261129_145935/ascon_performance_decrypt.bit) | 2,192,115 bytes |

The bitstreams target the Digilent Basys3 FPGA board and must be programmed separately.

Successful bitstream generation is recorded in the build metadata.

Binary artifact integrity and repository availability must be confirmed before publishing the reference release.

Physical hardware verification of the newly generated bitstreams remains pending.

See [Bitstream Archive](bitstreams/README.md) for programming instructions, provenance, and verification status.

---

## Raspberry Pi Hardware Verification

The Raspberry Pi 5 serves as an external control and verification host.

The host communicates with the FPGA through:

- An 8-bit input-data bus.
- An 8-bit output-data bus.
- A 6-bit address bus.
- Read and write control strobes.
- A common ground connection.

The Performance implementation retains the external pin assignments of the Basic implementation.

### Performance Verification Software

| Script | Purpose |
|---|---|
| `software/encryption/ascon_kat_v2.py` | Encryption KAT regression and performance measurements |
| `software/decryption/test_ascon_decrypt_pi.py` | Individual positive and negative decryption tests |
| `software/decryption/test_ascon_decrypt_report.py` | Automated decryption regression and performance report generation |

The software is designed to retrieve the exposed FPGA cycle counters and distinguish FPGA processing metrics from host-side transaction measurements.

The updated scripts require syntax verification and physical hardware testing.

### Software Dependencies

On Raspberry Pi OS:

```bash
sudo apt update
sudo apt install python3-gpiozero python3-lgpio
```

Python 3.10 or later is recommended for the current scripts.

### Encryption Verification

From the repository root:

```bash
python3 software/encryption/ascon_kat_v2.py \
    verification/KAT/LWC_AEAD_KAT_128_128.txt \
    --limit 1089
```

### Individual Decryption Verification

Valid authentication tag:

```bash
python3 software/decryption/test_ascon_decrypt_pi.py
```

Corrupted authentication tag:

```bash
python3 software/decryption/test_ascon_decrypt_pi.py --negative
```

### Full Supported Decryption Regression

```bash
python3 software/decryption/test_ascon_decrypt_report.py \
    verification/KAT/LWC_AEAD_KAT_128_128.txt \
    --max-cases 561 \
    --negative \
    --revision ACTUAL_BUILD_ID \
    --output ascon_decrypt_full.txt \
    --csv ascon_decrypt_full.csv
```

Use the actual verified revision identifier when recording hardware results.

### Planned Hardware Test Coverage

| Test | Planned cases |
|---|---:|
| Encryption KAT | 1,089 |
| Valid authenticated decryption | 561 |
| Invalid-tag decryption | 561 |
| Total individual hardware tests | 2,211 |

The decryption wrapper supports 561 of the 1,089 KAT vectors because of its 16-byte ciphertext limit.

The remaining 528 longer vectors are outside the current wrapper's supported scope and must not be counted as passing tests.

### Historical Hardware Results

Earlier project records document:

- 1,089 out of 1,089 passing encryption hardware tests.
- 561 passing valid-tag decryption tests.
- 561 passing corrupted-tag decryption tests.
- 1,122 out of 1,122 passing individual decryption hardware tests.

These historical results are not automatically attributed to the November 29, 2026 bitstreams.

The current Performance reference builds require independent physical hardware verification.

See [Raspberry Pi Software](software/README.md) and [FPGA Constraints](constraints/README.md) for detailed instructions.

---

## Repository Structure

```text
ASCON-FPGA-Implementations/
├── rtl/
│   ├── common/
│   │   ├── ascon_pack.vhd
│   │   ├── ASCON_ROUND.vhd
│   │   ├── ASCON_PERMUTATION.vhd
│   │   └── ASCON_PERFORMANCE_MONITOR.vhd
│   ├── encryption/
│   │   └── ASCON_TOP_LEVEL.vhd
│   ├── decryption/
│   │   └── ASCON_DECRYPT_TOP_LEVEL.vhd
│   ├── interfaces/
│   │   ├── wrapper_encrypt.vhd
│   │   └── wrapper_decrypt.vhd
│   └── README.md
├── simulation/
│   ├── common/
│   ├── encryption/
│   ├── decryption/
│   └── README.md
├── software/
│   ├── encryption/
│   │   └── ascon_kat_v2.py
│   ├── decryption/
│   │   ├── test_ascon_decrypt_pi.py
│   │   └── test_ascon_decrypt_report.py
│   └── README.md
├── constraints/
│   ├── basys3_encrypt.xdc
│   ├── basys3_decrypt.xdc
│   └── README.md
├── verification/
│   └── KAT/
│       └── LWC_AEAD_KAT_128_128.txt
├── reports/
│   ├── encryption/
│   │   └── 20261129_144449/
│   ├── decryption/
│   │   └── 20261129_145935/
│   └── README.md
├── bitstreams/
│   ├── encryption/
│   │   └── 20261129_144449/
│   │       └── ascon_performance_encrypt.bit
│   ├── decryption/
│   │   └── 20261129_145935/
│   │       └── ascon_performance_decrypt.bit
│   └── README.md
├── scripts/
│   ├── build_encrypt.tcl
│   ├── build_decrypt.tcl
│   └── README.md
├── docs/
├── boards/
├── .gitignore
└── README.md
```

This tree describes the intended Performance reference release structure.

Generated artifacts, script locations, and documentation links must be confirmed during the final repository review.

---

## Documentation Guide

| Location | Contents |
|---|---|
| [rtl/README.md](rtl/README.md) | VHDL architecture, interfaces, and performance-monitoring logic |
| [simulation/README.md](simulation/README.md) | Testbenches, simulation workflows, and verification |
| [constraints/README.md](constraints/README.md) | FPGA pin assignments and timing constraints |
| [software/README.md](software/README.md) | Raspberry Pi verification and performance measurements |
| [scripts/README.md](scripts/README.md) | Automated development and FPGA build workflows |
| [reports/README.md](reports/README.md) | FPGA implementation results and engineering analysis |
| [bitstreams/README.md](bitstreams/README.md) | Generated bitstreams and FPGA programming instructions |
| [docs/README.md](docs/README.md) | Technical documentation index |
| [docs/development_environment.md](docs/development_environment.md) | Development tools and reproducibility |
| [boards/README.md](boards/README.md) | Board-specific documentation |

---

## Version Control

The project uses Git and GitHub to preserve independent implementation variants and reproducible reference revisions.

### Reference Tags

| Tag | Purpose |
|---|---|
| `basys3-original-baseline-v1.0` | Original project development baseline |
| `basys3-basic-v1.0` | Initial simulation-verified Basic implementation |
| `basys3-basic-v1.1` | Complete documented Basic reference implementation |
| `basys3-performance-v1.0` | Planned Performance reference release |
| `basys3-extended-decryption-v1.0` | Planned Extended Decryption reference release |

The Performance reference release will preserve the documented RTL, simulation workflows, software, constraints, build scripts, implementation reports, and generated bitstreams.

The release tag will be created after completing the final repository and artifact review.

Physical hardware verification may be completed subsequently and must be documented separately.

### Tag Naming Convention

```text
<platform>-<implementation>-v<major>.<minor>
```

---

## Historical Basys3 Implementation Status

| Component | Status |
|---|---|
| Encryption RTL | Implemented and simulation verified |
| Decryption RTL | Implemented and simulation verified |
| Shared permutation datapath | Implemented |
| Performance monitor | Implemented and simulation verified |
| Wrapper-level cycle measurements | Implemented and simulation verified |
| Core-level measurements | Implemented and simulation verified |
| Eight simulation workflows | Recorded passing results |
| Independent clean-library simulation review | Pending |
| Raspberry Pi verification scripts | Prepared |
| Python syntax verification | Pending confirmation |
| Automated Vivado build scripts | Implemented and executed successfully |
| Encryption synthesis and implementation | Completed |
| Decryption synthesis and implementation | Completed |
| Internal timing at 100 MHz | Constraints met |
| Implementation reports | Generated and analyzed |
| Basic versus Performance comparison | Completed |
| Reference bitstream generation | Completed |
| Binary artifact integrity verification | Pending confirmation |
| Current-build hardware verification | Pending |
| Current-build hardware performance measurements | Pending |
| Final repository review | Pending |
| Performance reference tag | Pending |

---

## Historical Basys3 Reproducibility and Limitations

- Encryption and decryption wrappers both define the entity `wrapper` and must be compiled separately.
- Simulation verification does not establish physical FPGA correctness.
- Core-level metrics are not currently accessible through the external GPIO interface.
- Unused internal monitoring logic may be optimized away during synthesis.
- External GPIO timing is not fully constrained.
- The current decryption wrapper supports up to 16 ciphertext bytes per transaction.
- FPGA processing-cycle measurements exclude host communication overhead.
- Estimated maximum clock frequencies require independent validation.
- Vivado power estimates have low confidence and are not measured board power.
- Historical hardware results require revision-specific provenance before being attributed to the current build.
- The newly generated bitstreams require physical hardware verification.
- Side-channel resistance and cryptographic security certification are outside the current verification scope.

---

## Historical Basys3 Development Plan

### Short-Term Objectives

1. Complete the final repository and artifact review.
2. Verify Python script syntax and dependencies.
3. Preserve the Performance reference release using a Git tag.
4. Complete the clean-library simulation reproducibility review.
5. Program the new bitstreams onto the Basys3 board.
6. Execute the complete supported hardware KAT regressions.
7. Collect FPGA and host-side performance measurements.

### Architectural and Engineering Extensions

1. Investigate extended multi-block authenticated decryption.
2. Evaluate shared-engine and separate-engine architectures.
3. Improve external GPIO timing and CDC verification.
4. Investigate high-fanout control-signal optimization.
5. Analyze authentication-dependent critical paths.
6. Perform frequency-sweep implementation experiments.
7. Improve power estimation using representative switching activity.
8. Perform physical FPGA power measurements.

### Cross-Platform Development

1. Port the ASCON architecture to additional FPGA families.
2. Evaluate alternative FPGA development tools.
3. Compare resource utilization across FPGA architectures.
4. Compare latency, throughput, timing, and power.
5. Investigate platform-independent and platform-specific architectural optimizations.

---

**Project type:** Electrical / Computer Engineering Final Project  
**Algorithm:** ASCON-AEAD128  
**Hardware description language:** VHDL-2008  
**Implementation variant:** Performance  
**Hardware platform:** Digilent Basys3 — AMD Xilinx Artix-7  
**External verification host:** Raspberry Pi 5  
**Git branch:** `performance`  
**Reference implementation:** `basys3-basic-v1.1`  
**Implementation status:** Encryption and decryption completed  
**Current hardware verification:** Pending  
**Planned release:** `basys3-performance-v1.0`