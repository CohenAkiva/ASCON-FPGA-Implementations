# Raspberry Pi Software — ASCON Performance Verification

## Overview

This directory contains Python utilities for functional hardware verification and performance measurement of the ASCON-AEAD128 encryption and authenticated-decryption implementations targeting the Terasic DE10-Lite (Altera MAX 10) FPGA board.

The Raspberry Pi 5 communicates with the FPGA through a byte-oriented GPIO register interface.

The software extends the Basic reference implementation by supporting FPGA performance-counter readback, latency calculations, throughput measurements, and structured hardware test reports.

### Main objectives

- Verify encryption outputs against reference known-answer test (KAT) vectors.
- Verify authenticated decryption.
- Verify rejection of corrupted authentication tags.
- Read FPGA command-level and transaction-level cycle counters.
- Validate consistency between individual command measurements and cumulative cycle counts.
- Calculate FPGA processing latency and effective payload throughput.
- Measure host-side transaction execution time.
- Compare valid-tag and invalid-tag processing cycles.
- Preserve structured results for reproducible engineering analysis.

**Current build status (2026-12-20):** both MAX 10 Performance reference SOFs have been generated and archived; the reported hardware regressions passed (2,211/2,211 full tests). Use [the reference SOFs](../bitstreams/README.md).

**Verification scope:** These programs are hardware test utilities, not RTL simulation testbenches. Successful ModelSim simulations do not establish successful physical hardware execution of these Python utilities.

## Directory Structure

```text
software/
├── README.md
├── encryption/
│   └── ascon_kat_v2.py
└── decryption/
    ├── test_ascon_decrypt_pi.py
    └── test_ascon_decrypt_report.py
```

| File | Purpose |
|---|---|
| `encryption/ascon_kat_v2.py` | Encryption KAT verification and performance CSV generation |
| `decryption/test_ascon_decrypt_pi.py` | Single-case authenticated-decryption verification and reusable GPIO interface |
| `decryption/test_ascon_decrypt_report.py` | Multi-vector decryption verification, performance statistics, and TXT/CSV report generation |

The reference KAT file is located at:

```text
verification/KAT/LWC_AEAD_KAT_128_128.txt
```

All execution examples assume the repository root as the current working directory.

## Target Platform

| Parameter | Configuration |
|---|---|
| Host controller | Raspberry Pi 5 |
| FPGA board | Terasic DE10-Lite |
| FPGA device | Altera MAX 10 `10M50DAF484C7G` |
| Implementation variant | Performance |
| Nominal FPGA clock | 50 MHz |
| Nominal clock period | 20 ns |
| GPIO logic standard | 3.3-V LVTTL |
| Address bus | 6 bits |
| Input data bus | 8 bits |
| Output data bus | 8 bits |
| Python version | Python 3.9 or later |
| GPIO library | gpiozero |
| GPIO backend | lgpio |

The FPGA uses its onboard 50 MHz clock. The onboard KEY0 button provides the active-low `RESET_N` signal; no Raspberry Pi reset wire is required. The encryption and decryption utilities both use `CLOCK_HZ = 50_000_000`, and the decryption report imports this constant from the single-case utility.

The configured clock frequency is used for performance calculations. It does not independently establish timing closure or maximum operating frequency.

## Software Installation

On a compatible Raspberry Pi OS installation:

```bash
sudo apt update
sudo apt install python3-gpiozero python3-lgpio
```

Verify the Python installation:

```bash
python3 --version
```

Verify the required GPIO imports:

```bash
python3 -c "from gpiozero import DigitalInputDevice, DigitalOutputDevice; from gpiozero.pins.lgpio import LGPIOFactory; print('GPIO imports OK')"
```

Successful imports do not establish correct GPIO permissions, physical wiring, or FPGA communication.

Both GPIO interface implementations explicitly use the `LGPIOFactory` backend.

Input devices are configured with:

```python
pull_up=None
active_state=True
```

The GPIO pins are configured for their intended input or output direction.

