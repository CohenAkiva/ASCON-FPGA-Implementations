# Quartus Build Scripts — Altera Extended Decryption

For this port, only the new two-pass decryption build is required. The encryption script is retained for optional reconstruction; the [validated Basic SOF and reports](../bitstreams/README.md) are reused. If an independent encryption rebuild is needed, run from the repository root on branch `altera-extended-decryption`, with Git and Quartus Prime in PATH:

```cmd
quartus_sh -t scripts/build_encrypt.tcl
```

After adapting the two-pass wrapper to active-low `RESET_N`:

```cmd
quartus_sh -t scripts/build_decrypt.tcl
```

The scripts reuse the Altera Basic flow. Each targets MAX 10 `10M50DAF484C7G`, top entity `wrapper`, 50 MHz, and the matching DE10-Lite QSF/SDC. They copy the source snapshot into sibling `Altera_Projects/automated_extended_encrypt/<timestamp>` or `automated_extended_decrypt/<timestamp>`, compile, run Power Analyzer, and generate additional timing reports.

| Direction | Wrapper | SOF filename |
|---|---|---|
| Encryption | `rtl/interfaces/wrapper_encrypt.vhd` | `ascon_extended_encrypt.sof` |
| Decryption | `rtl/interfaces/wrapper_decrypt_two_pass_draft.vhd` | `ascon_extended_decrypt.sof` |

Reports and bitstreams go into `reports/<direction>/<timestamp>/` and `bitstreams/<direction>/<timestamp>/`. Review `build_info.txt`, timing, I/O and reports before sign-off. The decryption script checks the active-low port is present before building; manual builds must also wait for the adapter. The new scripts have not yet been run in Quartus.

Original Vivado instructions remain in the [Basys3 branch](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/tree/extended-decryption/scripts).
