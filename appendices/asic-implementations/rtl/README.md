# RTL

The three original upstream files in this active snapshot have the exact contents of [Shlomo Abrams/ascon, 1660c3c3c377fb716d26f594bf8e45191114b750](https://github.com/ShlomoAbrams/ascon/commit/1660c3c3c377fb716d26f594bf8e45191114b750), imported with collaborator-sharing permission.

| Local path | Upstream path | Git blob SHA |
|---|---|---|
| [common/ascon_round.v](common/ascon_round.v) | `rtl/ascon_round.v` | `04a43dda9dfd0ebfff16a680b05d508166f89149` |
| [encryption/ascon_core.v](encryption/ascon_core.v) | `rtl/ascon_core.v` | `42eb61d234c6c6420b6a9436ce266656dfa9f525` |
| [interfaces/tt_um_ascon.v](interfaces/tt_um_ascon.v) | `rtl/tt_um_ascon.v` | `3f775ef6d7a89d5f2e1ed7634ed78b36d56c8533` |

[interfaces/wrapper_basys3.v](interfaces/wrapper_basys3.v) is Akiva's separate FPGA-facing adapter, not part of Shlomo's ASIC RTL. It preserves external board pins and handles reset polarity. No older core variants are active. See [source provenance](../docs/SOURCE_PROVENANCE.md).