## GPIO Pin Mapping

All pin numbers used by the Python scripts are BCM GPIO numbers, not physical Raspberry Pi header pin numbers.

Bus arrays are ordered from least significant bit to most significant bit.

| Signal | BCM GPIO pins |
|---|---|
| `ADDRESS[5:0]` | 17, 27, 22, 23, 24, 25 |
| `DATA_IN[7:0]` | 5, 6, 13, 19, 26, 12, 16, 20 |
| `DATA_OUT[7:0]` | 21, 4, 18, 14, 15, 7, 8, 9 |
| `TO_WRITE` | 10 |
| `TO_READ` | 11 |

The data and address buses, GPIO directions, strobe timing, and register protocol preserve the Altera Basic physical interface. The Performance-specific counter addresses and readback operations are retained from the Basys3 Performance implementation.

No additional GPIO connections are required for performance measurements.

For the complete FPGA package-pin, JP1, BCM, and physical-header mapping, see:

[FPGA Constraints and Wiring](../constraints/README.md)

## Electrical Requirements

- Connect a common ground between Raspberry Pi and DE10-Lite.
- Use 3.3 V GPIO logic levels.
- Do not connect 5 V signals to the GPIO interface.
- Do not connect the boards' 3.3 V supply rails together.
- Power both boards through their intended power supplies.
- Power off both boards before modifying wiring.
- Verify all GPIO directions and physical pin assignments.
- Ensure that SPI, UART, or other peripheral functions do not conflict with the selected GPIO pins.
- Load the correct Performance encryption or decryption bitstream before executing the corresponding utility.

## GPIO Communication Protocol

The Raspberry Pi accesses FPGA registers through an address bus, an input data bus, an output data bus, and separate read/write strobes.

### Write operation

1. Set the register address.
2. Set the input data byte.
3. Wait for the configured GPIO hold time.
4. Assert `TO_WRITE`.
5. Wait for the configured GPIO hold time.
6. Deassert `TO_WRITE`.
7. Wait before starting the next operation.

### Read operation

1. Set the register address.
2. Wait for the configured GPIO hold time.
3. Assert `TO_READ`.
4. Wait for the FPGA output to settle.
5. Sample the eight output GPIO pins.
6. Deassert `TO_READ`.
7. Wait before starting the next operation.

### GPIO hold time

| Parameter | Value |
|---|---|
| Default hold time | 5 ms |
| Minimum accepted hold time | 1 ms |
| Command-line option | `--hold-ms` |

The GPIO hold time is a host-side communication parameter. It does not change the FPGA system clock or the internal ASCON processing cycle count.

The Raspberry Pi GPIO interface is asynchronous to the FPGA clock. The host maintains stable address and data values around the read/write strobes.

The wrappers implement synchronized strobe detection. Physical interface reliability and complete external timing coverage remain separate verification requirements.

## Register Interface

| Address | Register or function | Access |
|---|---|---|
| 0–15 | KEY | Write |
| 0–15 | Ciphertext or authenticated plaintext | Read |
| 16–31 | NONCE | Write |
| 16–31 | Authentication tag in encryption | Read |
| 32–47 | Input payload or expected tag | Write |
| 48 | COMMAND | Write |
| 49 | STATUS | Read |
| 50 | DATA_BYTES | Write |
| 51 | FLAGS | Write |
| 52 | INIT_HAS_AD | Write |
| 53 | RESULT_BYTES | Read |
| 54–57 | LAST_CYCLES | Read |
| 58–61 | TOTAL_CYCLES | Read |
| 62 | TAG_BANK, decryption only | Read/write |

The VHDL wrapper source is authoritative for the complete register behavior.

### Command Register

| Value | Operation |
|---|---|
| `0x01` | Initialize transaction |
| `0x02` | Process input block |

### Block Flags

| Bit | Function |
|---|---|
| 0 | Associated-data block |
| 1 | Final block |

### Status Register

