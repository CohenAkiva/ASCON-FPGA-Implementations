# ASCON FPGA — Performance Bitstream Archive

## 1. Overview

This directory archives the generated FPGA configuration bitstreams for the ASCON-AEAD128 Performance implementation targeting the Digilent Basys3 development board.

The Performance implementation extends the Basic architecture with a dedicated hardware performance monitor, enabling FPGA cycle-count measurements through the existing Raspberry Pi GPIO interface.

Encryption and authenticated decryption are implemented as separate FPGA configurations.

Each bitstream corresponds to an independently synthesized, implemented, and routed design.

## 2. Target Platform

| Parameter | Value |
|---|---|
| FPGA board | Digilent Basys3 |
| FPGA family | AMD Xilinx Artix-7 |
| Target device | `xc7a35tcpg236-1` |
| Development tool | Vivado 2024.1 |
| Top-level entity | `wrapper` |
| RTL standard | VHDL-2008 |
| System clock | 100 MHz |
| Clock period | 10 ns |
| External interface | Raspberry Pi 5 GPIO / PMOD |
| Implementation variant | Performance |
| Git branch | `performance` |

These bitstreams are device-specific and must not be used to configure incompatible FPGA devices.

## 3. Directory Structure

```text
bitstreams/
├── README.md
├── encryption/
│   └── 20261129_144449/
│       └── ascon_performance_encrypt.bit
└── decryption/
    └── 20261129_145935/
        └── ascon_performance_decrypt.bit
```

Timestamped directories associate each bitstream with its corresponding implementation reports and build metadata.

Existing build artifacts should not be overwritten when generating a new implementation.

## 4. Archived Bitstreams

### Encryption

| Parameter | Value |
|---|---|
| Filename | `ascon_performance_encrypt.bit` |
| Build ID | `20261129_144449` |
| Vivado project | `ASCON_Performance_Encryption` |
| Reported file size | 2,192,115 bytes |
| Function | ASCON-AEAD128 encryption and tag generation |
| Performance monitoring | Enabled |
| Build status | Completed |
| Current hardware verification | Full applicable KAT passed |

Bitstream:

[ascon_performance_encrypt.bit](encryption/20261129_144449/ascon_performance_encrypt.bit)

Associated reports:

[Encryption implementation reports](../reports/encryption/20261129_144449/)

[Encryption build metadata](../reports/encryption/20261129_144449/build_info.txt)

### Authenticated Decryption

| Parameter | Value |
|---|---|
| Filename | `ascon_performance_decrypt.bit` |
| Build ID | `20261129_145935` |
| Vivado project | `ASCON_Performance_Decryption` |
| Reported file size | 2,192,115 bytes |
| Function | ASCON-AEAD128 authenticated decryption |
| Performance monitoring | Enabled |
| Build status | Completed |
| Current hardware verification | Full applicable KAT passed |

Bitstream:

[ascon_performance_decrypt.bit](decryption/20261129_145935/ascon_performance_decrypt.bit)

Associated reports:

[Decryption implementation reports](../reports/decryption/20261129_145935/)

[Decryption build metadata](../reports/decryption/20261129_145935/build_info.txt)

The current decryption wrapper supports a maximum ciphertext length of 16 bytes per transaction.

Plaintext output is released through the wrapper only after successful authentication.

## 5. Source Revision and Build Provenance

Both builds were generated on November 29, 2026.

The recorded source commit is:

```text
5d6ef72aeeade395f34c7c4200e302fb73da1f0e
```

The build scripts record the Git branch, source commit, working-tree status, RTL sources, XDC constraints, Vivado version, target device, and generated artifacts.

The source commit must be interpreted together with the working-tree information recorded in each `build_info.txt` file.

Local source snapshots and design checkpoints are stored within the dedicated Vivado projects.

## 6. Implementation Summary

The following values describe the complete routed wrapper-based designs.

