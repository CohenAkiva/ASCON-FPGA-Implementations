# ASCON FPGA Implementations — Extended Decryption

**Branch:** `extended-decryption`  
**Platform:** Xilinx Artix-7 / Basys3  
**FPGA:** xc7a35tcpg236-1  
**Target clock:** 100 MHz  
**Host:** Raspberry Pi 5  
**Reset:** Basys3 reset (active-high)

## Purpose

The Extended Decryption variant reuses the Basic ASCON-AEAD128 decryption core and shared permutation architecture. Its distinct wrapper implements two-pass authenticated decryption for multi-block ciphertext without storing a complete message on the FPGA.

1. Verification pass: process and authenticate the transaction; suppress external plaintext.
2. Authorized release pass: reinitialize and replay the same authenticated inputs; release plaintext block by block.

The security model assumes a trusted host replays identical inputs in both passes. The wrapper does not independently retain or compare the entire first-pass transaction; a late release-pass authentication failure cannot revoke already released data. See [RTL architecture and security assumptions](rtl/README.md).

## Reuse of Basic encryption

Encryption is identical to the Basic architecture for this FPGA technology, so the encryption-only RTL, testbench, software, constraints, build script and duplicated artifacts are not maintained here. Use the validated [basic encryption programming file](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/blob/d49288115ff5f49844abe837b06cb3a687f7ba98/bitstreams/encryption/20261124_163808/ascon_basic_encrypt.bit), [encryption implementation reports](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/tree/d49288115ff5f49844abe837b06cb3a687f7ba98/reports/encryption/20261124_163808) and [hardware KAT results](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/tree/d49288115ff5f49844abe837b06cb3a687f7ba98/reports/encryption/hardware). The recorded full encryption regression passed 1,089 cases. The two historical Basys3 encryption builds had identical source inputs, configuration payload and all compared engineering-report results (only timestamps and output paths differed in the 17 reports); their full BIT files differ in metadata. The original build and logs are preserved in the [historical commit](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/tree/aa100275eaf79c1341068565ded2e8314ff31991).

## Decryption status

The completed Basys3 release used Vivado 2024.1 and the validated build `20261201_201201`; all 4,290 full hardware regression tests passed, including 1,089 positive and 3,201 negative tests.

| Full physical regression | Passed |
|---|---:|
| Positive KAT tests | 1,089 |
| Invalid-tag tests | 1,089 |
| Invalid-ciphertext tests | 1,056 |
| Invalid-associated-data tests | 1,056 |
| Total | 4,290 passed, 0 failed |

All 3,201 negative tests suppressed plaintext. The regression included 528 positive messages longer than 16 bytes. This functional evidence does not establish security against hostile replay, side-channel resistance, or complete external GPIO/reset timing sign-off.

## Repository structure

| Directory | Contents |
|---|---|
| [rtl](rtl/README.md) | Shared ASCON components, authenticated-decryption core, two-pass wrapper |
| [simulation](simulation/README.md) | Core and wrapper decryption testbenches and ModelSim scripts |
| [software](software/README.md) | Raspberry Pi two-pass host software and protocol tests |
| [constraints](constraints/README.md) | Vivado XDC for Extended Decryption |
| [scripts](scripts/README.md) | Decryption build automation |
| [verification/KAT](verification/KAT) | Shared known-answer test vectors |
| [reports](reports/README.md) | Decryption reports and hardware test evidence |
| [bitstreams](bitstreams/README.md) | Decryption programming file |
| [docs](docs) | Changelog and historical comparative engineering analysis |

## Verification workflow

The decryption build and hardware logs are preserved in this branch. To reconstruct the implementation, follow the simulation and build guides.

Run hardware-independent host protocol verification:

```cmd
python -m unittest discover -s software/tests -v
```

Use the matching verified BIT file when repeating hardware tests.

The [historical Basys3 release and complete original documentation](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/tree/aa100275eaf79c1341068565ded2e8314ff31991) are preserved. The [comparative analysis](docs/implementation_comparison.md) describes historical Basys3 measurements, not new Altera measurements.
