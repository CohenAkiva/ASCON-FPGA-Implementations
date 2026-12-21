# ASCON Host Software — Extended Decryption

**Scope:** This branch contains only the Extended Two-Pass decryption implementation and its shared dependencies. For encryption sources, simulation and Raspberry Pi tests, use [altera-basic](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/tree/46cf6f807110e810af06049d43c3e3ceb76c79d3). The prior Extended encryption artifacts remain accessible in the [historical Basys3 commit](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/tree/aa100275eaf79c1341068565ded2e8314ff31991) (where they were generated); no duplicate encryption configuration is maintained here.

**Altera port status:** The two-pass wrapper now exposes active-low `RESET_N` for KEY0; the three wrapper testbenches preserve their active-high test stimulus and invert it at the external port. The underlying decryption core and host protocol are unchanged. Altera wrapper simulation, Quartus fitting, reported internal timing checks and physical KAT verification have been completed. The host scripts now identify DE10-Lite, 50 MHz and KEY0; the GPIO numbering is unchanged. Use the [archived and checksum-verified Extended SOF](../bitstreams/README.md) for the documented hardware campaign.

## 1. Overview

This directory contains the host-side software for communicating with the ASCON-AEAD128 FPGA implementations on the Terasic DE10-Lite development board using a Raspberry Pi 5.

The Extended Decryption implementation introduces a Two-Pass authenticated-decryption architecture that supports messages beyond the original single-block plaintext limitation.

Encryption software remains available in Basic. This branch maintains the decryption software for verification, authorized plaintext release, multi-block transactions, and automated hardware verification.

| Parameter | Description |
|---|---|
| Algorithm | ASCON-AEAD128 |
| FPGA board | Terasic DE10-Lite |
| Host platform | Raspberry Pi 5 |
| Programming language | Python 3 |
| GPIO library | gpiozero |
| GPIO backend | lgpio |
| FPGA clock | 50 MHz |
| Communication | Parallel GPIO through JP1 |
| Branch | altera-extended-decryption |
| Reference branch | altera-basic |
| Status | Altera Extended decryption — functional hardware verification completed |

## 2. Directory Structure

```text
software/
├── README.md
├── decryption/
│   ├── test_ascon_decrypt_pi.py
│   └── test_ascon_decrypt_report.py
└── tests/
    └── test_two_pass_protocol.py
```

| File | Purpose |
|---|---|
| test_ascon_decrypt_pi.py | GPIO interface, reusable Two-Pass protocol, and single-vector hardware test |
| test_ascon_decrypt_report.py | Automated decryption KAT runner and report generator |
| test_two_pass_protocol.py | Host-side protocol verification without physical hardware |

## 3. Software Architecture

The software is organized into three functional layers:

1. Application and verification layer.
2. Cryptographic transaction protocol layer.
3. Physical GPIO communication layer.

```text
         Official KAT File
                 |
                 v
   test_ascon_decrypt_report.py
                 |
                 v
       decrypt_two_pass()
                 |
                 v
         Interface Class
                 |
                 v
      Raspberry Pi 5 GPIO
                 |
                 v
          DE10-Lite JP1
                 |
                 v
   Two-Pass Decryption Wrapper
                 |
                 v
      ASCON Decryption Core
```

The reusable decryption protocol is implemented in `test_ascon_decrypt_pi.py`.

The automated KAT runner imports this implementation rather than duplicating the communication protocol.

This separation improves maintainability, consistency, and testability.

## 4. Software Requirements

The hardware communication scripts require:

- Raspberry Pi 5.
- Raspberry Pi OS with Python 3.
- gpiozero.
- lgpio.
- Terasic DE10-Lite programmed with the corresponding FPGA bitstream.
- Correct GPIO-to-JP1 wiring.

The required Python packages can be installed on Raspberry Pi OS using:

```bash
sudo apt update
sudo apt install python3-gpiozero python3-lgpio
```

The host-side mock tests require only Python 3 and its standard library.

No Raspberry Pi, FPGA, or GPIO library installation is required for the mock tests.

## 5. Physical Communication Interface

The host communicates with the FPGA through a byte-oriented parallel interface.

| Signal | Width | Direction |
|---|---:|---|
| ADDRESS | 6 bits | Host to FPGA |
| DATA_IN | 8 bits | Host to FPGA |
| DATA_OUT | 8 bits | FPGA to Host |
| TO_WRITE | 1 bit | Host to FPGA |
| TO_READ | 1 bit | Host to FPGA |

