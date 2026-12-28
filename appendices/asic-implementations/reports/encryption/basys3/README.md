# Basys3 — official compact ASIC-origin encryption

## Archived build

- Build: [20261227_104533](20261227_104533/build_info.txt)
- FPGA: XC7A35T-1CPG236, Vivado 2024.1, target clock 100 MHz (10 ns).
- Build source commit: [9b5664f](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/commit/9b5664f4031a2c363c68a386da709b16cd1bff6b), clean working tree.
- Official upstream RTL: [1660c3c](https://github.com/ShlomoAbrams/ascon/commit/1660c3c3c377fb716d26f594bf8e45191114b750). All three source blob IDs were matched to current upstream and build metadata. The board adapter is separate.
- [RTL KAT transcript](../../simulation/asic_wrapper_shlomo_full_20261227_102249.txt): 1,089 PASS, 0 FAIL, zero CT/tag mismatches, protocol failures and reset recoveries.
- Synthesis, routing and bitstream generation completed. Five synthesis and twelve implementation reports plus build metadata are archived.
- [Programming file](../../../bitstreams/encryption/basys3/20261227_104533/ascon_asic_encrypt.bit): 2,192,115 bytes; independently checked SHA-256 `08a9b7d44a8a57ad34a2aa9d516a9b1e221435be82d55d146815d0fe9024d556`, identical to build metadata.

## Post-route results

| Metric | Result |
|---|---:|
| LUTs (full design) | 1,169 |
| Registers (full design) | 598 |
| LUTs (ascon_core hierarchy) | 1,154 |
| Registers (ascon_core hierarchy) | 458 |
| Block RAM / DSP | 0 / 0 |
| Setup WNS / TNS | +3.903 ns / 0 ns |
| Hold WHS / THS | +0.146 ns / 0 ns |
| Estimated Fmax from WNS | 164.02 MHz |
| Estimated on-chip power | 104 mW |
| Dynamic / static power | 32 / 72 mW |
| Power estimate confidence | Low |

Sources: [utilization](20261227_104533/impl_utilization.rpt), [hierarchical utilization](20261227_104533/impl_hierarchical_utilization.rpt), [timing](20261227_104533/impl_timing_summary.rpt), [power](20261227_104533/impl_power.rpt). Estimated Fmax = 1000 / (10 - 3.903) MHz; this is a derived indicator, not a separately constrained or measured maximum clock. Power is a vectorless estimate, not a physical measurement.

## Verification boundaries

- All specified timing constraints met; no unconstrained internal endpoints or registers without clocks.
- [DRC](20261227_104533/impl_drc.rpt): 0 violations.
- [Methodology](20261227_104533/impl_methodology.rpt): 24 TIMING-18 warnings (16 input and 8 output ports lack external delay constraints; see [check_timing](20261227_104533/impl_check_timing.rpt)).
- [CDC report](20261227_104533/impl_cdc.rpt) is present but contains no detailed crossing entries. The official wrapper has a two-flop write-strobe synchronizer; this report does not certify bundled asynchronous GPIO data/address timing or asynchronous reset release.
- [Physical baseline KAT archive](20261227_104533/hardware/README.md): 1/1, 10/10 and 1,089/1,089 PASS; all ciphertext and tags independently verified against the original KAT. The archived build is the expected programmed file; operator-verified SHA-256/programmer evidence remains pending. This is functional acceptance, not external timing/CDC or power sign-off.