| Metric | Encryption | Decryption |
|---|---:|---:|
| Slice LUTs | 1,956 | 2,132 |
| Flip-Flops | 2,521 | 2,540 |
| Occupied Slices | 686 | 733 |
| Control Sets | 70 | 85 |
| Setup WNS (ns) | +2.533 | +2.543 |
| Setup TNS (ns) | 0.000 | 0.000 |
| Hold WHS (ns) | +0.009 | +0.011 |
| Target clock (MHz) | 100 | 100 |
| Estimated Fmax (MHz) | 133.92 | 134.10 |
| Estimated on-chip power (mW) | 112 | 120 |
| DRC violations | 0 | 0 |

Both implementations meet the existing user-specified timing constraints.

The estimated maximum frequencies are derived from post-route timing slack and are not independently verified operating frequencies.

Power values are low-confidence Vivado estimates, not measured board power.

External asynchronous GPIO timing coverage remains incomplete.

Detailed analysis is available in the [implementation reports documentation](../reports/README.md).

## 7. Hardware Performance Monitoring

Both bitstreams include the `ASCON_PERFORMANCE_MONITOR` module.

The implemented command-level monitoring functionality provides:

- Current command cycle counting.
- Last completed command cycle count.
- Accumulated transaction cycle count.

The monitor adds 96 flip-flops to each complete implementation relative to the Basic reference.

### Performance register map

| Address range | Register | Access |
|---|---|---|
| 54–57 | `LAST_CYCLES` | Read |
| 58–61 | `TOTAL_CYCLES` | Read |

Both counters are 32-bit unsigned values exposed through four consecutive byte addresses in little-endian order.

At the configured 100 MHz clock frequency:

```text
FPGA latency (ns) = Cycle count × 10
```

The measured cycle counts exclude Raspberry Pi software execution and external GPIO transfer overhead.

Core-level monitoring signals used internally by simulation are not exposed through the GPIO register interface.

## 8. Programming the Basys3 FPGA

### Prerequisites

- Digilent Basys3 FPGA board.
- USB programming cable.
- AMD/Xilinx Vivado with Hardware Manager.
- Installed FPGA programming cable drivers.
- The appropriate encryption or decryption bitstream.

### Programming procedure

1. Connect the Basys3 board to the computer using the USB programming interface.
2. Ensure that the board is correctly powered.
3. Open Vivado.
4. Open Hardware Manager.
5. Select **Open Target → Auto Connect**.
6. Identify the Artix-7 FPGA device.
7. Select **Program Device**.
8. Choose the appropriate `.bit` file from this directory.
9. Select **Program**.
10. Verify successful FPGA configuration.
11. Reset the implemented design before starting a new test transaction.

Only one of the two implementations is configured in the FPGA at a given time.

Programming the encryption bitstream replaces the currently configured decryption design, and vice versa.

## 9. Volatile FPGA Configuration

The `.bit` files configure the FPGA's volatile configuration memory.

Programming through JTAG does not automatically program the board's non-volatile configuration flash.

The FPGA configuration is lost when power is removed, unless a separate persistent boot configuration has been programmed.

Persistent flash programming is outside the scope of the current bitstream archive.

## 10. Raspberry Pi Integration

The Performance bitstreams retain the same external GPIO pin assignments as the Basic implementation.

The Raspberry Pi communicates with the FPGA using:

- An 8-bit input data bus.
- An 8-bit output data bus.
- A 6-bit address bus.
- A read control signal.
- A write control signal.
- A shared electrical ground.

The FPGA uses its internal board oscillator as the system clock.

The Raspberry Pi and FPGA are not externally clock-synchronized.

Before connecting the hardware:

- Verify the GPIO and PMOD pin assignments.
- Power off the devices before changing wiring.
- Establish a common ground.
- Use compatible 3.3 V logic levels.
- Do not connect the independent 3.3 V power rails together.
- Verify the correct GPIO directions.

See the [constraints documentation](../constraints/README.md) for the complete pin mapping.

## 11. Hardware Verification

After programming the appropriate bitstream, use the corresponding Performance Raspberry Pi software.

### Encryption

```bash
python3 software/encryption/ascon_kat_v2.py \
    verification/KAT/LWC_AEAD_KAT_128_128.txt \
    --limit 1089
```

The encryption regression is intended to verify ciphertext, authentication tags, and performance measurements across all 1,089 KAT vectors.

### Decryption — Positive Test

```bash
python3 software/decryption/test_ascon_decrypt_pi.py
```