The FPGA operates using its onboard 50 MHz clock.

The Raspberry Pi does not supply the FPGA system clock.

The communication interface uses 24 GPIO signals and a shared ground connection.

## 6. Raspberry Pi GPIO Mapping

All GPIO numbers in the Python scripts use BCM numbering.

### Address Bus

| FPGA Signal | BCM GPIO | Physical Pin |
|---|---:|---:|
| ADDRESS[0] | 17 | 11 |
| ADDRESS[1] | 27 | 13 |
| ADDRESS[2] | 22 | 15 |
| ADDRESS[3] | 23 | 16 |
| ADDRESS[4] | 24 | 18 |
| ADDRESS[5] | 25 | 22 |

### Data Input Bus

| FPGA Signal | BCM GPIO | Physical Pin |
|---|---:|---:|
| DATA_IN[0] | 5 | 29 |
| DATA_IN[1] | 6 | 31 |
| DATA_IN[2] | 13 | 33 |
| DATA_IN[3] | 19 | 35 |
| DATA_IN[4] | 26 | 37 |
| DATA_IN[5] | 12 | 32 |
| DATA_IN[6] | 16 | 36 |
| DATA_IN[7] | 20 | 38 |

### Data Output Bus

| FPGA Signal | BCM GPIO | Physical Pin |
|---|---:|---:|
| DATA_OUT[0] | 21 | 40 |
| DATA_OUT[1] | 4 | 7 |
| DATA_OUT[2] | 18 | 12 |
| DATA_OUT[3] | 14 | 8 |
| DATA_OUT[4] | 15 | 10 |
| DATA_OUT[5] | 7 | 26 |
| DATA_OUT[6] | 8 | 24 |
| DATA_OUT[7] | 9 | 21 |

### Control Signals

| FPGA Signal | BCM GPIO | Physical Pin |
|---|---:|---:|
| TO_READ | 11 | 23 |
| TO_WRITE | 10 | 19 |

The physical interface remains compatible with the Basic and Performance implementations.

Refer to the constraints documentation for the corresponding FPGA package pins and JP1 connector assignments.

## 7. Electrical and Communication Requirements

The Raspberry Pi and FPGA communicate using 3.3 V logic levels.

The following requirements must be satisfied:

- Connect a common ground between both boards.
- Do not connect the independent 3.3 V power rails together.
- Do not apply 5 V signals to the FPGA or Raspberry Pi GPIO pins.
- Ensure that no conflicting SPI or UART peripheral configuration is using the assigned GPIO pins.
- Maintain stable address and data signals during each communication operation.
- Allow sufficient settling time before sampling FPGA outputs.

The decryption software uses a configurable GPIO phase delay.

The default delay is 5 ms.

This delay is a host-side communication parameter and does not represent FPGA clock periods.

## 8. GPIO Interface Implementation

The `Interface` class provides the low-level communication functions used by the decryption software.

| Method | Description |
|---|---|
| write() | Write one byte to a selected FPGA address |
| read() | Read one byte from a selected FPGA address |
| write_bytes() | Write a sequence of bytes |
| set_bus() | Set the individual GPIO bus signals |
| wait_status() | Poll the FPGA status register until a condition is satisfied |
| close() | Release GPIO resources |

The GPIO backend is explicitly configured using `LGPIOFactory`.

The FPGA-to-host data signals are configured as active-high digital inputs.

The communication methods preserve the bundled-data timing assumptions of the FPGA wrapper.

## 9. Extended Decryption Register Map

The Two-Pass decryption software uses the following register map.

| Address | Write Operation | Read Operation |
|---|---|---|
| 0–15 | KEY | PLAINTEXT |
| 16–31 | NONCE | TAG |
| 32–47 | AD, ciphertext, or TAG_IN | Reserved |
| 48 | COMMAND | Reserved |
| 49 | Reserved | STATUS |
| 50 | DATA_BYTES | Reserved |
| 51 | BLOCK_FLAGS | Reserved |
| 52 | INIT_HAS_AD | Reserved |
| 53 | Reserved | RESULT_BYTES |
| 54–61 | Reserved | Reserved |
| 62 | TAG_BANK | TAG_BANK |
| 63 | Reserved | Reserved |

The TAG_BANK register selects the destination of writes to addresses 32–47.

| TAG_BANK | Destination |
|---|---|
| 0 | Associated data or ciphertext |
| 1 | Expected authentication tag |