| Bit | Mask | Function |
|---|---|---|
| 0 | `0x01` | READY |
| 1 | `0x02` | RESULT_VALID |
| 2 | `0x04` | TRANSACTION_DONE |
| 3 | `0x08` | ERROR |
| 4 | `0x10` | AUTH_VALID, decryption only |
| 5 | `0x20` | TAG_BANK, decryption only |

The host waits for command completion before reading the associated performance measurements.

An authentication rejection is an expected cryptographic outcome in a negative test and must not be confused with a wrapper protocol error.

## Performance Counter Interface

The Performance wrappers expose two 32-bit counters through the existing GPIO interface.

| Register | Addresses | Description |
|---|---|---|
| `LAST_CYCLES` | 54–57 | Cycle count of the most recently completed command |
| `TOTAL_CYCLES` | 58–61 | Cumulative command cycles for the current transaction |

Both counters use little-endian byte ordering.

For example:

| Address | LAST_CYCLES bits |
|---|---|
| 54 | 7:0 |
| 55 | 15:8 |
| 56 | 23:16 |
| 57 | 31:24 |

The Python utilities reconstruct the 32-bit value using:

```python
def read_u32(self, base):
    return int.from_bytes(
        self.read_bytes(base, 4),
        byteorder="little"
    )
```

Counter values are read after command completion, while the corresponding measurements are stable.

A new accepted initialization command resets the cumulative transaction measurement.

The counters are finite-width unsigned values and can wrap after exceeding their 32-bit range.

### Measurement Scope

The exposed counters measure wrapper-level command processing according to the performance monitor's RTL event definitions.

They do not include:

- Raspberry Pi GPIO transfer time.
- Host-side waiting between commands.
- KAT parsing time.
- CSV or text report generation.
- FPGA programming time.

The additional internal core-level metrics are not mapped to GPIO registers:

- `CORE_LAST_LATENCY`
- `CORE_LAST_ACTIVE`
- `CORE_TOTAL_ACTIVE`

These metrics are available through the corresponding RTL simulation instrumentation, not through the current Raspberry Pi utilities.

## Performance Metrics

### Initialization cycles

Number of measured FPGA clock cycles associated with the initialization command.

### Associated-data cycles

Sum of the measured cycles associated with all AD processing commands.

### Payload processing cycles

Sum of the measured cycles associated with plaintext or ciphertext processing commands.

For decryption, the final ciphertext command includes authentication processing.

### Total cycles

For encryption:

```text
TOTAL_CYCLES = INIT_CYCLES + AD_CYCLES + PT_CYCLES
```

For decryption:

```text
TOTAL_CYCLES = INIT_CYCLES + AD_CYCLES + CT_CYCLES
```

The Python utilities compare the calculated sum against the cumulative FPGA counter.

A counter mismatch is treated as a verification error.

### FPGA processing latency

```text
Latency [ns] = TOTAL_CYCLES × 20
```

This calculation assumes the DE10-Lite nominal FPGA clock frequency of 50 MHz. For identical cycle counts and payload size, the calculated FPGA latency doubles and effective FPGA throughput halves relative to the Basys3 100 MHz reference; host timings are measured independently.

More generally:

```text
Latency [s] = TOTAL_CYCLES / CLOCK_HZ
```

The result represents cumulative measured command processing time, not complete elapsed time from the first GPIO write to the final GPIO read.

### Effective payload throughput

```text
Throughput [Mbit/s] =
    (8 × Payload_Bytes × CLOCK_HZ)
    / (TOTAL_CYCLES × 1,000,000)
```

The metric includes the measured initialization and associated-data processing overhead.

Associated-data bytes and authentication-tag bytes are not included in the payload numerator.

For empty payloads, the effective payload throughput is zero.

### Authenticated output throughput

For decryption:

```text
Authenticated_Throughput [Mbit/s] =
    (8 × Released_Bytes × CLOCK_HZ)
    / (TOTAL_CYCLES × 1,000,000)
```

A rejected transaction has zero authenticated output throughput because no plaintext is released.

