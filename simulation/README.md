# ASCON FPGA — Simulation and Performance Verification

> **Altera RESET adaptation:** All six wrapper-level testbench files drive the active-low `RESET_N` input by inverting their existing active-high `reset` stimulus. Tests that instantiate ASCON cores or `ASCON_PERFORMANCE_MONITOR` directly keep their active-high reset ports. All original functional simulation clocks and stimuli (10 ns period) are unchanged for this reset-only regression; the DE10-Lite hardware clock is 50 MHz (20 ns). Three selected adapted wrapper suites have been rerun successfully, as reported by the operator; the other five historical workflows have not been rerun for this port. The inherited Basys3 simulation measurements below are reference results, not Altera measurements.

## Altera Performance RESET regression (2026-12-20)

The operator reported passing the following selected ModelSim regressions after the KEY0 polarity change, using the adapted `altera-performance` branch. The 10 ns simulation period was retained; the target board clock remains 50 MHz.

| Workflow | Cases | Result (operator-reported) |
|---|---:|---|
| `simulation/encryption/run_v2_full.do` | 1,089 | Passed |
| `simulation/encryption/run_v2_perf.do` | 24 | Passed |
| `simulation/decryption/run_wrapper_decrypt.do` | 8 | Passed |

These results were reported in the project work session; raw ModelSim transcripts were not supplied for independent review. The 24 selected performance vectors overlap the full encryption KAT set. The existing eight-workflow Basys3 results below are retained as historical verification, not claimed as fresh MAX 10 simulations. Quartus compilation, timing/report review and physical hardware verification remain separate stages.

## Overview

This directory contains VHDL-2008 testbenches and ModelSim Tcl `.do` scripts for the Performance implementation of Ascon-AEAD128 authenticated encryption and decryption (NIST SP 800-232).

The simulation environment verifies both cryptographic functionality and the dedicated hardware performance-monitoring architecture.

The verification objectives include:

- Functional correctness against known-answer tests (KATs).
- Encryption and authenticated-decryption processing.
- FPGA wrapper integration.
- Authentication-failure detection.
- Controlled plaintext release.
- Standalone performance-monitor behavior.
- Wrapper-level command cycle measurements.
- Cryptographic core latency and active-cycle measurements.
- Reproducible simulation workflows.

The Basic reference implementation is preserved under the Git tag `basys3-basic-v1.1`.

---

## Development Environment

| Parameter | Configuration |
|---|---|
| Simulation tool | ModelSim – Intel FPGA Starter Edition 2020.1 |
| Hardware description language | VHDL-2008 |
| Target FPGA board | Digilent Basys3 |
| Target FPGA part | `xc7a35tcpg236-1` |
| Nominal clock frequency | 100 MHz |
| Nominal clock period | 10 ns |
| Implementation variant | Performance |
| Git branch | `performance` |

### Prerequisites

- A VHDL-2008-capable ModelSim/Questa installation.
- The repository's `rtl/` directory.
- The repository's `simulation/` directory.
- The reference KAT file:

`verification/KAT/LWC_AEAD_KAT_128_128.txt`

Run all scripts from the repository root because the source and KAT paths are relative to that directory.

Example in the ModelSim Transcript:

```tcl
cd {C:/FPGA_Projects/ASCON-FPGA-Implementations}
```

Replace this path with the location of your local repository.

---

## Directory Structure

```text
simulation/
├── README.md
├── common/
│   ├── run_monitor_core.do
│   ├── tb_ascon_performance_monitor.vhd
│   └── tb_ascon_performance_monitor_core.vhd
├── encryption/
│   ├── run_v2_full.do
│   ├── run_v2_perf.do
│   ├── run_core_metrics_encrypt.do
│   ├── tb_wrapper_v2_full.vhd
│   ├── tb_wrapper_v2_perf.vhd
│   └── tb_wrapper_v2_core_metrics.vhd
└── decryption/
    ├── run_decrypt.do
    ├── run_decrypt_negative.do
    ├── run_wrapper_decrypt.do
    ├── run_core_metrics_decrypt.do
    ├── tb_ascon_decrypt_top_level.vhd
    ├── tb_ascon_decrypt_negative.vhd
    ├── tb_wrapper_decrypt.vhd
    ├── tb_wrapper_decrypt_perf.vhd
    └── tb_wrapper_decrypt_core_metrics.vhd
```

The directory contains eight simulation scripts and ten VHDL testbench files.

