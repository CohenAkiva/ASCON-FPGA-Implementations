# Raspberry Pi Software — ASCON Basic

## 1. Overview

This directory contains the Python software used to communicate with the ASCON Basic FPGA implementations through the Raspberry Pi GPIO interface.

The software provides:

- Byte-oriented communication with the FPGA.
- Encryption verification against ASCON Known Answer Test vectors.
- Authenticated decryption verification.
- Negative authentication testing.
- Hardware verification report generation.

The software was developed for Raspberry Pi 5 and the Basys3 Basic wrapper. The three scripts have been adapted to the DE10-Lite KEY0 manual reset instructions and board/clock identification in the user prompts and report. BCM assignments, GPIO direction, communication timing delays, and the register protocol remain unchanged. Physical MAX 10 communication and the three Python utilities were exercised successfully in the archived DE10-Lite hardware regressions.

The Basic implementation does not include dedicated FPGA clock-cycle counters.

## 2. Directory Structure

```text
software/
├── encryption/
│   └── ascon_kat_v2.py
├── decryption/
│   ├── test_ascon_decrypt_pi.py
│   └── test_ascon_decrypt_report.py
└── README.md
```

## 3. Hardware Requirements

- Raspberry Pi 5.
- Terasic DE10-Lite development board.
- Appropriate GPIO/JP1 interface and verified electrical compatibility.
- Corresponding MAX 10 encryption or decryption SOF (both generated).
- Independent board power arrangements and a verified ground reference.

The FPGA uses its onboard 50 MHz clock; no clock is supplied by the Raspberry Pi. Both QSF files select 3.3-V LVTTL for the GPIO interface. The onboard KEY0 pushbutton supplies the active-low RESET_N input, which the wrappers invert internally. No Raspberry Pi reset wire is required. The scripts instruct the user to press and release KEY0 before starting a test; manual functional reset operation was exercised successfully; asynchronous release analysis remains pending.

**Do not connect or run hardware tests until physical pin numbering, voltage requirements (including AN 447), reset, and the GPIO direction/timing plan have been verified.**

## 4. Software Requirements

- Raspberry Pi OS.
- Python 3.
- gpiozero.
- lgpio.

Install the required packages on the Raspberry Pi:

```bash
sudo apt update
sudo apt install python3-gpiozero python3-lgpio
```

The GPIO interface uses the `LGPIOFactory` backend.

All GPIO numbers in the Python scripts use BCM numbering rather than physical header pin numbering.

## 5. Communication Architecture

```text
Raspberry Pi 5
      │
      │ GPIO
      ▼
DE10-Lite JP1 interface (functionally tested)
      │
      ▼
ASCON Wrapper
      │
      ▼
ASCON Cryptographic Core
      │
      ▼
ASCON Permutation Engine
```

The external communication interface consists of:

| Signal | Width | Direction |
|---|---:|---|
| DATA_IN | 8 bits | Raspberry Pi → FPGA |
| DATA_OUT | 8 bits | FPGA → Raspberry Pi |
| ADDRESS | 6 bits | Raspberry Pi → FPGA |
| TO_WRITE | 1 bit | Raspberry Pi → FPGA |
| TO_READ | 1 bit | Raspberry Pi → FPGA |

Total protocol signals: 24, excluding ground. The two compiled designs additionally use the onboard KEY0 RESET_N and CLK inputs (26 FPGA user I/O pins in total).

The logical protocol is shared by both Basic wrappers. The Altera encryption and decryption constraints use identical package-pin assignments; physical compatibility and wiring still require validation.

## 6. GPIO Mapping — Tested Logical Interface

The following Raspberry Pi assignments are retained from the inherited Basic software documentation. This retained logical mapping was used successfully in the reported hardware tests; it is **not a certified physical wiring diagram or electrical sign-off**. Verify against the actual Python scripts, board schematic, and the [QSF package pin assignments](../constraints/README.md) before wiring. Physical JP1 pin numbering is intentionally not certified here.

| Signal | BCM GPIO | Raspberry Pi physical pin |
|---|---:|---:|
| DATA_IN[0] | 5 | 29 |
| DATA_IN[1] | 6 | 31 |
| DATA_IN[2] | 13 | 33 |
| DATA_IN[3] | 19 | 35 |
| DATA_IN[4] | 26 | 37 |
| DATA_IN[5] | 12 | 32 |
| DATA_IN[6] | 16 | 36 |
| DATA_IN[7] | 20 | 38 |
| DATA_OUT[0] | 21 | 40 |
| DATA_OUT[1] | 4 | 7 |
| DATA_OUT[2] | 18 | 12 |
| DATA_OUT[3] | 14 | 8 |
| DATA_OUT[4] | 15 | 10 |
| DATA_OUT[5] | 7 | 26 |
| DATA_OUT[6] | 8 | 24 |
| DATA_OUT[7] | 9 | 21 |
| ADDRESS[0] | 17 | 11 |
| ADDRESS[1] | 27 | 13 |
| ADDRESS[2] | 22 | 15 |
| ADDRESS[3] | 23 | 16 |
| ADDRESS[4] | 24 | 18 |
| ADDRESS[5] | 25 | 22 |
| TO_READ | 11 | 23 |
| TO_WRITE | 10 | 19 |
| RESET_N (KEY0, onboard) | Not connected | Not connected |