Its input processing throughput may still be nonzero.

### Host transaction time

The Python utilities use:

```python
time.perf_counter_ns()
```

Host transaction measurements include GPIO operations, command polling, counter readback, and script-specific result reads.

They exclude interactive reset prompts, KAT parsing, and report generation outside the measured transaction.

Host measurements depend on Raspberry Pi execution, operating-system scheduling, GPIO configuration, and the selected hold time.

Encryption and decryption host timings should not be compared without accounting for their different verification and readback operations.

## Encryption Hardware KAT Runner

**File:** `encryption/ascon_kat_v2.py`

The encryption utility:

1. Parses reference KAT records.
2. Writes the key and nonce.
3. Initializes the encryption transaction.
4. Processes associated data in blocks of up to 16 bytes.
5. Processes plaintext in blocks of up to 16 bytes.
6. Reads the ciphertext and authentication tag.
7. Compares both outputs against the reference KAT.
8. Reads and validates the performance counters.
9. Calculates FPGA processing latency and throughput.
10. Saves the results in a CSV report.

### Run a single KAT

```bash
python3 software/encryption/ascon_kat_v2.py verification/KAT/LWC_AEAD_KAT_128_128.txt --count 529
```

### Run the first 10 KAT records

```bash
python3 software/encryption/ascon_kat_v2.py verification/KAT/LWC_AEAD_KAT_128_128.txt --limit 10
```

### Run the complete reference KAT set

```bash
python3 software/encryption/ascon_kat_v2.py \
verification/KAT/LWC_AEAD_KAT_128_128.txt \
--limit 1089 \
--output ascon_encrypt_full.csv
```

### Command-line options

| Option | Default | Description |
|---|---|---|
| `--count` | None | Select a specific KAT Count |
| `--limit` | 10 | Maximum number of selected records |
| `--hold-ms` | 5 | GPIO phase hold time in milliseconds |
| `--output` | `ascon_encrypt_performance.csv` | Output CSV filename |

When `--count` is specified, it takes precedence over `--limit`.

The utility stops on a functional mismatch or communication error.

**Output handling:** The encryption utility opens its CSV output in write mode. Use a unique output filename to avoid overwriting an earlier report.

### Encryption CSV Fields

| Field | Description |
|---|---|
| `count` | KAT identifier |
| `ad_bytes` | Associated-data length |
| `pt_bytes` | Plaintext length |
| `passed` | Functional verification result |
| `init_cycles` | Initialization cycles |
| `ad_cycles` | Associated-data cycles |
| `pt_cycles` | Plaintext processing cycles |
| `total_cycles` | Cumulative transaction cycles |
| `latency_ns` | Calculated FPGA processing time |
| `throughput_mbps` | Effective FPGA payload throughput |
| `host_time_ms` | Measured host transaction time |
| `host_throughput_mbps` | Effective host payload throughput |

## Decryption Single-Case Hardware Test

**File:** `decryption/test_ascon_decrypt_pi.py`

This utility provides a reusable GPIO interface and a built-in authenticated-decryption test based on KAT Count 34.

### Reference test vector

| Parameter | Value |
|---|---|
| KAT Count | 34 |
| Associated data | Empty |
| Ciphertext | `E8` |
| Expected plaintext | `20` |
| Expected tag | `DD576ABA1CD3E6FC704DE02AEDB79588` |

### Positive authentication test

```bash
python3 software/decryption/test_ascon_decrypt_pi.py
```

The expected behavior is:

- Authentication succeeds.
- `AUTH_VALID` is asserted.
- `RESULT_VALID` is asserted.
- The reported plaintext length is correct.
- The plaintext matches the reference KAT.

### Negative authentication test

```bash
python3 software/decryption/test_ascon_decrypt_pi.py --negative
```

The negative test flips one bit in the expected authentication tag.

The expected behavior is:

- Authentication is rejected.
- `AUTH_VALID` is deasserted.
- `RESULT_VALID` is deasserted.
- The reported plaintext length is zero.
- Reading the plaintext register returns zero bytes.
- No wrapper protocol error is asserted.

The utility also checks the plaintext register after initialization and before authentication processing.

This is a sampled interface-level check, not exhaustive proof that plaintext can never be exposed at any intermediate time.

### Adjust GPIO hold time

```bash
python3 software/decryption/test_ascon_decrypt_pi.py --hold-ms 1
```

### Reusable Python Interface

The file provides:

| Function | Purpose |
|---|---|
| `Interface.write()` | Write an FPGA register |
| `Interface.read()` | Read an FPGA register |
| `Interface.read_u32()` | Read a little-endian 32-bit value |
| `Interface.wait_status()` | Poll the FPGA status register |
| `Interface.send_command()` | Execute a command and read its cycle count |
| `Interface.initialize()` | Load transaction parameters and initialize |
| `Interface.process_block()` | Process an AD or ciphertext block |
| `Interface.decrypt()` | Execute a complete authenticated-decryption transaction |
| `verify_result()` | Validate functional and authentication results |
| `print_performance()` | Display performance measurements |

## Decryption Multi-Vector Report

**File:** `decryption/test_ascon_decrypt_report.py`

This utility imports the reusable decryption interface from `test_ascon_decrypt_pi.py`.

Both files must remain in the same directory.

The report utility supports:

- Reference KAT parsing and validation.
- Selection of supported ciphertext lengths.
- Positive authentication tests.
- Corrupted-tag rejection tests.
- Per-command performance measurements.
- TXT and CSV report generation.
- Positive/negative cycle-count comparison.
- Aggregate performance statistics.
- KAT file identification using SHA-256.
- Operator-supplied FPGA build revision.
- Incremental report writing.
- Stop-on-failure behavior.
- Protection against overwriting existing report files.

### Decryption Scope Limitation

The current Performance decryption wrapper supports one final ciphertext block per transaction.

The supported ciphertext length is 0–16 bytes.

Associated data may span multiple blocks.

For the current reference KAT dataset:

| Category | Number of records |
|---|---:|
| Total KAT records | 1,089 |
| Supported ciphertext lengths | 561 |
| Unsupported ciphertext lengths | 528 |
| Full positive test set | 561 |
| Full corrupted-tag test set | 561 |
| Combined hardware test set | 1,122 |

Unsupported records are excluded rather than classified as failed tests.

The restriction applies to the current authenticated-decryption wrapper interface, not necessarily to the underlying ASCON decryption core.

### Run a limited positive test set

```bash
python3 software/decryption/test_ascon_decrypt_report.py \
verification/KAT/LWC_AEAD_KAT_128_128.txt \
--max-cases 20
```

### Run positive and negative tests

```bash
python3 software/decryption/test_ascon_decrypt_report.py \
verification/KAT/LWC_AEAD_KAT_128_128.txt \
--max-cases 20 \
--negative
```

This command schedules 40 transactions when 20 eligible vectors are available.

### Run the complete supported test set

```bash
python3 software/decryption/test_ascon_decrypt_report.py \
verification/KAT/LWC_AEAD_KAT_128_128.txt \
--max-cases 561 \
--negative \
--revision ACTUAL_BUILD_ID \
--output ascon_decrypt_full.txt \
--csv ascon_decrypt_full.csv
```

The revision value must correspond to the actual FPGA build under test. Replace the placeholder with the actual Altera Performance build identity.

### Command-line options

| Option | Default | Description |
|---|---|---|
| `--max-cases` | 20 | Maximum number of eligible KAT vectors |
| `--start-count` | 1 | Minimum selected KAT Count |
| `--negative` | Disabled | Also execute a corrupted-tag test |
| `--hold-ms` | 5 | GPIO phase hold time in milliseconds |
| `--output` | `ascon_decrypt_performance.txt` | Detailed text report |
| `--csv` | `ascon_decrypt_performance.csv` | Structured CSV report |
| `--revision` | `not recorded` | Operator-supplied FPGA build revision |