Not every testbench has a dedicated `.do` script. The verified regression workflows are defined by the eight scripts listed below.

---

## Verification Architecture

The verification environment operates at several architectural levels.

```text
                  Verification Environment
                            |
        +-------------------+-------------------+
        |                   |                   |
   Monitor Tests        Core Tests        Wrapper Tests
        |                   |                   |
  Counter behavior     ASCON algorithm     GPIO interface
  Counter resets       KAT verification    Register access
  Active cycles        Authentication      Result handling
  Elapsed cycles       Negative tests      Performance
```

### Verification Levels

| Level | Verification objective |
|---|---|
| Standalone monitor | Validate performance-counter behavior independently of the cryptographic algorithm |
| Cryptographic core | Validate encryption/decryption processing and authentication |
| FPGA wrapper | Validate byte-oriented register access, command sequencing, and result handling |
| Integrated performance | Validate cycle measurements during actual ASCON transactions |

This separation allows functional errors and measurement errors to be investigated independently.

---

## Simulation Workflows

Execute the following commands one at a time in the ModelSim Transcript.

### 1. Standalone Performance Monitor

```tcl
do simulation/common/run_monitor_core.do
```

Purpose:

- Verify standalone performance-monitor operation.
- Exercise measurement start and stop events.
- Verify elapsed and active-cycle accumulation.
- Verify accumulated measurements and reset behavior.

### 2. Full Encryption KAT Regression

```tcl
do simulation/encryption/run_v2_full.do
```

Purpose:

- Verify encryption through the byte-oriented FPGA wrapper.
- Process all 1,089 reference KAT vectors.
- Compare generated ciphertext and authentication tags against expected values.
- Exercise different associated-data and plaintext lengths.

Expected successful summary:

```text
ALL 1089 V2 KAT CASES PASSED
```

### 3. Encryption Performance Regression

```tcl
do simulation/encryption/run_v2_perf.do
```

Purpose:

- Exercise 24 selected encryption KAT vectors.
- Verify wrapper-level performance measurements.
- Evaluate initialization, associated-data processing, and plaintext-processing cycle counts.
- Investigate the effect of message and associated-data lengths.

### 4. Encryption Core Metrics

```tcl
do simulation/encryption/run_core_metrics_encrypt.do
```

Purpose:

- Observe internal cryptographic core measurements.
- Verify core service-interval latency.
- Verify active-cycle measurements.
- Compare core-level measurements with wrapper-level measurements.

### 5. Full Decryption-Core KAT Regression

```tcl
do simulation/decryption/run_decrypt.do
```

Purpose:

- Verify the standalone authenticated-decryption core.
- Recover the expected plaintext.
- Verify authentication-tag acceptance.
- Exercise all 1,089 KAT vectors.

The script supports `FIRST_COUNT` and `LAST_COUNT` settings for targeted vector runs.

The full regression uses counts 1 through 1089.

### 6. Negative Authentication Regression

```tcl
do simulation/decryption/run_decrypt_negative.do
```

Purpose:

- Verify acceptance of valid inputs.
- Verify rejection of modified authentication tags.
- Verify rejection of modified ciphertext.
- Verify rejection of modified associated data.

Four fault modes are exercised.

### 7. Decryption Wrapper Integration

```tcl
do simulation/decryption/run_wrapper_decrypt.do
```

Purpose:

- Verify the byte-oriented decryption interface.
- Exercise expected-tag loading and bank selection.
- Verify command and status handling.
- Verify authenticated plaintext release.
- Verify rejection of corrupted inputs.

### 8. Decryption Core Metrics

```tcl
do simulation/decryption/run_core_metrics_decrypt.do
```

Purpose:

- Verify internal decryption-core measurements.
- Compare wrapper-level and core-level cycle counts.
- Exercise valid and corrupted-input scenarios.
- Investigate the processing cost of authentication.

---

## Recorded Simulation Status

All eight simulation workflows have recorded passing results from the Performance verification session on 24 November 2026.

| No. | Simulation workflow | Recorded status |
|---:|---|---|
| 1 | `run_monitor_core.do` | PASS |
| 2 | `run_v2_full.do` | PASS |
| 3 | `run_v2_perf.do` | PASS |
| 4 | `run_core_metrics_encrypt.do` | PASS |
| 5 | `run_decrypt.do` | PASS |
| 6 | `run_decrypt_negative.do` | PASS |
| 7 | `run_wrapper_decrypt.do` | PASS |
| 8 | `run_core_metrics_decrypt.do` | PASS |

