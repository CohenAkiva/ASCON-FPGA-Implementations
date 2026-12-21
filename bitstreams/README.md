# FPGA Bitstreams — Altera Extended Decryption

## Encryption — reused from Basic

Use [ascon_basic_encrypt.sof](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/blob/46cf6f807110e810af06049d43c3e3ceb76c79d3/bitstreams/encryption/20261217_152102/ascon_basic_encrypt.sof) from `altera-basic`, build `20261217_152102`. SHA-256: `956178e2315c73aadc8606dca9301b44ba6d0b2330d2960876f9834494d0f8d8`. No duplicate encryption programming file is maintained in this branch. Historical Basys3 encryption BIT, its full-file checksums and matching configuration-payload analysis remain in [the original bitstream documentation](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/tree/aa100275eaf79c1341068565ded2e8314ff31991/bitstreams/README.md).

## Extended decryption

Pending: after the RESET_N adaptation and Quartus build, archive `ascon_extended_decrypt.sof` under `bitstreams/decryption/<timestamp>/`. Record the source commit and SHA-256; review the fitted pin and timing reports before programming.

The two-pass image and Basic encryption image are alternative FPGA configurations, not concurrent modules.
