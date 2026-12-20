# ASCON FPGA — Altera Performance Results

**Status (2026-12-20):** both automated builds completed and archived. Physical hardware KATs and cycle measurements on DE10-Lite are pending.

Target: MAX 10 `10M50DAF484C7G`, CLK 50 MHz (20 ns), KEY0 active-low reset, Quartus Prime Lite 25.1std.0 Build 1129. Top-level entity: `wrapper`.

## Reference build provenance

| Operation | Build and reports | Source commit |
|---|---|---|
| Encryption | [20261220_162028](encryption/20261220_162028/) | `8fc4f139df605204f5f4485d26cccffb6976a26a` |
| Decryption | [20261220_162618](decryption/20261220_162618/) | `d29a5cc4cbb3dffac6270d0130de161015f7f189` |

Both build metadata files record a clean working tree, successful power/extra timing commands and no missing reports. Each archive contains 21 report/metadata files, including the synthesis, Fitter, timing, power, assembler, pin, CDC and timing-coverage reports. Matching SOFs are indexed in [bitstreams](../bitstreams/README.md).

## Post-fit and timing results

| Metric | Encryption | Decryption |
|---|---:|---:|
| Build ID | `20261220_162028` | `20261220_162618` |
| Logic elements (post-fit) | 3,525 | 3,796 |
| Combinational functions | 2,864 | 3,137 |
| Registers | 2,521 | 2,540 |
| Fmax, slow 85°C (MHz) | 100.59 | 73.14 |
| Setup slack, slow 85°C (ns) | 10.059 | 6.328 |
| Hold slack, slow 85°C (ns) | 0.340 | 0.341 |
| Estimated total thermal power (mW) | 153.01 | 154.12 |

Each build uses 26 I/O pins, no embedded memory bits, multipliers, PLLs, UFM or ADC blocks. Capacity: 49,760 LEs. Logic elements include packed combinational and sequential resources; the two resource counts must not be added to obtain LE usage.

| Timing corner | ENC setup slack (ns) | DEC setup slack (ns) | ENC hold slack (ns) | DEC hold slack (ns) |
|---|---:|---:|---:|---:|
| Slow 1200 mV 85°C | 10.059 | 6.328 | 0.340 | 0.341 |
| Slow 1200 mV 0°C | 10.700 | 7.410 | 0.305 | 0.306 |
| Fast 1200 mV 0°C | 15.199 | 13.762 | 0.148 | 0.148 |

Native STA summaries report zero TNS and positive minimum pulse width slack at those corners for CLK. Fmax summaries at slow 0°C are 107.53 MHz (ENC) and 79.43 MHz (DEC). The 50 MHz target is distinct from estimated Fmax. External asynchronous GPIO and reset behavior require separate protocol/CDC and electrical verification.

## Power estimates

| Thermal dissipation (mW) | ENC | DEC |
|---|---:|---:|
| Core dynamic | 28.77 | 29.87 |
| Core static | 90.19 | 90.20 |
| I/O | 34.05 | 34.05 |
| Total (reported) | 153.01 | 154.12 |

Both estimates have low confidence due to insufficient user-provided switching activity. They are not measured FPGA or board power, and rounded components may not exactly sum to the total.

## Basic versus Performance on MAX 10

| Metric | Basic ENC | Performance ENC | Basic DEC | Performance DEC |
|---|---:|---:|---:|---:|
| LEs | 3,369 | 3,525 | 3,644 | 3,796 |
| Registers | 2,425 | 2,521 | 2,444 | 2,540 |
| Slow 85°C Fmax (MHz) | 109.33 | 100.59 | 79.88 | 73.14 |
| Estimated power (mW) | 151.52 | 153.01 | 152.12 | 154.12 |

Basic reference: [altera-basic](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/tree/altera-basic/reports) (20261217_152102 and 20261217_152459). The Performance build has 156 additional LEs for ENC, 152 for DEC, and 96 additional registers in each configuration. These are whole-design differences, not isolated monitor utilization. Timing depends on mapping and routing as well as architecture.

## Verification limits

Review warnings (including the unrecognized Xilinx ASYNC_REG attribute, I/O requirements, timing coverage and CDC identification). Successful builds and positive internal timing slacks do not establish full electrical/CDC sign-off or correct physical operation. Hardware TXT/CSV results will be archived separately under `encryption/hardware/` and `decryption/hardware/` with the tested SOF identity, KAT coverage, cycle counts and actual 50 MHz clock. Manual practice builds are not additional reference results. Historical Basys3 Performance data remain on the [performance branch](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/tree/performance/reports).
