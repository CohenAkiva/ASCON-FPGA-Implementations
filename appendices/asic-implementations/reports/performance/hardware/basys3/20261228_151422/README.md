# Basys3 — instrumented compact ASIC-origin physical KAT and cycle counters

## Physical results

- 1,089/1,089 KAT and cycle-counter cases PASS, no failures or unfinished cases.
- [Raw TXT](asic_performance_basys3_20261006_064532.txt) and [raw CSV](asic_performance_basys3_20261006_064532.csv), retained without alteration.
- Nominal board clock 100 MHz; GPIO hold 5 ms; upstream corrected source 1660c3c3c377fb716d26f594bf8e45191114b750, measurement map v1.
- Independent audit: all 1,089 ordered hardware CSV rows and TXT pass/counter records agree with the archived [simulation CSV](../../../simulation/asic_performance_20261227_151944.csv) for Count, AD/PT lengths, init/AD/PT/total cycles and core-active cycles. All 33×33 AD/PT length pairs (0–32 bytes) are represented. The independently derived schedule, latency/throughput conversion and per-phase core-active counts also match all physical rows.
- CT/tag acceptance is reported by the hardware runner; its successful CSV rows do not retain the raw CT/tag bytes. The separate [baseline hardware archive](../../../../encryption/basys3/20261227_104533/hardware/README.md) independently verifies actual CT/tag bytes for the full suite.

| Metric | Hardware result |
|---|---:|
| Total transaction cycles | 49,632 |
| Total round-active cycles | 44,088 |
| Mean total cycles/message | 45.5758 |
| Mean round-active cycles/message | 40.4848 |
| Mean remaining cycles/message | 5.0909 |
| Minimum / maximum total cycles | 28 / 72 |
| Mean transaction duration at nominal 100 MHz | 455.76 ns |
| Pooled payload throughput at nominal 100 MHz | 280.85 Mbit/s |
| Total measured host time (incl. GPIO/polling/readout) | 3,278.71 s |

The cycle-based duration and payload throughput exclude GPIO transfer/polling and are derived from measured counters and the nominal oscillator frequency; they are not direct measurement of wall-clock application throughput or operation at estimated Fmax.

## Associated archived build

- [Build information](../../../encryption/basys3/20261228_151422/build_info.txt): Vivado 2024.1, Artix-7 xc7a35tcpg236-1, source commit e883409ac266cea463e592594926b51af811caee, successful synthesis/route, no report errors.
- [Programming file](../../../../../bitstreams/performance/encryption/basys3/20261228_151422/ascon_asic_performance_encrypt.bit): 2,192,115 bytes; archived file SHA-256 independently verified as `8bf7836a725793a2948c4ba1235a0bd6e53f5721878dc7af846a83375ccbc90c`, matching build metadata.
- [Timing](../../../encryption/basys3/20261228_151422/impl_timing_summary.rpt): WNS +3.672 ns, WHS +0.121 ns, TNS/THS 0; [DRC](../../../encryption/basys3/20261228_151422/impl_drc.rpt): zero violations. This is not external GPIO interface or CDC sign-off.
- [Utilization](../../../encryption/basys3/20261228_151422/impl_utilization.rpt): 1,415 LUTs, 858 registers, 433 slices. Compared to uninstrumented compact: +246 LUTs, +260 registers, +92 slices; retain the original baseline for architectural area/power comparisons.

**Programming evidence (operator screenshot received 2026-12-28):** Vivado Hardware Manager displays the programmed Artix-7 device, with Tcl console `PROGRAM.FILE` selecting `automated_asic_performance/20261228_151422/project/ASCON_ASIC_Performance_Basys3.runs/impl_1/wrapper.bit`, followed by `program_hw_devices`, `End of startup status: HIGH`, and the confirmation that `xc7a35t` is programmed (no debug cores). This directly associates the programming operation with build 20261228_151422. The raw screenshot was reviewed; its device serial is not reproduced in this public record. The log's operator-supplied SHA-256 is not recorded; the project-output `wrapper.bit` has not been independently hashed against the archived copy. The measurement signature/version and all counter results are consistent with the intended variant. The build association is supported by the screenshot; exact programmed-file byte identity is not independently verified.

DE10-Lite instrumented and baseline physical verification remain separate.
