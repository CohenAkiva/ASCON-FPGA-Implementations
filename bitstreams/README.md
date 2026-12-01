# ASCON FPGA Bitstreams — Extended Decryption

## 1. Overview

This directory contains the FPGA configuration bitstreams generated for the Extended Decryption branch of the ASCON FPGA project.

Two independent bitstreams are provided:

- ASCON Encryption.
- ASCON Extended Authenticated Decryption.

The encryption implementation preserves the Basic encryption architecture.

The extended decryption implementation introduces a two-pass processing mechanism supporting multi-block authenticated decryption under the Trusted Replay assumption.

## 2. Target Hardware

| Parameter | Configuration |
|---|---|
| FPGA board | Digilent Basys3 |
| FPGA family | Xilinx Artix-7 |
| FPGA part | xc7a35tcpg236-1 |
| Development tool | AMD Vivado 2024.1 |
| Target clock | 100 MHz |
| Clock period | 10 ns |
| Top-level entity | wrapper |
| Branch | extended-decryption |
| Planned release | basys3-extended-decryption-v1.0 |

## 3. Directory Structure

```text
bitstreams/
├── README.md
├── encryption/
│   └── 20261201_195154/
│       └── ascon_extended_encrypt.bit
└── decryption/
    └── 20261201_201201/
        └── ascon_extended_decrypt.bit
```

The timestamped directories correspond directly to the implementation report directories.

## 4. Encryption Bitstream

| Parameter | Value |
|---|---|
| File | ascon_extended_encrypt.bit |
| Build ID | 20261201_195154 |
| Vivado project | ASCON_Extended_Encryption |
| Build date | 2026-12-01 |
| File size | 2,192,115 bytes |
| Synthesis | Completed |
| Implementation | Completed |
| Bitstream generation | Completed |
| Timing constraints at 100 MHz | Met |
| Design rule violations | 0 |

### SHA-256 Checksum

```text
920135bbb807117d259cbec54ca5c864ee701ecf3ba82f22001e463388c0fbd6
```

### Associated Reports

[Encryption Implementation Reports](../reports/encryption/20261201_195154/)

## 5. Extended Decryption Bitstream

| Parameter | Value |
|---|---|
| File | ascon_extended_decrypt.bit |
| Build ID | 20261201_201201 |
| Vivado project | ASCON_Extended_Decryption |
| Build date | 2026-12-01 |
| File size | 2,192,115 bytes |
| Synthesis | Completed |
| Implementation | Completed |
| Bitstream generation | Completed |
| Timing constraints at 100 MHz | Met |
| Design rule violations | 0 |

### SHA-256 Checksum

```text
179cc974aa781bc167e35d6f588f5efd3fc7bf2749d4f74042790e49b5a99755
```

### Associated Reports

[Extended Decryption Implementation Reports](../reports/decryption/20261201_201201/)

## 6. File Integrity Verification

Both bitstream files were checked locally after generation.

The following checks were completed:

- File existence.
- Directory structure.
- Build identification.
- File size consistency with build metadata.
- SHA-256 checksum calculation.

The recorded checksums establish reference values for subsequent file-integrity verification.

### Windows Verification

Run the following commands from the repository root:

```bat
certutil -hashfile bitstreams\encryption\20261201_195154\ascon_extended_encrypt.bit SHA256
```

```bat
certutil -hashfile bitstreams\decryption\20261201_201201\ascon_extended_decrypt.bit SHA256
```

### Linux Verification

```bash
sha256sum bitstreams/encryption/20261201_195154/ascon_extended_encrypt.bit
```

```bash
sha256sum bitstreams/decryption/20261201_201201/ascon_extended_decrypt.bit
```

The calculated values should match the reference checksums recorded in this document.

Checksum verification detects file changes but does not independently establish functional correctness or source authenticity.

## 7. Encryption Reproducibility Analysis

An additional binary comparison was performed between the Basic encryption bitstream and the Extended encryption bitstream.

The Basic reference bitstream was extracted directly from the local Git repository without switching branches or modifying the original files.

### 7.1 Reference Builds

| Parameter | Basic | Extended |
|---|---|---|
| Branch | basic | extended-decryption |
| Build ID | 20261124_163808 | 20261201_195154 |
| Vivado | 2024.1 | 2024.1 |
| Top-level entity | wrapper | wrapper |
| File size | 2,192,115 bytes | 2,192,115 bytes |

### 7.2 Complete File Checksums

Basic encryption:

```text
329dc16ce29135cb90142b0b278b4a0c3ee616524cfefaad825d6d765531d39b
```

Extended encryption:

```text
920135bbb807117d259cbec54ca5c864ee701ecf3ba82f22001e463388c0fbd6
```

The complete bitstream files have different SHA-256 checksums.

Further analysis was performed to determine whether the differences were associated with the configuration payload or the bitstream metadata.

## 8. Bitstream Header Analysis