The Extended Decryption wrapper does not implement the active-cycle performance counters available in the Performance branch.

## 10. Command and Status Registers

### Command Register — Address 48

| Command | Value | Description |
|---|---|---|
| PROCESS_BLOCK | 0x02 | Process the currently loaded block |
| VERIFY_INIT | 0x03 | Initialize the verification pass |
| RELEASE_INIT | 0x04 | Initialize the authorized release pass |

The wrapper also accepts command 0x01 as a verification initialization command for compatibility.

The new host software explicitly uses command 0x03.

### Status Register — Address 49

| Bit | Mask | Name |
|---:|---|---|
| 0 | 0x01 | READY |
| 1 | 0x02 | VALID |
| 2 | 0x04 | DONE |
| 3 | 0x08 | ERROR |
| 4 | 0x10 | AUTH |
| 5 | 0x20 | TAG_BANK |
| 6 | 0x40 | VERIFIED |
| 7 | 0x80 | RELEASE |

The software uses named constants to improve readability and reduce dependence on unexplained numeric values.

## 11. Two-Pass Decryption Protocol

The central transaction function is:

```python
decrypt_two_pass(
    bus,
    key,
    nonce,
    ad,
    ciphertext,
    tag
)
```

The function preserves immutable copies of the transaction parameters and performs two sequential passes.

### Pass 1 — Verification

1. Load the key, nonce, and expected authentication tag.
2. Configure the associated-data presence flag.
3. Issue VERIFY_INIT.
4. Process all associated-data blocks.
5. Process all ciphertext blocks.
6. Check the final authentication and verification status.
7. Verify that plaintext remains inaccessible.

No plaintext is returned to the application during this pass.

If authentication fails, the function returns `None` together with the final status and does not initiate the release pass.

### Pass 2 — Authorized Release

1. Confirm successful verification.
2. Issue RELEASE_INIT.
3. Replay the same associated data.
4. Replay the same ciphertext.
5. Read each available plaintext block.
6. Assemble the recovered plaintext in host memory.
7. Check the final authentication status.

The completed plaintext is returned to the application only after successful completion of the release pass.

Unexpected protocol errors and release failures raise exceptions.

## 12. Multi-Block Message Processing

The ASCON data rate is 128 bits, corresponding to 16 bytes per block.

The software divides associated data and ciphertext into blocks of up to 16 bytes.

For example, a 37-byte ciphertext is processed as:

```text
Block 1: 16 bytes
Block 2: 16 bytes
Block 3:  5 bytes
```

Both passes use identical block boundaries, data, and control flags.

The final block of each data phase is marked using the appropriate IS_LAST flag.

An empty ciphertext is represented by a final zero-byte block.

Empty associated data does not require an associated-data block.

The FPGA wrapper no longer imposes the original 16-byte total plaintext limitation.

However, the host software stores the transaction and recovered plaintext in memory. Practical message lengths therefore remain subject to host memory and execution-time limitations.

## 13. Trusted Replay Assumption

The Two-Pass architecture depends on the trusted host replaying the same cryptographic transaction during both passes.

The following parameters must remain unchanged:

- Key.
- Nonce.
- Expected authentication tag.
- Associated data.
- Ciphertext.
- Block ordering.
- Block lengths.
- Block control flags.

The host software preserves immutable byte sequences and uses the same block-processing function for both passes.

This reduces the risk of accidental differences between verification and release.

However, the FPGA wrapper does not independently establish that the replayed transaction is identical to the verified transaction.

A malicious host or external modification of communication signals may violate the Trusted Replay assumption.

Although the release pass performs a final authentication check, plaintext blocks may already have been transferred to the host before this check completes.

A subsequent authentication failure cannot revoke data that has already crossed the physical interface.

The software does not return the assembled plaintext to its caller when the final release authentication fails.

This application-level behavior must not be confused with a hardware guarantee that previously transferred plaintext can be recovered or erased.

## 14. Single-Vector Decryption Hardware Verification

The decryption script includes a built-in single-vector hardware test.

Run the positive authentication test:

```bash
python3 software/decryption/test_ascon_decrypt_pi.py
```

Run the invalid-tag test:

```bash
python3 software/decryption/test_ascon_decrypt_pi.py --negative
```

Use a different GPIO phase delay:

```bash
python3 software/decryption/test_ascon_decrypt_pi.py --hold-ms 2
```

