# Quartus Build Script — Extended Decryption

This branch maintains only the two-pass decryption build. For encryption, use the [Basic build and validated artifacts](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/tree/46cf6f807110e810af06049d43c3e3ceb76c79d3/scripts). No duplicate encryption build script is maintained here.

| Parameter | Value |
|---|---|
| Expected branch | `altera-extended-decryption` |
| Tool | Quartus Prime 25.1 Lite |
| Target part | `10M50DAF484C7G` |
| Clock | 50 MHz |
| Top entity | `wrapper` |
| Wrapper | `rtl/interfaces/wrapper_decrypt_two_pass_draft.vhd` |
| Constraint files | `constraints/de10_lite_decrypt.qsf`, `constraints/de10_lite_decrypt.sdc` |

Compile the shared package, ASCON_ROUND, ASCON_PERMUTATION, ASCON_DECRYPT_TOP_LEVEL and two-pass wrapper using the matching constraints.

Complete the KEY0 RESET_N adapter first (the script guards against the missing port). With Git and Quartus in PATH, from the repository root:

```cmd
quartus_sh -t scripts/build_decrypt.tcl
```

The script snapshots sources under sibling `Altera_Projects/automated_extended_decrypt/<timestamp>` and archives `ascon_extended_decrypt.sof`.

Output: `reports/decryption/<timestamp>/` and `bitstreams/decryption/<timestamp>/`. Inspect `build_info.txt`, fitted I/O, timing, CDC and power reports before programming. See [the historical Basys3 build guide](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/tree/aa100275eaf79c1341068565ded2e8314ff31991/scripts/README.md) for additional Vivado background.