The Xilinx bitstream files were parsed to separate the metadata header from the FPGA configuration payload.

| Header Field | Basic | Extended |
|---|---|---|
| Design | wrapper | wrapper |
| User ID | 0XFFFFFFFF | 0XFFFFFFFF |
| Vivado version | 2024.1 | 2024.1 |
| Part | 7a35tcpg236 | 7a35tcpg236 |
| Date | 2026/11/24 | 2026/12/01 |
| Time | 16:43:08 | 19:57:13 |
| Header size | 103 bytes | 103 bytes |

The parsed header fields differ in their generation date and time.

## 9. Configuration Payload Comparison

The configuration payloads were extracted from both encryption bitstreams and compared using:

1. Payload length comparison.
2. SHA-256 checksum comparison.
3. Direct byte-by-byte equality comparison.

### 9.1 Payload Size

| Parameter | Basic | Extended |
|---|---:|---:|
| Payload size in bytes | 2,192,012 | 2,192,012 |
| Payload size in bits | 17,536,096 | 17,536,096 |

### 9.2 Configuration Payload SHA-256

Both configuration payloads produce the following SHA-256 checksum:

```text
fee0f3b3a99c9b02a43b52dae9fadc40b440dc724c18c0da42713524342732a6
```

### 9.3 Comparison Result

```text
Headers identical: False
Payloads identical: True
PASS: Configuration payloads are identical.
```

The configuration payloads are exactly identical at the binary level.

The differences between the complete bitstream files are confined to the non-payload header region.

## 10. Engineering Significance

The encryption reproducibility analysis demonstrates agreement across multiple implementation levels.

| Comparison Level | Result |
|---|---|
| Encryption RTL sources | Identical |
| Encryption XDC constraints | Identical |
| Post-implementation LUT utilization | Identical |
| Post-implementation register utilization | Identical |
| Occupied slices | Identical |
| Reported timing slack | Identical |
| Estimated on-chip power | Identical |
| Complete bitstream file | Different |
| FPGA configuration payload | Identical |

The Basic and Extended encryption builds were performed independently on different dates.

Despite differences in file-generation metadata, both builds produced identical FPGA configuration payloads.

This result provides strong evidence of implementation reproducibility for the two evaluated encryption builds.

It does not establish universal reproducibility across different Vivado versions, implementation strategies, or FPGA platforms.

## 11. FPGA Programming

The bitstream files can be programmed onto the Digilent Basys3 using Vivado Hardware Manager.

General programming procedure:

1. Connect the Basys3 board to the host computer.
2. Power on the board.
3. Open Vivado Hardware Manager.
4. Open the hardware target.
5. Select the detected Artix-7 device.
6. Select Program Device.
7. Select the required encryption or extended decryption bitstream.
8. Program the FPGA.
9. Verify operation using the corresponding Raspberry Pi software and test vectors.

Encryption and decryption are separate FPGA configurations.

Programming one bitstream replaces the previously loaded FPGA configuration.

## 12. Extended Decryption Security Assumption

The extended decryption bitstream implements a two-pass authenticated-decryption architecture.

The first pass authenticates the complete transaction while suppressing plaintext output.

The second pass reprocesses the authenticated transaction and releases plaintext block by block.

The implementation relies on a trusted host replaying the same key, nonce, associated data, ciphertext, authentication tag, and transaction metadata.

The FPGA does not independently guarantee complete replay identity.

A final authentication failure during the release pass cannot retract plaintext that has already been released.

## 13. Verification Status

| Verification Stage | Status |
|---|---|
| Encryption bitstream generation | Completed |
| Extended decryption bitstream generation | Completed |
| File existence verification | Passed |
| File size verification | Passed |
| SHA-256 calculation | Completed |
| Basic versus Extended encryption payload comparison | Passed |
| User-specified timing constraints at 100 MHz | Met |
| Physical programming of current Extended bitstreams | Pending |
| Extended decryption hardware validation | Pending |
| Raspberry Pi GPIO integration testing | Pending |

Successful bitstream generation and binary comparison do not replace physical hardware testing.

## 14. Related Documentation

- [Project Overview](../README.md)
- [RTL Architecture](../rtl/README.md)
- [Simulation and Verification](../simulation/README.md)
- [FPGA Constraints](../constraints/README.md)
- [Raspberry Pi Software](../software/README.md)
- [Automated Build Scripts](../scripts/README.md)
- [Implementation Reports](../reports/README.md)
- [Comparative Engineering Analysis](../docs/implementation_comparison.md)

## 15. Summary

Both FPGA bitstreams have been successfully generated and their file sizes and SHA-256 checksums have been recorded.

The Extended encryption bitstream contains a configuration payload that is exactly identical to the Basic encryption configuration payload.

This result provides binary-level evidence of encryption implementation reproducibility.

The Extended Decryption bitstream is available for subsequent physical FPGA programming and Raspberry Pi integration testing.

Full hardware validation remains pending.