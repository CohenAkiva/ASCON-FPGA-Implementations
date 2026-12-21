# FPGA Bitstreams — Altera Extended Decryption

## Encryption — reused from Basic

Use [ascon_basic_encrypt.sof](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/blob/46cf6f807110e810af06049d43c3e3ceb76c79d3/bitstreams/encryption/20261217_152102/ascon_basic_encrypt.sof) from `altera-basic`, build `20261217_152102`. SHA-256: `956178e2315c73aadc8606dca9301b44ba6d0b2330d2960876f9834494d0f8d8`. No duplicate encryption programming file is maintained in this branch. Historical Basys3 encryption BIT, its full-file checksums and matching configuration-payload analysis remain in [the original bitstream documentation](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/tree/aa100275eaf79c1341068565ded2e8314ff31991/bitstreams/README.md).

## Extended decryption

| Parameter | Value |
|---|---|
| Programming file | [ascon_extended_decrypt.sof](decryption/20261221_151008/ascon_extended_decrypt.sof) |
| Build | `20261221_151008` |
| Source commit | [`f4e726c`](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/tree/f4e726c830c37d83a0516afc7fcb14857f03b082) |
| Device / clock | 10M50DAF484C7G / 50 MHz |
| Quartus | 25.1std.0 Build 1129, Lite Edition |
| SHA-256 | `c7e93aecafdbe5d98183b4ba64d14cee2bae5e3f86630cc12ad4d0019fc202dc` |

The archived SOF checksum was independently verified against the recorded local checksum. The operator confirmed that this exact build was selected both before and after the loss of board power. It passed all 4,290 distinct applicable KAT tests across the two complementary runs. See [implementation reports](../reports/decryption/20261221_151008) and [hardware validation](../reports/README.md).

Program the SOF through the Quartus Programmer using USB-Blaster, JTAG and Program/Configure. The SOF configuration is volatile; after the board loses power, program it again before running the host tests. Use KEY0 to reset before starting a new script as prompted.

The two-pass image and Basic encryption image are alternative FPGA configurations, not concurrent modules.