The simulation-verification revision is recorded under commit `5d6ef72`.

The recorded results establish the observed simulation behavior of the tested implementation.

Independent execution of every script from a clean compilation library remains part of the final reproducibility review.

---

## Recorded Functional Verification Results

Earlier baseline ModelSim results from 16 November 2026 established the following functional test coverage.

| Suite | Tested | Passed | Failed |
|---|---:|---:|---:|
| Full encryption KAT | 1,089 | 1,089 | 0 |
| Encryption performance regression | 24 | 24 | 0 |
| Full decryption-core KAT | 1,089 | 1,089 | 0 |
| Negative mode 0 — valid inputs | 1,089 | 1,089 | 0 |
| Negative mode 1 — modified tag | 1,089 | 1,089 | 0 |
| Negative mode 2 — modified ciphertext | 1,056 | 1,056 | 0 |
| Negative mode 3 — modified AD | 1,056 | 1,056 | 0 |
| Decryption wrapper integration | 8 | 8 | 0 |
| **Total** | **6,500** | **6,500** | **0** |

The total represents executed test cases across these functional suites, not 6,500 unique KAT vectors.

Additional standalone-monitor and core-metrics test cases are not included in this total.

The eight Performance workflows were subsequently reported as passing on 24 November 2026.

The earlier numerical results are retained as historical verification evidence.

---

## Authentication-Failure Verification

### Negative Test Modes

| Mode | Input modification | Expected behavior | Recorded passing cases |
|---:|---|---|---:|
| 0 | None | Accept valid authentication | 1,089 |
| 1 | Authentication tag | Reject authentication | 1,089 |
| 2 | Ciphertext | Reject authentication | 1,056 |
| 3 | Associated data | Reject authentication | 1,056 |
| **Total** | | | **4,290** |

Modes 2 and 3 each skip 33 KAT vectors because the corresponding ciphertext or associated-data field is empty.

These skips are expected and are not failures.

Mode 0 is a positive-control test included within the negative-test regression.

### Decryption Wrapper Integration

The wrapper integration suite includes eight scenarios.

| Test | Scenario | Expected result |
|---:|---|---|
| 1 | Empty ciphertext | Successful authentication |
| 2 | Associated data with empty ciphertext | Successful authentication |
| 3 | One-byte ciphertext | Correct authenticated plaintext |
| 4 | Full AD block and one-byte ciphertext | Correct authenticated plaintext |
| 5 | Full ciphertext block | Correct authenticated plaintext |
| 6 | Modified authentication tag | Authentication rejected |
| 7 | Modified ciphertext | Authentication rejected |
| 8 | Modified associated data | Authentication rejected |

The wrapper's plaintext-release behavior is a separate verification property from the standalone core's `TAG_VALID` indication.

On authentication failure, the wrapper must not expose the rejected plaintext through its readable result register.

### Decryption Wrapper Scope

The current Performance decryption wrapper supports ciphertext transactions containing 0–16 bytes.

Multi-block associated data is supported.

The standalone decryption core supports broader ciphertext-processing scenarios than the external wrapper.

Passing all 1,089 standalone decryption-core KAT vectors does not imply that all 1,089 vectors are supported through the current decryption wrapper.

---

## Performance Measurement Architecture

The Performance implementation includes the dedicated RTL module:

`rtl/common/ASCON_PERFORMANCE_MONITOR.vhd`

The monitor provides two levels of measurement.

### Wrapper-Level Metrics

| Metric | Description |
|---|---|
| `LAST_CYCLES` | Counted processing cycles of the most recently completed command |
| `TOTAL_CYCLES` | Accumulated processing cycles within the current transaction |

These counters are available through the external FPGA register interface.

| Address | Register | Format |
|---|---|---|
| 54–57 | `LAST_CYCLES` | 32-bit unsigned, little-endian |
| 58–61 | `TOTAL_CYCLES` | 32-bit unsigned, little-endian |

### Core-Level Metrics

| Metric | Description |
|---|---|
| `CORE_LAST_LATENCY` | Counted elapsed cycles within the most recent core service interval |
| `CORE_LAST_ACTIVE` | Counted active cycles within the most recent core service interval |
| `CORE_TOTAL_ACTIVE` | Accumulated active processing cycles within the current transaction |

Core-level metrics are observed using internal hierarchical simulation signals.

They are not currently mapped to the external GPIO register interface.

