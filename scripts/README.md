# Vivado Build Script — Extended Decryption

This branch maintains only the two-pass decryption build. For encryption, use the [Basic build and validated artifacts](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/tree/d49288115ff5f49844abe837b06cb3a687f7ba98/scripts). No duplicate encryption build script is maintained here.

| Parameter | Value |
|---|---|
| Expected branch | `extended-decryption` |
| Tool | Vivado 2024.1 |
| Target part | `xc7a35tcpg236-1` |
| Clock | 100 MHz |
| Top entity | `wrapper` |
| Wrapper | `rtl/interfaces/wrapper_decrypt_two_pass_draft.vhd` |
| Constraint files | `constraints/basys3_decrypt.xdc` |

Compile the shared package, ASCON_ROUND, ASCON_PERMUTATION, ASCON_DECRYPT_TOP_LEVEL and two-pass wrapper using the matching constraints.

Create/open the empty Vivado project `ASCON_Extended_Decryption` with the expected part, then run in the Tcl console:

```tcl
source {C:/FPGA_Projects/ASCON-FPGA-Implementations/scripts/build_decrypt.tcl}
```

The script saves a local build source snapshot and archives `ascon_extended_decrypt.bit`.

Output: `reports/decryption/<timestamp>/` and `bitstreams/decryption/<timestamp>/`. Inspect `build_info.txt`, fitted I/O, timing, CDC and power reports before programming. See [the historical Basys3 build guide](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/tree/aa100275eaf79c1341068565ded2e8314ff31991/scripts/README.md) for additional Vivado background.