### Electrical and Wiring Review

- Verify the DE10-Lite pinout, bank voltages, connector orientation and 3.3-V signaling requirements.
- Resolve Quartus warning 169177 and review Altera AN 447 before connecting either board.
- Validate manual KEY0 reset and release before operating the interface; the reset signal is independent of the Raspberry Pi GPIO.
- Check pin-multiplexing conflicts with SPI/UART and ensure GPIO directions, settling times and strobe widths are appropriate for the target clock.
- Keep power disconnected during wiring changes, never tie independent supply rails together or apply 5 V to GPIO, and verify the ground reference and electrical interface before power-up.

## 7. Register Address Map

The wrapper uses a 6-bit address bus, providing 64 address locations.

### Write Operations

| Address | Register / Function |
|---|---|
| 0–15 | KEY bytes |
| 16–31 | NONCE bytes |
| 32–47 | Input data bytes or expected TAG bytes in decryption TAG-bank mode |
| 48 | COMMAND |
| 50 | BLOCK_BYTES |
| 51 | BLOCK_FLAGS |
| 52 | INIT_HAS_AD |
| 62 | TAG_BANK — decryption only |

### Read Operations

| Address | Register / Function |
|---|---|
| 0–15 | Ciphertext or authenticated plaintext |
| 16–31 | Generated authentication TAG — encryption |
| 49 | STATUS |
| 53 | RESULT_LENGTH |
| 54–61 | Unused performance-counter addresses in Basic |

### COMMAND Register — Address 48

| Value | Function |
|---|---|
| 0x01 | Initialize a new transaction |
| 0x02 | Process the current input block |

### BLOCK_FLAGS Register — Address 51

| Bit | Function |
|---|---|
| 0 | PROCESS_AD |
| 1 | IS_LAST |

### STATUS Register — Address 49

| Bit | Function |
|---|---|
| 0 | READY |
| 1 | RESULT_VALID |
| 2 | TRANSACTION_DONE |
| 3 | ERROR |
| 4 | AUTH_VALID — decryption only |
| 5 | TAG_BANK — decryption only |

### TAG_BANK Register — Address 62

Used by the decryption wrapper to select the destination of writes to addresses 32–47.

| Value | Destination |
|---|---|
| 0 | Ciphertext or associated data register |
| 1 | Expected authentication tag register |

## 8. GPIO Communication Procedure

### Write Operation

1. Set the address bus.
2. Set the input data bus.
3. Allow the signals to settle.
4. Assert TO_WRITE.
5. Deassert TO_WRITE.
6. Allow sufficient time before the next operation.

### Read Operation

1. Set the address bus.
2. Allow the address signals to settle.
3. Assert TO_READ.
4. Wait for the FPGA output to become stable.
5. Sample the output data bus.
6. Deassert TO_READ.

The FPGA wrapper synchronizes the external read and write control signals to its internal clock.

The Python scripts introduce GPIO settling and strobe delays to support reliable communication. These delays are not measurements of FPGA processing latency.

## 9. Encryption Verification

**Script:** `encryption/ascon_kat_v2.py`

This script sends ASCON KAT inputs to the encryption wrapper and compares the returned ciphertext and authentication tag with the expected values.

It supports:

- Empty plaintext.
- Multi-block plaintext.
- Multi-block associated data.
- Partial and full data blocks.
- Repeated encryption transactions.
- Individual or multiple KAT cases.

The following commands describe the hardware verification sequence from the repository root, after correct FPGA programming and interface checks. The archived tests used the corresponding utilities and case selections; the original logs do not record every command-line argument.

### Single KAT Vector

```bash
python3 software/encryption/ascon_kat_v2.py verification/KAT/LWC_AEAD_KAT_128_128.txt --count 529
```

### First 10 KAT Vectors

```bash
python3 software/encryption/ascon_kat_v2.py verification/KAT/LWC_AEAD_KAT_128_128.txt --limit 10
```

### Full KAT Dataset

```bash
python3 software/encryption/ascon_kat_v2.py verification/KAT/LWC_AEAD_KAT_128_128.txt --limit 1089
```

Recorded full-regression completion:

```text
ALL 1089 KAT CASES PASSED
```

