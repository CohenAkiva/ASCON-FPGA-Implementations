# RTL

Original Verilog source snapshot from [Shlomo Abrams/ascon](https://github.com/ShlomoAbrams/ascon/tree/0fa79acec434b78a56298d4d4f81ecf5bc80b1f7/rtl), commit `0fa79acec434b78a56298d4d4f81ecf5bc80b1f7`. Imported with collaborator-sharing permission confirmed by Akiva Cohen. The three imported originals are unchanged.

| File | Upstream file |
|---|---|
| [common/ascon_round.v](common/ascon_round.v) | `rtl/ascon_round.v` |
| [encryption/ascon_encryption.v](encryption/ascon_encryption.v) | `rtl/ascon_encryption.v` |
| [interfaces/tt_um_ascon.v](interfaces/tt_um_ascon.v) | `rtl/tt_um_ascon.v` |

The original wrapper and round are also used by the separate [NIST-corrected core](encryption/nist/ascon_encryption.v). Compile **either** the original or the corrected encryption core, not both (same module name). The FPGA-specific adapter is not yet implemented. See [correction scope](../docs/NIST_CORRECTION.md). See [source provenance](../docs/SOURCE_PROVENANCE.md).