The utility rejects existing output filenames to preserve previous measurements.

### Decryption CSV Fields

| Field | Description |
|---|---|
| `count` | KAT identifier |
| `mode` | POSITIVE or NEGATIVE |
| `ad_bytes` | Associated-data length |
| `ct_bytes` | Ciphertext length |
| `passed` | Verification result |
| `status` | FPGA status register |
| `authenticated` | Authentication result |
| `valid` | Result-valid flag |
| `done` | Transaction completion flag |
| `error` | Wrapper error flag |
| `length` | Reported output length |
| `init_cycles` | Initialization cycles |
| `ad_cycles` | Associated-data cycles |
| `ct_cycles` | Ciphertext and authentication cycles |
| `total_cycles` | Cumulative transaction cycles |
| `latency_ns` | Calculated FPGA processing time |
| `throughput_mbps` | Effective ciphertext input throughput |
| `authenticated_throughput_mbps` | Authenticated plaintext output throughput |
| `host_time_ms` | Measured host transaction time |
| `host_throughput_mbps` | Effective host input throughput |
| `error_message` | Recorded exception, when applicable |

### Detailed Text Report

The text report records:

- Execution timestamp.
- Host platform and Python version.
- Operator-supplied FPGA build revision.
- Nominal FPGA clock frequency.
- GPIO hold time.
- KAT filename and SHA-256 digest.
- Selected and unsupported record counts.
- Input and output data for each transaction.
- Authentication and functional verification results.
- Individual and cumulative cycle measurements.
- Positive/negative performance comparisons.
- Aggregate performance statistics.
- Final execution summary.

Only public reference KAT data should be used with these detailed test logs. Do not record production cryptographic keys or sensitive plaintext in test reports.

## Positive and Negative Performance Comparison

For each successfully completed positive/negative test pair, the report calculates:

```text
Cycle_Difference =
    Invalid_Tag_Cycles - Valid_Tag_Cycles
```

The final summary records:

- Equal-cycle pairs.
- Different-cycle pairs.

A difference in cycle counts is recorded for engineering investigation rather than automatically classified as a functional failure.

Equal cycle counts in the tested cases do not establish constant-time behavior or resistance to timing, power, electromagnetic, or other side-channel attacks.

## Aggregate Performance Statistics

The report calculates separate statistics for positive and negative tests.

Only passing tests contribute to the performance aggregates.

The recorded statistics include:

- Number of passing tests.
- Total input payload bytes.
- Total authenticated output bytes.
- Cumulative processing cycles.
- Minimum, maximum, and average cycles.
- Aggregate input throughput.
- Aggregate authenticated output throughput.
- Total measured host transaction time.

Aggregate throughput is calculated from the sum of payload bytes and the sum of measured cycles:

```text
Aggregate_Throughput [Mbit/s] =
    (8 × Sum_Payload_Bytes × CLOCK_HZ)
    / (Sum_Total_Cycles × 1,000,000)
```

This avoids incorrectly using an unweighted arithmetic average of individual transaction throughput values.

## Simulation Reference Measurements

The following values are historical Basys3 reference measurements from previous RTL simulations at a nominal clock frequency of 100 MHz (10 ns testbench period). These are retained unchanged as the simulation reference, not 50 MHz Altera results. If the same cycle counts are obtained on MAX 10, the 50 MHz latency and throughput must be recalculated as described above.

They are not new Raspberry Pi hardware measurements.

| KAT Count | AD bytes | Payload bytes | Total cycles | Processing time (ns) | Payload throughput (Mbit/s) |
|---|---:|---:|---:|---:|---:|
| 1 | 0 | 0 | 35 | 350 | 0 |
| 2 | 1 | 0 | 47 | 470 | 0 |
| 34 | 0 | 1 | 35 | 350 | 22.86 |
| 50 | 16 | 1 | 59 | 590 | 13.56 |
| 529 | 0 | 16 | 47 | 470 | 272.34 |
| 1089 | 32 | 32 | 95 | 950 | 269.47 |