The positive test checks the recovered plaintext against the expected value.

The negative test checks that an invalid authentication tag is rejected and that plaintext remains hidden.

The Extended Decryption bitstream must be programmed into the FPGA before execution.

## 15. Automated Decryption KAT Verification

The automated report script reads the official KAT file located at:

```text
verification/KAT/LWC_AEAD_KAT_128_128.txt
```

The KAT parser supports all 1,089 records in the repository's reference file.

The ciphertext and expected authentication tag are extracted from the combined CT field.

The previous plaintext-length filter has been removed.

### Initial Hardware Test

```bash
python3 software/decryption/test_ascon_decrypt_report.py verification/KAT/LWC_AEAD_KAT_128_128.txt
```

The default configuration selects 20 KAT vectors.

### Selected Range

```bash
python3 software/decryption/test_ascon_decrypt_report.py verification/KAT/LWC_AEAD_KAT_128_128.txt --start-count 529 --max-cases 10
```

### Complete Positive Verification

```bash
python3 software/decryption/test_ascon_decrypt_report.py verification/KAT/LWC_AEAD_KAT_128_128.txt --all
```

### Complete Positive and Negative Verification

```bash
python3 software/decryption/test_ascon_decrypt_report.py verification/KAT/LWC_AEAD_KAT_128_128.txt --all --negative-all
```

Complete hardware verification may require a substantial execution time due to GPIO communication delays and repeated transactions. The documented campaign used the default 5 ms phase delay. To reproduce it from the repository root, program the archived SOF and press and release KEY0 followed by Enter at each prompt:

```bash
python3 -u software/decryption/test_ascon_decrypt_pi.py 2>&1 | tee extended_decryption_positive.txt
python3 -u software/decryption/test_ascon_decrypt_pi.py --negative 2>&1 | tee extended_decryption_negative.txt
python3 software/decryption/test_ascon_decrypt_report.py verification/KAT/LWC_AEAD_KAT_128_128.txt --max-cases 10 --negative-all --output extended_decryption_10_cases.txt
python3 software/decryption/test_ascon_decrypt_report.py verification/KAT/LWC_AEAD_KAT_128_128.txt --all --negative-all --output extended_decryption_full_4290.txt
```

To resume an interrupted run at its first incomplete vector, preserve the original log and select a distinct output filename. The archived campaign resumed from Count 807 after loss of FPGA board power, reprogramming the same SOF and resetting with KEY0:

```bash
python3 software/decryption/test_ascon_decrypt_report.py verification/KAT/LWC_AEAD_KAT_128_128.txt --start-count 807 --max-cases 1 --negative-all --output extended_decryption_retry_807.txt
python3 software/decryption/test_ascon_decrypt_report.py verification/KAT/LWC_AEAD_KAT_128_128.txt --start-count 807 --all --negative-all --output extended_decryption_remaining.txt
```

If the three files are copied into one Raspberry Pi directory instead of the repository layout, run the same commands with the local script and KAT filenames (omit directory prefixes). The original interrupted log, diagnostic retry and continuation are retained separately; overlapping diagnostic cases are excluded from the unique coverage total. See [hardware report summary](../reports/README.md).

## 16. Negative Authentication Tests

The automated report script supports the following test modes.

| Mode | Modification | Expected Result |
|---|---|---|
| POSITIVE | None | Successful authentication and plaintext recovery |
| INVALID_TAG | Flip one tag bit | Authentication rejected |
| INVALID_CT | Flip one ciphertext bit | Authentication rejected |
| INVALID_AD | Flip one associated-data bit | Authentication rejected |

The `--negative` option enables invalid-tag tests.

The `--negative-all` option enables all applicable negative test modes.

Ciphertext corruption is skipped when the ciphertext is empty.

Associated-data corruption is skipped when associated data is empty.

For a rejected transaction, the expected behavior includes:

- ERROR asserted.
- DONE asserted.
- AUTH cleared.
- VERIFIED cleared.
- RELEASE cleared.
- VALID cleared.
- Plaintext inaccessible.
- No release pass initiated.

## 17. Hardware Verification Reports

The default generated report filename is:

```text
ascon_extended_decrypt_results.txt
```

Each report records:

- Execution timestamp.
- Hardware platform.
- Test configuration.
- KAT count.
- Input parameters.
- Expected plaintext.
- Recovered plaintext.
- Authentication and verification status.
- PASS or FAIL result.
- Host-side transaction execution time.
- Final verification summary.

