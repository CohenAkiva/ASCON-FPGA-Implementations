# Basys3 — baseline compact ASIC-origin physical FPGA KAT

## Results

The reported physical Basys3 run used the uninstrumented host driver, nominal 100 MHz board clock and the expected archived build `20261227_104533/ascon_asic_encrypt.bit` (official upstream RTL `1660c3c3c377fb716d26f594bf8e45191114b750`). The Raspberry Pi verified the original KAT dataset SHA-256 and reset state (STATUS 0x01, reserved control addresses zero).

| Test | Passed | Failed | Raw TXT | Raw CSV |
|---|---:|---:|---|---|
| Count 529 (AD=0, PT=16) | 1/1 | 0 | [TXT](asic_baseline_basys3_20261006_060412.txt) | [CSV](asic_baseline_basys3_20261006_060412.csv) |
| First 10 vectors | 10/10 | 0 | [TXT](asic_baseline_basys3_20261006_060446.txt) | [CSV](asic_baseline_basys3_20261006_060446.csv) |
| Full suite | **1089/1089** | **0** | [TXT](asic_baseline_basys3_20261006_060555.txt) | [CSV](asic_baseline_basys3_20261006_060555.csv) |

Archive audit: all CSV actual CT and tags were checked independently against the immutable [KAT dataset](../../../../../verification/KAT/LWC_AEAD_KAT_128_128.txt); every actual and expected value matched exactly. The full run contains Counts 1–1089 in order, all 33×33 AD/PT byte-length pairs from 0 through 32, and no unfinished cases, errors or interruptions. TXT pass records agree with CSV rows. Original files are retained unchanged.

## Build identification and limits

Expected programming file SHA-256: `08a9b7d44a8a57ad34a2aa9d516a9b1e221435be82d55d146815d0fe9024d556` (see [build metadata](../build_info.txt)). The logs do not contain an operator-verified programmed-file SHA-256 or programmer evidence. The baseline has no readable build ID. Functional KAT acceptance is complete, but exact loaded-file provenance requires operator confirmation or programming evidence; the expected hash alone is not proof. These tests are functional hardware checks, not physical timing/power/CDC sign-off, or measured cycle results.

See [Basys3 build summary](../../README.md).