KAT Count 1089 applies to the encryption wrapper. Its payload length exceeds the current decryption wrapper's supported ciphertext length.

For the complete simulation methodology and recorded results, see:

[Simulation and Verification](../simulation/README.md)

## Recommended Hardware Verification Sequence

After compilation and interface/report review:

1. Verify the FPGA and Raspberry Pi wiring.
2. Confirm the selected GPIO configuration.
3. Program the Performance encryption bitstream.
4. Press and release DE10-Lite KEY0.
5. Run a single encryption KAT.
6. Compare the hardware cycle measurements with simulation.
7. Run a limited encryption regression.
8. Run the complete encryption KAT set.
9. Program the Performance decryption bitstream.
10. Press and release DE10-Lite KEY0.
11. Run the single-case positive decryption test.
12. Run the single-case negative decryption test.
13. Run a limited multi-vector decryption regression.
14. Run the complete supported positive/negative test set.
15. Preserve the generated reports and hardware configuration information.

The multi-vector utilities initialize each transaction independently without requesting a physical reset between every test.

Repeated transaction behavior must be verified on the physical implementation.

## Syntax Verification Without Hardware

The Python source files can be checked without connecting the FPGA or installing the GPIO libraries on the development computer.

From the repository root:

```bash
python -m py_compile software/encryption/ascon_kat_v2.py
python -m py_compile software/decryption/test_ascon_decrypt_pi.py
python -m py_compile software/decryption/test_ascon_decrypt_report.py
```

Use `python3` instead of `python` where required.

Successful compilation verifies Python syntax only.

It does not verify GPIO access, imported dependencies, functional correctness, performance-counter behavior, or physical hardware operation.

Generated Python cache files should not be committed to the repository.

Recommended `.gitignore` entries:

```gitignore
__pycache__/
*.pyc
*.pyo
```

## Comparison with Basic

| Capability | Basic | Performance |
|---|---|---|
| Raspberry Pi GPIO communication | Supported | Supported |
| Physical GPIO mapping | Same | Same |
| Encryption KAT verification | Supported | Supported |
| Authenticated-decryption verification | Supported | Supported |
| Corrupted-tag rejection tests | Supported | Supported |
| FPGA cycle-counter readback | Not supported | Supported |
| Per-stage cycle measurements | Not supported | Supported |
| FPGA latency calculation | Not supported | Supported |
| FPGA throughput calculation | Not supported | Supported |
| Host transaction timing | Not included | Supported |
| Positive/negative cycle comparison | Not included | Supported |
| Structured performance CSV reports | Not included | Supported |
| Aggregate performance statistics | Not included | Supported |

The Performance utilities require the matching Performance bitstream.

Loading a Basic bitstream may result in zero cycle-counter readback and a verification error.

## Reproducibility and Report Preservation

For each physical hardware verification session, record:

- Git branch, commit, and release tag.
- FPGA bitstream identity and checksum.
- Quartus Prime version and implementation configuration.
- FPGA clock frequency.
- Raspberry Pi model and operating-system version.
- Python, gpiozero, and lgpio versions.
- QSF/SDC revision and wiring configuration.
- GPIO hold time.
- Reference KAT file and SHA-256 digest.
- Exact execution command.
- Selected KAT records.
- Execution date.
- Functional verification results.
- Performance measurements.
- Any errors, interruptions, or unsupported cases.

The decryption report automatically records some of this information. The remaining build and hardware details must be recorded separately.

Generated hardware reports should be preserved separately from synthesis, implementation, and simulation reports.

Do not label expected or simulated results as measured hardware results.

## Recorded hardware run commands (DE10-Lite, operator-reported 2026-12-20)