The report is updated after each executed test.

The test runner stops when a test fails.

A custom report filename can be selected using `--output`.

The reports contain complete cryptographic test parameters and are intended for public KAT data, not production secrets.

## 18. Host-Side Execution Time

The automated decryption script measures transaction execution time using:

```python
time.perf_counter()
```

The measured time includes host-side processing, GPIO transfers, status polling, and FPGA transaction execution.

It does not represent the number of active FPGA clock cycles.

Consequently, these measurements must not be directly compared with the active-cycle performance measurements provided by the Performance implementation.

## 19. Host-Side Protocol Verification

A dedicated mock-interface test suite is provided in:

```text
software/tests/test_two_pass_protocol.py
```

Run the tests from the repository root:

```bash
python software/tests/test_two_pass_protocol.py
```

The test suite replaces the physical GPIO interface with a simplified software model of the FPGA wrapper.

The actual Two-Pass host protocol functions are exercised without requiring physical hardware.

### Verification Results

The following results were obtained during local development:

| Test | Result |
|---|---|
| KAT parser | PASS |
| Message lengths | PASS |
| Negative report inputs | PASS |
| Rejected authentication | PASS |
| Release failure | PASS |
| Repeated transactions | PASS |

Observed execution summary:

```text
Ran 6 tests in 0.194s

OK
```

The message-length test covers 40 combinations of ciphertext and associated-data lengths.

The KAT parser test confirms that all 1,089 reference records can be read and that multi-block test vectors are present.

### Verification Limitations

The mock interface does not implement ASCON cryptography.

It verifies host-side sequencing, block segmentation, replay consistency, and selected error-handling behavior against a simplified protocol model.

Successful mock tests do not establish cryptographic correctness, complete RTL equivalence, physical GPIO functionality, or FPGA timing correctness.

## 20. Python Syntax Verification

Both decryption hardware communication scripts pass Python syntax compilation.

The syntax checks can be reproduced using:

```bash
python -m py_compile software/decryption/test_ascon_decrypt_pi.py software/decryption/test_ascon_decrypt_report.py
```

Syntax compilation does not execute the hardware communication functions.

## 21. Comparison Across Implementation Variants

| Feature | Basic | Performance | Extended Decryption |
|---|---|---|---|
| Encryption software | Original | Instrumented | Reused from Basic |
| Decryption protocol | Single-pass | Single-pass | Two-pass |
| Maximum wrapper plaintext length | 16 bytes | 16 bytes | Multi-block |
| FPGA cycle-counter access | No | Yes | No |
| Automated KAT reports | Yes | Yes | Yes |
| Multi-block decryption KAT selection | No | No | Yes |
| Host-side mock protocol tests | — | — | Yes |
| Trusted Replay assumption | Not required | Not required | Required |

The Extended Decryption branch focuses on extending authenticated-decryption message capacity while retaining the existing cryptographic core and physical communication interface.

## 22. Current Verification Status

The six hardware-independent host protocol tests and Python syntax checks passed again during the final source-only audit. The physical campaign covered 4,290 distinct successful applicable tests: 1,089 positive, 1,089 invalid TAG, 1,056 invalid CT and 1,056 invalid AD, with 3,166 + 1,124 passes across the original and resumed runs. The original interruption is preserved in the raw reports. The three Altera wrapper-level ModelSim regressions were reported successful on the adapted branch. The clean-source Quartus build, internal clock timing and physical KAT campaign were completed; see [reports](../reports/README.md) for evidence and limitations.

The mock tests do not execute cryptography or GPIO hardware.

---

## 23. Design Objectives

The host software is designed to achieve:

- Compatibility with the existing FPGA communication interface.
- Support for multi-block authenticated decryption.
- Consistent Two-Pass transaction sequencing.
- Reusable protocol functions.
- Explicit authentication and error handling.
- Automated verification using official KAT vectors.
- Reproducible host-side testing without physical hardware.
- Clear separation between host execution time and FPGA performance metrics.

## 24. Related Documentation

- [Project Overview](../README.md)
- [RTL Architecture](../rtl/README.md)
- [Simulation and Verification](../simulation/README.md)
- [FPGA Constraints and GPIO Mapping](../constraints/README.md)
- [Official KAT File](../verification/KAT/LWC_AEAD_KAT_128_128.txt)

---

ASCON FPGA Implementations — Extended Decryption

Host Software and Verification Documentation
