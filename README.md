# ASCON FPGA Implementations — Altera Extended Decryption

**Branch:** `altera-extended-decryption`  
**Platform:** Altera MAX 10 / DE10-Lite  
**FPGA:** 10M50DAF484C7G  
**Target clock:** 50 MHz  
**Host:** Raspberry Pi 5  
**Reset:** KEY0 (active-low RESET_N)

## Purpose

The Extended Decryption variant reuses the Basic ASCON-AEAD128 decryption core and shared permutation architecture. Its distinct wrapper implements two-pass authenticated decryption for multi-block ciphertext without storing a complete message on the FPGA.

1. Verification pass: process and authenticate the transaction; suppress external plaintext.
2. Authorized release pass: reinitialize and replay the same authenticated inputs; release plaintext block by block.

The security model assumes a trusted host replays identical inputs in both passes. The wrapper does not independently retain or compare the entire first-pass transaction; a late release-pass authentication failure cannot revoke already released data. See [RTL architecture and security assumptions](rtl/README.md).

## Reuse of Basic encryption

Encryption is identical to the Basic architecture for this FPGA technology, so the encryption-only RTL, testbench, software, constraints, build script and duplicated artifacts are not maintained here. Use the validated [altera-basic encryption programming file](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/blob/46cf6f807110e810af06049d43c3e3ceb76c79d3/bitstreams/encryption/20261217_152102/ascon_basic_encrypt.sof), [encryption implementation reports](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/tree/46cf6f807110e810af06049d43c3e3ceb76c79d3/reports/encryption/20261217_152102) and [hardware KAT results](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/tree/46cf6f807110e810af06049d43c3e3ceb76c79d3/reports/encryption/hardware). The recorded full encryption regression passed 1,089 cases. No independent Altera Extended encryption build or test is claimed.

## Decryption status

**Status: implementation and functional hardware verification completed.** All 4,290 distinct applicable tests across 1,089 KAT vectors passed on DE10-Lite, across two complementary runs after an interruption caused by loss of board power. The original timeout is preserved in the raw log.

| Activity | Status |
|---|---|
| Shared RTL and decryption core | Identical to Altera Basic |
| QSF/SDC assignments, KEY0 reset adapter | Reused/adapted; all 26 fitted user pins match the QSF |
| Wrapper ModelSim regressions | Reported passed: full Two-Pass KAT, 9 integration and 6 extra tests |
| Host protocol unit tests | 6/6 passed; Python syntax verified |
| Quartus automated build | Successful, build `20261221_151008`; manual build reproduced summary figures |
| Internal clock timing | Meets reported 50 MHz setup, hold and minimum pulse-width constraints |
| Physical decryption KAT | 4,290/4,290 distinct tests passed; interrupted attempt retained |

### Implementation and hardware results

| Metric | Extended decryption |
|---|---:|
| Logic elements | 3,681 / 49,760 |
| Registers | 2,446 |
| User pins | 26 |
| Memory bits / embedded multipliers / PLLs | 0 / 0 / 0 |
| Target clock / lowest reported Fmax | 50 MHz / 77.94 MHz |
| Worst reported setup / hold slack | +7.170 ns / +0.148 ns |
| Estimated total thermal power | 152.14 mW (low confidence, vectorless estimate) |
| Positive / invalid TAG / invalid CT / invalid AD | 1,089 / 1,089 / 1,056 / 1,056 passed |

The [archived SOF](bitstreams/decryption/20261221_151008/ascon_extended_decrypt.sof) was used for both runs (confirmed by the operator); [build reports](reports/decryption/20261221_151008) and [raw hardware logs](reports/decryption/hardware) are preserved. See [report interpretation and recovery details](reports/README.md). The build is not full external timing, CDC, reset-release, electrical or security sign-off.

## Repository structure

| Directory | Contents |
|---|---|
| [rtl](rtl/README.md) | Shared ASCON components, authenticated-decryption core, two-pass wrapper |
| [simulation](simulation/README.md) | Core and wrapper decryption testbenches and ModelSim scripts |
| [software](software/README.md) | Raspberry Pi two-pass host software and protocol tests |
| [constraints](constraints/README.md) | Quartus QSF/SDC for Extended Decryption |
| [scripts](scripts/README.md) | Decryption build automation |
| [verification/KAT](verification/KAT) | Shared known-answer test vectors |
| [reports](reports/README.md) | Decryption reports and hardware test evidence |
| [bitstreams](bitstreams/README.md) | Decryption programming file |
| [docs](docs) | Changelog and historical comparative engineering analysis |

## Verification workflow

To reproduce the implementation, run the decryption regressions and automated build; review fit, timing, pin assignments and power reports before programming. For the archived image and checksum, see [bitstreams](bitstreams/README.md). For the hardware KAT commands and recovery procedure, see [software](software/README.md).

Run hardware-independent host protocol verification:

```cmd
python -m unittest discover -s software/tests -v
```

For any new image or wiring change, repeat the reset and board-specific checks before programming.

The [historical Basys3 release and complete original documentation](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/tree/aa100275eaf79c1341068565ded2e8314ff31991) are preserved. The [comparative analysis](docs/implementation_comparison.md) describes historical Basys3 measurements; current Altera measurements are documented in [reports](reports/README.md).