The three Python scripts and KAT file were placed together under `/home/raspberrypi/ASCON/altera Performance`. Use the matching automatic encryption or decryption SOF; stop any running hardware test before switching images. Press and release KEY0 when prompted. The commands below reproduce the saved filenames. Encryption uses `tee` for TXT in addition to its automatic CSV; the decryption report utility writes TXT and CSV directly. In Bash, `set -o pipefail` is recommended so a pipeline cannot hide a Python error. Use fresh output paths if repeating an archived run.

```bash
cd "/home/raspberrypi/ASCON/altera Performance"
set -o pipefail
# Encryption image (20261220_162028)
python3 -u ascon_kat_v2.py LWC_AEAD_KAT_128_128.txt --count 529 --output performance_encryption_count529.csv | tee performance_encryption_count529.txt
python3 -u ascon_kat_v2.py LWC_AEAD_KAT_128_128.txt --limit 10 --output performance_encryption_10_cases.csv | tee performance_encryption_10_cases.txt
python3 -u ascon_kat_v2.py LWC_AEAD_KAT_128_128.txt --limit 1089 --output performance_encryption_full_1089.csv | tee performance_encryption_full_1089.txt
# Switch to decryption image (20261220_162618)
python3 -u test_ascon_decrypt_pi.py | tee performance_decryption_positive.txt
python3 -u test_ascon_decrypt_pi.py --negative | tee performance_decryption_negative.txt
python3 test_ascon_decrypt_report.py LWC_AEAD_KAT_128_128.txt --max-cases 10 --negative --output performance_decryption_10_cases.txt --csv performance_decryption_10_cases.csv --revision d29a5cc4cbb3dffac6270d0130de161015f7f189
python3 test_ascon_decrypt_report.py LWC_AEAD_KAT_128_128.txt --max-cases 561 --negative --output performance_decryption_full_1122.txt --csv performance_decryption_full_1122.csv --revision d29a5cc4cbb3dffac6270d0130de161015f7f189
```

See [all archived logs and measured/calculated results](../reports/README.md). The raw decryption headers carry an inconsistent host wall-clock date (October 6 versus the December 20 build/operator-reported run); do not use those timestamps for chronology without reconciliation.

## Current Verification Status

| Item | Status |
|---|---|
| Encryption Python utility | Adapted for DE10-Lite 50 MHz / KEY0 |
| Single-case decryption Python utility | Adapted for DE10-Lite 50 MHz / KEY0 |
| Multi-vector decryption report utility | Adapted for DE10-Lite 50 MHz / KEY0 |
| GPIO register-map adaptation | Completed at source-design level |
| Performance-counter support | Implemented in prepared software |
| Python syntax verification | Passed for all three scripts |
| Offline performance calculations | Passed with mocked counter values (including zero-length payload and rejected tag) |
| Current-build Raspberry Pi execution | Passed on Raspberry Pi 5 (Python 3.13.5); logs archived |
| Current-build encryption hardware regression | 1,089/1,089 full KATs; 11/11 smoke executions |
| Current-build decryption hardware regression | 1,122/1,122 full tests; 22/22 smoke executions |
| Hardware/simulation performance comparison | Hardware cycle and throughput evidence archived; detailed cross-platform comparison remains future work |

Functional hardware verification has passed the supported regression scope. See [hardware results and provenance limitations](../reports/README.md#hardware-verification--operator-reported-2026-12-20). Full electrical, CDC and side-channel sign-off is outside this evidence.

## Related Documentation

- [Project Overview](../README.md)
- [RTL Architecture](../rtl/README.md)
- [Simulation and Verification](../simulation/README.md)
- [FPGA Constraints and Wiring](../constraints/README.md)
- [Build Automation](../scripts/README.md)
- [Implementation Reports](../reports/README.md)

---

**Project:** ASCON FPGA Implementations  
**Implementation:** Performance  
**Git branch:** `altera-performance`  
**Target board:** Terasic DE10-Lite  
**Host controller:** Raspberry Pi 5  
**Nominal clock:** 50 MHz  
**Altera Basic reference:** `altera-basic`  
**Historical Basys3 reference:** `performance`