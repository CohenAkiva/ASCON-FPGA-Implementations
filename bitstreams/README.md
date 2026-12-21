# FPGA Bitstreams — Altera Extended Decryption

## Encryption — reused Basic build

- [ascon_basic_encrypt.sof](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/blob/46cf6f807110e810af06049d43c3e3ceb76c79d3/bitstreams/encryption/20261217_152102/ascon_basic_encrypt.sof)
- Build: `20261217_152102` on `altera-basic`.
- SHA-256: `956178e2315c73aadc8606dca9301b44ba6d0b2330d2960876f9834494d0f8d8`.

The encryption design and physical/timing assignments are identical. No duplicate Extended encryption SOF is archived. The encryption build script is retained for optional independent reconstruction.

## Extended two-pass decryption — pending

After compilation, archive `ascon_extended_decrypt.sof` under `bitstreams/decryption/<timestamp>/`. Use only a verified matching build for programming; record SHA-256 and source commit.

Historical Basys3 BIT files are retained in [the original validated commit](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/tree/aa100275eaf79c1341068565ded2e8314ff31991/bitstreams).
