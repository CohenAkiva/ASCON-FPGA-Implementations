# FPGA Bitstreams — Basys3 Extended Decryption

## Encryption — reused from Basic

Use [ascon_basic_encrypt.bit](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/blob/d49288115ff5f49844abe837b06cb3a687f7ba98/bitstreams/encryption/20261124_163808/ascon_basic_encrypt.bit) from `basic`, build `20261124_163808`. No duplicate encryption programming file is maintained in this branch. Historical Basys3 encryption BIT, its full-file checksums and matching configuration-payload analysis remain in [the original bitstream documentation](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/tree/aa100275eaf79c1341068565ded2e8314ff31991/bitstreams/README.md).

## Extended decryption

- File: [ascon_extended_decrypt.bit](decryption/20261201_201201/ascon_extended_decrypt.bit)
- Build: `20261201_201201`; Vivado 2024.1; target `xc7a35tcpg236-1`; 100 MHz.
- Size: 2,192,115 bytes.
- SHA-256: `179cc974aa781bc167e35d6f588f5efd3fc7bf2749d4f74042790e49b5a99755`.
- [Implementation reports](../reports/decryption/20261201_201201), [hardware verification](../reports/decryption/hardware).

Verify the file before programming:

```cmd
certutil -hashfile bitstreams\decryption\20261201_201201\ascon_extended_decrypt.bit SHA256
```

The two-pass image and Basic encryption image are alternative FPGA configurations, not concurrent modules.
