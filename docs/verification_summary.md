# ASCON FPGA Implementations — Verification Summary

**Status: FPGA functional validation complete for the tested configurations and KAT scope.** Results are archived on the individual implementation branches. The reference VHDL implements ASCON-AEAD128; the independent compact encryption architecture is maintained on the [ASIC implementations branch](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/tree/asic-implementations).

## Physical hardware results

Both the Digilent Basys3 (Artix-7, 100 MHz) and Terasic DE10-Lite (MAX 10, 50 MHz) were tested via Raspberry Pi 5 GPIO.

| Configuration | Basys3 | DE10-Lite |
|---|---|---|
| Reference Basic encryption | [1,089/1,089 PASS](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/blob/basic/reports/encryption/hardware/basic_encryption_full_1089.txt) | [1,089/1,089 PASS](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/blob/altera-basic/reports/encryption/hardware/basic_encryption_full_1089.txt) |
| Reference Basic decryption | [1,122/1,122 PASS](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/blob/basic/reports/decryption/hardware/basic_decryption_full_1122.txt) | [1,122/1,122 PASS](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/blob/altera-basic/reports/decryption/hardware/basic_decryption_full_1122.txt) |
| Reference Performance encryption | [1,089/1,089 PASS](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/blob/performance/reports/encryption/hardware/performance_encryption_full_1089%281%29.txt) | [1,089/1,089 PASS](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/blob/altera-performance/reports/encryption/hardware/performance_encryption_full_1089.txt) |
| Reference Performance decryption | [1,122/1,122 PASS](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/blob/performance/reports/decryption/hardware/performance_decryption_full_1122.txt) | [1,122/1,122 PASS](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/blob/altera-performance/reports/decryption/hardware/performance_decryption_full_1122.txt) |
| Extended two-pass decryption | [4,290/4,290 PASS](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/blob/extended-decryption/reports/decryption/hardware/extended_decryption_full_4290.txt) | [4,290/4,290 distinct PASS across runs](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/tree/altera-extended-decryption/reports/decryption/hardware) |
| Compact uninstrumented encryption | [1,089/1,089 PASS](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/tree/asic-implementations/appendices/asic-implementations/reports/encryption/basys3/20261227_104533/hardware) | [1,089/1,089 PASS](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/tree/asic-implementations/appendices/asic-implementations/reports/encryption/de10-lite/20261227_113222/hardware) |
| Compact measured encryption | [1,089/1,089 PASS](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/tree/asic-implementations/appendices/asic-implementations/reports/performance/hardware/basys3/20261228_151422) | [1,089/1,089 distinct PASS across runs](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/tree/asic-implementations/appendices/asic-implementations/reports/performance/hardware/de10-lite/20261229_163458) |

Basic and Performance decryption support ciphertext lengths up to 16 bytes, giving 561 eligible vectors; both valid and corrupted TAG tests pass, with plaintext released only on valid authentication. Extended decryption covers all 1,089 length combinations: 1,089 positive, 1,089 invalid TAG, 1,056 invalid CT, 1,056 invalid AD. Extended encryption is identical to Basic and is not duplicated or double-counted. DE10-Lite's Extended and compact Performance campaigns completed coverage across resumed runs/retries; their original failure records are preserved, not represented as uninterrupted zero-failure runs.

## Hardware performance and evidence

For the 1,089-vector encryption workload (17,424 payload bytes):

| Architecture | Total command processing cycles | Mean cycles | Payload throughput at 100 MHz | Payload throughput at 50 MHz |
|---|---:|---:|---:|---:|
| Reference Performance | 65,043 | 59.73 | 214.31 Mbit/s | 107.15 Mbit/s |
| Compact Performance | 49,632 | 45.58 | 280.85 Mbit/s | 140.43 Mbit/s |

The physical records agree across both FPGA boards for each architecture. The compact design uses 23.7% fewer recorded command cycles for this workload, corresponding to 31.1% greater cycle-derived payload throughput at the same clock. Counters exclude host transfer and idle intervals; instrumentation is separate from the uninstrumented resource baseline. The 561 reference Performance decryption pairs on each FPGA have equal valid/invalid TAG cycle counts, not a proof of constant-time behavior.

## Verification scope and remaining research

- Functional KAT acceptance, successful GPIO operation and the recorded cycle measurements are completed, not awaiting physical testing.
- Raw logs and bitstreams remain in their dedicated branches. The archive and operator evidence identify the tested configurations; independent programmed-file readback is not claimed.
- Internal timing reports and tool-estimated Fmax/power are not directly measured maximum frequency, board power or complete GPIO/CDC/reset sign-off.
- Extended decryption requires trusted identical replay; hardware-enforced replay integrity, formal security and side-channel/fault resistance are not established.
- ASIC post-layout runs are not fabricated-chip tests. Matched full ASIC KAT coverage and timing closure remain separate research tasks.

See the [architecture and technology comparison](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/tree/asic-implementations/appendices/asic-implementations/docs/comparison) and the corresponding FPGA branch reports for detailed evidence.

[Return to Technical Documentation](README.md)