### Decryption — Negative Test

```bash
python3 software/decryption/test_ascon_decrypt_pi.py --negative
```

### Decryption — Full Supported Regression

```bash
python3 software/decryption/test_ascon_decrypt_report.py \
    verification/KAT/LWC_AEAD_KAT_128_128.txt \
    --max-cases 561 \
    --negative \
    --revision basys3-performance-v1.0 \
    --output ascon_decrypt_full.txt \
    --csv ascon_decrypt_full.csv
```

The supported decryption regression contains:

| Test category | Planned tests |
|---|---:|
| Supported KAT vectors | 561 |
| Valid authentication tag | 561 |
| Corrupted authentication tag | 561 |
| Total individual tests | 1,122 |

The remaining 528 KAT vectors exceed the current wrapper's single-block ciphertext limit.

These commands reproduce the completed verification scope. The full physical FPGA regressions passed: 1,089/1,089 encryption and 1,122/1,122 decryption/authentication tests (561 valid and 561 invalid TAG); hardware cycle counts and host times are archived. Each valid/invalid decryption pair has equal measured cycles in the tested cases. See the [encryption log](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/tree/performance/reports/encryption/hardware) and [decryption log](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/tree/performance/reports/decryption/hardware).

See the [software documentation](../software/README.md) for installation requirements and command-line options.

## 12. Verification Status

| Verification stage | Encryption | Decryption |
|---|---|---|
| Previously recorded functional simulation | Passed | Passed |
| Previously recorded performance simulation | Passed | Passed |
| Current synthesis | Completed | Completed |
| Current implementation | Completed | Completed |
| Current internal timing constraints | Met | Met |
| Current bitstream generation | Completed | Completed |
| Bitstream integrity verification | Pending | Pending |
| Physical FPGA programming | Completed | Completed |
| Current hardware KAT regression | 1,089/1,089 PASS | 1,122/1,122 PASS |
| Current hardware performance measurements | Archived | Archived |

Historical hardware verification results must not be attributed automatically to the current bitstreams.

Successful synthesis, implementation, and bitstream generation do not replace functional verification on the physical board.

## 13. Rebuilding the Bitstreams

Dedicated Tcl scripts are provided:

```text
scripts/build_encrypt.tcl
scripts/build_decrypt.tcl
```

To rebuild:

1. Check out the intended `performance` branch or release revision.
2. Verify the source revision and working-tree status.
3. Create a fresh dedicated Vivado project.
4. Select the correct FPGA part.
5. Run the corresponding Tcl build script.
6. Review the generated implementation reports.
7. Verify timing, DRC, and external interface limitations.
8. Confirm the generated bitstream.
9. Perform the appropriate hardware verification.

The build scripts generate timestamped report and bitstream directories.

See the [build scripts documentation](../scripts/README.md) for detailed instructions.

## 14. Artifact Integrity and Version Control

Each archived bitstream should remain associated with:

- Its original build identifier.
- Its source revision.
- Its matching implementation reports.
- Its build metadata.
- Its target FPGA device.
- Its hardware verification status.

SHA-256 checksums may be generated to verify binary artifact integrity.

For example, using Windows Command Prompt from the repository root:

```cmd
certutil -hashfile bitstreams\encryption\20261129_144449\ascon_performance_encrypt.bit SHA256

certutil -hashfile bitstreams\decryption\20261129_145935\ascon_performance_decrypt.bit SHA256
```

The resulting checksums should be recorded after verifying the actual binary files.

No checksum values are asserted in this document before that verification.

## 15. Related Documentation

- [Project overview](../README.md)
- [RTL architecture](../rtl/README.md)
- [Simulation and verification](../simulation/README.md)
- [Implementation reports](../reports/README.md)
- [FPGA constraints](../constraints/README.md)
- [Raspberry Pi software](../software/README.md)
- [Automated build scripts](../scripts/README.md)

---

**Implementation:** ASCON Performance

**Target platform:** Digilent Basys3 / Artix-7

**Build status:** Encryption and decryption completed

**Current hardware verification:** Completed — applicable KAT and cycle measurements archived

**Basys3 reference tag:** `basys3-performance-v1.0`