# ASCON FPGA Implementations — Altera Extended Decryption

**Branch:** `altera-extended-decryption`  
**Platform:** Altera MAX 10 / DE10-Lite  
**FPGA:** 10M50DAF484C7G  
**Target clock:** 50 MHz  
**Host:** Raspberry Pi 5  
**Reset:** KEY0 (active-low RESET_N adapter pending)

## Purpose

The Extended Decryption variant reuses the Basic ASCON-AEAD128 decryption core and shared permutation architecture. Its distinct wrapper implements two-pass authenticated decryption for multi-block ciphertext without storing a complete message on the FPGA.

1. Verification pass: process and authenticate the transaction; suppress external plaintext.
2. Authorized release pass: reinitialize and replay the same authenticated inputs; release plaintext block by block.

The security model assumes a trusted host replays identical inputs in both passes. The wrapper does not independently retain or compare the entire first-pass transaction; a late release-pass authentication failure cannot revoke already released data. See [RTL architecture and security assumptions](rtl/README.md).

## Reuse of Basic encryption

Encryption is identical to the Basic architecture for this FPGA technology, so the encryption-only RTL, testbench, software, constraints, build script and duplicated artifacts are not maintained here. Use the validated [altera-basic encryption programming file](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/blob/46cf6f807110e810af06049d43c3e3ceb76c79d3/bitstreams/encryption/20261217_152102/ascon_basic_encrypt.sof), [encryption implementation reports](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/tree/46cf6f807110e810af06049d43c3e3ceb76c79d3/reports/encryption/20261217_152102) and [hardware KAT results](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/tree/46cf6f807110e810af06049d43c3e3ceb76c79d3/reports/encryption/hardware). The recorded full encryption regression passed 1,089 cases. No independent Altera Extended encryption build or test is claimed.

## Decryption status

New simulations, Quartus fitting, timing, SOF generation and hardware verification are pending. The existing Basys3 results are historical reference only.

| Activity | Status |
|---|---|
| Shared RTL, two-pass wrapper and decryption protocol | Preserved |
| QSF/SDC assignments | Reused from Altera Basic |
| KEY0 reset adapter and wrapper testbenches | Pending |
| Python reset prompt and board review | Pending |
| Quartus build script | Prepared; guarded until RESET_N is present |
| Simulation, build, timing and hardware testing | Pending |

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

First adapt the decryption wrapper's external reset to KEY0, update wrapper testbenches and review the host software. Then execute the decryption regressions and automated build; review the fit, timing, pin assignments and power reports before programming.

Run hardware-independent host protocol verification:

```cmd
python -m unittest discover -s software/tests -v
```

Do not program a new two-pass image until the reset and board-specific checks have been completed.

The [historical Basys3 release and complete original documentation](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/tree/aa100275eaf79c1341068565ded2e8314ff31991) are preserved. The [comparative analysis](docs/implementation_comparison.md) describes historical Basys3 measurements, not new Altera measurements.