Unused internal monitoring logic may be removed during synthesis.

### Measurement Boundaries

```text
Complete host-to-FPGA transaction
|
+-- Host preparation and GPIO transfers
|
+-- FPGA command processing
|   |
|   +-- Wrapper control
|   +-- Cryptographic core processing
|   +-- Result handling
|
+-- Host result retrieval
```

Wrapper-level counters measure the processing intervals defined by the wrapper-generated monitoring signals.

Core-level counters measure the service intervals and activity defined by the core-monitoring signals.

Neither measurement represents complete Raspberry Pi end-to-end latency.

The monitor captures pre-edge counter values at the relevant stop events. Measurement boundaries must therefore be interpreted according to the RTL and scoreboard definitions.

---

## Recorded Encryption Performance Results

The following table records the 24 selected encryption cases from the Performance simulation results obtained on 24 November 2026.

All cycle counts are simulation-derived.

| KAT Count | AD bytes | PT bytes | INIT cycles | AD cycles | PT cycles | Wrapper total cycles | Core total active cycles |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 0 | 0 | 18 | 0 | 17 | 35 | 33 |
| 2 | 1 | 0 | 17 | 13 | 17 | 47 | 44 |
| 17 | 16 | 0 | 17 | 25 | 17 | 59 | 56 |
| 33 | 32 | 0 | 17 | 37 | 17 | 71 | 67 |
| 34 | 0 | 1 | 18 | 0 | 17 | 35 | 33 |
| 35 | 1 | 1 | 17 | 13 | 17 | 47 | 44 |
| 50 | 16 | 1 | 17 | 25 | 17 | 59 | 56 |
| 66 | 32 | 1 | 17 | 37 | 17 | 71 | 67 |
| 496 | 0 | 15 | 18 | 0 | 17 | 35 | 33 |
| 497 | 1 | 15 | 17 | 13 | 17 | 47 | 44 |
| 512 | 16 | 15 | 17 | 25 | 17 | 59 | 56 |
| 528 | 32 | 15 | 17 | 37 | 17 | 71 | 67 |
| 529 | 0 | 16 | 18 | 0 | 29 | 47 | 45 |
| 530 | 1 | 16 | 17 | 13 | 29 | 59 | 56 |
| 545 | 16 | 16 | 17 | 25 | 29 | 71 | 68 |
| 561 | 32 | 16 | 17 | 37 | 29 | 83 | 79 |
| 562 | 0 | 17 | 18 | 0 | 29 | 47 | 44 |
| 563 | 1 | 17 | 17 | 13 | 29 | 59 | 55 |
| 578 | 16 | 17 | 17 | 25 | 29 | 71 | 67 |
| 594 | 32 | 17 | 17 | 37 | 29 | 83 | 78 |
| 1057 | 0 | 32 | 18 | 0 | 41 | 59 | 56 |
| 1058 | 1 | 32 | 17 | 13 | 41 | 71 | 67 |
| 1073 | 16 | 32 | 17 | 25 | 41 | 83 | 79 |
| 1089 | 32 | 32 | 17 | 37 | 41 | 95 | 90 |

### Observations

- Initialization requires 17 or 18 counted wrapper cycles in the recorded cases.
- The associated-data processing count increases with the number of required block-processing operations.
- Plaintext lengths of 0, 1, and 15 bytes produce identical wrapper-level cycle counts for matching associated-data lengths.
- Crossing a full-block boundary increases the recorded processing cost.
- The wrapper total and core total active measurements differ because they use different measurement boundaries.
- The 16-byte and 17-byte cases have identical wrapper totals for matching AD lengths, but their core active measurements differ by one cycle.

These observations describe the recorded implementation and must not be generalized to all ASCON architectures.

---

## Recorded Decryption Performance Results

Representative valid decryption cases from the Performance simulation session are listed below.

| KAT Count | AD bytes | CT bytes | Wrapper total cycles | Core total active cycles |
|---:|---:|---:|---:|---:|
| 1 | 0 | 0 | 35 | 33 |
| 2 | 1 | 0 | 47 | 44 |
| 34 | 0 | 1 | 35 | 33 |
| 50 | 16 | 1 | 59 | 56 |
| 529 | 0 | 16 | 47 | 45 |

### Corrupted-Input Measurements

| KAT Count | Fault | Wrapper total cycles | Core total active cycles |
|---:|---|---:|---:|
| 34 | Modified authentication tag | 35 | 33 |
| 34 | Modified ciphertext | 35 | 33 |
| 2 | Modified associated data | 47 | 44 |