## 10. Initial Decryption Verification

**Script:** `decryption/test_ascon_decrypt_pi.py`

This adapted script performs an initial hardware verification using a predefined KAT vector. The final DE10-Lite decryption SOF was used for successful valid-TAG and invalid-TAG smoke tests (operator-confirmed).

It checks:

- Correct plaintext recovery.
- Authentication status.
- Result length.
- Rejection of an invalid authentication tag.
- Plaintext suppression when authentication fails.

### Valid Authentication Test

```bash
python3 software/decryption/test_ascon_decrypt_pi.py
```

### Invalid Authentication Test

```bash
python3 software/decryption/test_ascon_decrypt_pi.py --negative
```

Once the DE10-Lite reset arrangement is validated, press and release KEY0 before starting each independent test, as requested by the scripts. Do not start a test while KEY0 is held.

### GPIO Timing Adjustment

```bash
python3 software/decryption/test_ascon_decrypt_pi.py --hold-ms 10
```

The default GPIO phase duration is 5 milliseconds.

## 11. Decryption KAT Report

**Script:** `decryption/test_ascon_decrypt_report.py`

This script performs hardware decryption verification using the KAT dataset and generates a detailed text report.

It imports the GPIO communication interface from `test_ascon_decrypt_pi.py`. Both files must remain in the same directory.

The report includes:

- KAT case number.
- Key and nonce.
- Associated data.
- Ciphertext.
- Authentication tag.
- Recovered plaintext.
- Authentication and status flags.
- Expected results.
- PASS or FAIL for each executed test.
- Final verification summary.

Only KAT records containing ciphertext messages of up to 16 bytes are selected.

### Initial Verification

```bash
python3 software/decryption/test_ascon_decrypt_report.py verification/KAT/LWC_AEAD_KAT_128_128.txt --max-cases 10
```

### Positive and Negative Authentication Tests

```bash
python3 software/decryption/test_ascon_decrypt_report.py verification/KAT/LWC_AEAD_KAT_128_128.txt --max-cases 10 --negative
```

### Full Supported KAT Dataset

```bash
python3 software/decryption/test_ascon_decrypt_report.py verification/KAT/LWC_AEAD_KAT_128_128.txt --max-cases 561 --negative
```

The complete dataset contains 561 eligible vectors with plaintext lengths from 0 to 16 bytes.

When negative testing is enabled, each selected vector is tested with both a valid and a corrupted authentication tag.

The archived full regression achieved 1,122 PASS, 0 FAIL (561 eligible vectors × 2 TAG modes).

### Custom Report Filename

```bash
python3 software/decryption/test_ascon_decrypt_report.py verification/KAT/LWC_AEAD_KAT_128_128.txt --max-cases 561 --negative --output basic_decryption_results.txt
```

The generated report is saved to the specified output path.

The default report filename is:

`ascon_decrypt_hardware_results.txt`

## 12. Implementation Limitations

The Basic encryption wrapper supports multi-block plaintext messages.

The Basic decryption wrapper supports ciphertext messages of up to 16 bytes per transaction. Multi-block associated data is supported.

The underlying decryption core supports multi-block ciphertext processing, but the Basic external wrapper intentionally restricts ciphertext length to ensure authentication-dependent plaintext release.

The Basic implementation does not provide dedicated clock-cycle counters.

GPIO communication delays and Python execution times must not be interpreted as cryptographic core latency or FPGA throughput.

The test scripts and reports are intended for verification using public KAT data, not production cryptographic key management.

## 13. Verification Status

| Verification Activity | Status |
|---|---|
| Basic Python scripts and register protocol | DE10-Lite prompts/report adapted; register protocol and BCM map retained |
| DE10-Lite GPIO and electrical compatibility review | Functionally operational; complete electrical review pending |
| RESET source and release | KEY0/B8 assigned, compiled and manual operation exercised; release analysis pending |
| Raspberry Pi 5 software execution on MAX 10 | Passed for all three utilities |
| Physical GPIO communication verification | Passed in the tested configuration |
| Encryption hardware KAT verification | 1,089/1,089 full regression |
| Decryption hardware KAT and negative authentication tests | 1,122/1,122 full regression |

The earlier Basys3 hardware results are preserved on the original project branches; they are not evidence of testing this Altera configuration. The seven new reports are archived under `reports/encryption/hardware/` and `reports/decryption/hardware/`. See [complete hardware results](../reports/README.md#hardware-verification) for the 2,211 full-regression result, repeated smoke-test counts, archive checksums and timestamp caveat.

## 14. Related Documentation

- [Project Overview](../README.md)
- [RTL Architecture](../rtl/README.md)
- [Simulation and Functional Verification](../simulation/README.md)
- [FPGA Constraints](../constraints/)