The recorded corrupted-input scenarios were rejected while producing the same measured cycle counts as their corresponding valid cases.

These selected results do not establish constant-time behavior across all possible inputs or resistance to timing and other side-channel attacks.

---

## Encryption and Decryption Comparison

For the selected common test cases, encryption and authenticated decryption produced identical wrapper total and core total active cycle counts.

| KAT Count | ENC wrapper cycles | DEC wrapper cycles | ENC core active cycles | DEC core active cycles |
|---:|---:|---:|---:|---:|
| 1 | 35 | 35 | 33 | 33 |
| 2 | 47 | 47 | 44 | 44 |
| 34 | 35 | 35 | 33 | 33 |
| 50 | 59 | 59 | 56 | 56 |
| 529 | 47 | 47 | 45 | 45 |

The results indicate equal counted processing intervals for these selected cases.

They do not establish identical hardware resource utilization, critical-path delay, maximum operating frequency, or power consumption.

Those properties require separate FPGA implementation reports.

---

## Conversion of Cycle Counts to Processing Time

At the nominal FPGA clock frequency of 100 MHz:

```text
Clock period = 1 / 100,000,000
             = 10 ns
```

Processing time is calculated as:

```text
Processing time (ns) = Measured cycles × 10

Processing time (µs) = Measured cycles / 100
```

### Representative Processing Times

| KAT Count | Wrapper cycles | Wrapper time | Core active cycles | Core active time |
|---:|---:|---:|---:|---:|
| 1 | 35 | 350 ns | 33 | 330 ns |
| 34 | 35 | 350 ns | 33 | 330 ns |
| 529 | 47 | 470 ns | 45 | 450 ns |
| 561 | 83 | 830 ns | 79 | 790 ns |
| 562 | 47 | 470 ns | 44 | 440 ns |
| 1057 | 59 | 590 ns | 56 | 560 ns |
| 1089 | 95 | 950 ns | 90 | 900 ns |

These values are calculated from simulation cycle counts and the nominal clock period.

They are not physical board measurements.

---

## Effective Processing Throughput

Effective payload throughput for a nonzero measured interval is calculated as:

```text
Throughput (bit/s) =
    Payload bytes × 8 × Clock frequency
    -----------------------------------
              Measured cycles
```

At 100 MHz:

```text
Throughput (Mbit/s) =
    Payload bytes × 800
    -------------------
      Measured cycles
```

### Representative Encryption Throughput

| KAT Count | AD bytes | PT bytes | Wrapper throughput (Mbit/s) | Core-active throughput (Mbit/s) |
|---:|---:|---:|---:|---:|
| 34 | 0 | 1 | 22.86 | 24.24 |
| 529 | 0 | 16 | 272.34 | 284.44 |
| 561 | 32 | 16 | 154.22 | 162.03 |
| 562 | 0 | 17 | 289.36 | 309.09 |
| 1057 | 0 | 32 | 433.90 | 457.14 |
| 1089 | 32 | 32 | 269.47 | 284.44 |

The numerator includes plaintext payload bits only.

The wrapper denominator includes the accumulated measured initialization, associated-data processing, message processing, and finalization intervals.

The core-active denominator includes the accumulated measured active-core intervals.

Core-active throughput is an activity-normalized metric and must not be confused with elapsed end-to-end throughput.

The calculations exclude external GPIO communication time.

For zero-length payloads, processing latency remains meaningful, while payload throughput is zero.

### Reporting Requirements

Every reported throughput value should specify:

- The selected measurement counter.
- The clock frequency.
- Payload length.
- Associated-data length.
- Included processing stages.
- Whether authentication overhead is included.
- Whether external communication overhead is included.

---

## Testbench and Compilation Notes

### Duplicate Wrapper Entity Names

Both files:

- `rtl/interfaces/wrapper_encrypt.vhd`
- `rtl/interfaces/wrapper_decrypt.vhd`

declare an entity named `wrapper`.

They represent alternative FPGA configurations.

Compile only the selected wrapper into the corresponding simulation library.

Compiling both wrappers into the same library can replace the previously compiled design unit.

### Full Encryption Testbench Entity

The file:

`simulation/encryption/tb_wrapper_v2_full.vhd`

defines the entity:

`tb_wrapper_v2`

Therefore, the full encryption script correctly loads:

```tcl
vsim work.tb_wrapper_v2
```

The difference between the source filename and entity name is intentional.

### Performance Monitor Dependency

Both Performance wrappers instantiate:

`ASCON_PERFORMANCE_MONITOR`

The monitor must be compiled before the selected wrapper.

During the Performance reproducibility review on 29 November 2026, the missing monitor compilation command was added to:

`simulation/encryption/run_v2_full.do`

The required command is:

```tcl
vcom -2008 rtl/common/ASCON_PERFORMANCE_MONITOR.vhd
```

This correction removes the identified dependency on a previously compiled monitor design unit.

It does not change the synthesizable RTL or the testbench's functional verification logic.

### VHDL-2008 External Aliases

The following testbenches use hierarchical external aliases to observe internal performance-monitoring signals:

- `tb_wrapper_v2_core_metrics.vhd`
- `tb_wrapper_decrypt_core_metrics.vhd`

During the November 2026 verification session, the alias declarations were moved into the corresponding scoreboard processes to resolve ModelSim elaboration compatibility problems.

These modifications affect simulation observation only.

The synthesizable cryptographic and monitoring RTL was not modified by the alias corrections.

### Simulation Termination

Some testbenches terminate using `std.env.finish`.

ModelSim may display:

```text
Break in Process
```

after a successful simulation summary.

This message alone does not establish a failure.

Assess the explicit test summaries, assertion messages, and error counts before determining the result.

---

## Clean-Library Reproducibility

For an independent simulation check, start from the repository root.

Before deleting a library, ensure that `work` refers to the disposable local ModelSim compilation library for this repository.

```tcl
catch {quit -sim}

if {[file exists work]} {
    vdel -lib work -all
}
```

Then execute the selected `.do` script.

For example:

```tcl
do simulation/encryption/run_v2_full.do
```

The purpose of this procedure is to detect missing compilation dependencies that could otherwise be hidden by previously compiled design units.

The full clean-library review should be performed independently for each simulation workflow before final reproducibility sign-off.

Previously recorded passing functional results remain valid evidence of those earlier simulation runs.

---

## Preserving Verification Evidence

For each reference release:

1. Check out the intended Git branch, tag, or commit.
2. Record the exact source revision.
3. Record the simulator version and operating environment.
4. Run the applicable simulation workflows.
5. Confirm the expected test counts and passing summaries.
6. Preserve relevant console logs and performance measurements.
7. Record any skipped cases and their reasons.
8. Record simulation limitations and unresolved issues.

Generated simulator libraries, temporary waveform databases, and disposable compilation outputs should not be committed to the repository.

Relevant verification summaries and selected logs may be preserved under `reports/`.

---

## Verification Limitations

The recorded simulation results establish the tested functional and measurement behavior of the VHDL implementation.

They do not independently establish:

- Correct operation on physical FPGA hardware.
- Complete external GPIO timing or CDC safety.
- Post-route timing closure.
- Preservation of unused internal counters after synthesis.
- Validated maximum operating frequency.
- Physical board power consumption.
- Constant-time operation across all possible inputs.
- Side-channel resistance.
- Cryptographic security certification.

Separate synthesis, implementation, bitstream generation and physical functional verification have been completed for DE10-Lite. See the [encryption log](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/tree/altera-performance/reports/encryption/hardware) and [decryption log](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/tree/altera-performance/reports/decryption/hardware). The archived simulation results remain distinct from the hardware campaign.

---

## Related Documentation

| Document | Purpose |
|---|---|
| [../README.md](../README.md) | Performance implementation overview |
| [../rtl/README.md](../rtl/README.md) | RTL architecture and performance-monitoring logic |
| [../constraints/README.md](../constraints/README.md) | FPGA constraints and external interface assumptions |
| [../software/README.md](../software/README.md) | Raspberry Pi verification and counter readback |
| [../scripts/README.md](../scripts/README.md) | Automated FPGA build workflows |
| [../reports/README.md](../reports/README.md) | FPGA implementation reports and comparative evaluation |

---

**Implementation variant:** Performance  
**Algorithm:** Ascon-AEAD128  
**Simulation tool:** ModelSim 2020.1  
**Language:** VHDL-2008  
**Recorded passing simulation workflows:** 8  
**Nominal clock frequency:** 100 MHz  
**Git branch:** `performance`  
**Basic reference:** `basys3-basic-v1.1`  
**Basys3 Performance reference release:** `basys3-performance-v1.0`