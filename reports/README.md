# ASCON FPGA — Altera Performance Results

**Status (2026-12-20):** both automated builds completed and archived. Physical hardware KATs and cycle measurements have been completed and the original evidence archived.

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

## Hardware verification — operator-reported 2026-12-20

The full regression passed **2,211 / 2,211** tests: 1,089 encryption cases and 1,122 decryption/authentication cases (561 valid-tag and 561 corrupted-tag tests). Including repeated smoke runs, 2,244 test executions passed; do not count smoke repetitions as additional distinct KAT coverage. Decryption intentionally supports only 0–16 ciphertext bytes (561 of 1,089 vectors); the remaining 528 are outside this variant's scope.

| Run | Passed | Raw text | CSV |
|---|---:|---|---|
| Encryption Count 529 | 1/1 | [TXT](encryption/hardware/performance_encryption_count529.txt) | [CSV](encryption/hardware/performance_encryption_count529.csv) |
| Encryption smoke | 10/10 | [TXT](encryption/hardware/performance_encryption_10_cases.txt) | [CSV](encryption/hardware/performance_encryption_10_cases.csv) |
| Encryption full | 1,089/1,089 | [TXT](encryption/hardware/performance_encryption_full_1089.txt) | [CSV](encryption/hardware/performance_encryption_full_1089.csv) |
| Decryption valid-tag smoke | 1/1 | [TXT](decryption/hardware/performance_decryption_positive.txt) | — |
| Decryption corrupted-tag smoke | 1/1 | [TXT](decryption/hardware/performance_decryption_negative.txt) | — |
| Decryption paired smoke | 20/20 | [TXT](decryption/hardware/performance_decryption_10_cases.txt) | [CSV](decryption/hardware/performance_decryption_10_cases.csv) |
| Decryption paired full | 1,122/1,122 | [TXT](decryption/hardware/performance_decryption_full_1122.txt) | [CSV](decryption/hardware/performance_decryption_full_1122.csv) |

Offline evidence review: all CSV row counts, KAT indices, AD/payload lengths, PASS fields, cycle sums, calculated FPGA latency and throughput were checked against the test set and TXT logs. For decryption, logged ciphertext, key, nonce, AD and tags were checked against the reference vectors (including the flipped tag bit), as well as successful plaintext, status and length, and the zero result register/zero released length for every corrupted-tag case. Encryption TXT logs report pass/fail rather than recording every actual ciphertext/tag, so the encryption result relies on the runner's comparisons; physical measurements were not repeated by the reviewer.

### Measured wrapper cycles and calculated performance at 50 MHz

| Metric | Encryption | Valid-tag decryption | Invalid-tag decryption |
|---|---:|---:|---:|
| Full regression tests passed | 1,089 / 1,089 | 561 / 561 | 561 / 561 |
| Total input payload bytes | 17,424 | 4,488 | 4,488 |
| Total released/output payload bytes | 17,424 | 4,488 | 0 |
| Total wrapper cycles | 65,043 | 30,231 | 30,231 |
| Minimum cycles | 35 | 35 | 35 |
| Maximum cycles | 95 | 83 | 83 |
| Average cycles | 59.73 | 53.89 | 53.89 |
| Average FPGA latency (ns) | 1,194.55 | 1,077.75 | 1,077.75 |
| Aggregate input/payload throughput (Mbit/s) | 107.15 | 59.38 | 59.38 |
| Aggregate released/output payload throughput (Mbit/s) | 107.15 | 59.38 | 0.00 |
| Summed measured host transaction time (ms) | 2,193,544.863 | 1,179,542.344 | 1,179,484.126 |

Aggregate throughput = total payload bits / total FPGA processing time, not the arithmetic mean of individual throughputs. Latency uses 20 ns per wrapper cycle; host times include GPIO traffic and verification reads and are not FPGA latency. The first ten KATs contain no payload, so aggregate payload throughput is zero for those smoke runs. Count 529 (16 payload bytes, no AD) takes 47 cycles / 940 ns, or 136.17 Mbit/s. All 561 valid/invalid-tag pairs have identical total cycles; no plaintext is released on invalid tags. This does **not** establish constant-time or side-channel-resistant operation. The full ENC and DEC sets have different supported payload coverage, so aggregate throughput across those sets is not a like-for-like algorithm comparison.

### Provenance and evidence limits

The operator reported programming the matching automatic reference SOFs using JTAG before the encryption and decryption sessions on 2026-12-20. The decryption report header records source revision `d29a5cc4cbb3dffac6270d0130de161015f7f189`; this is the value supplied by the operator to the script, not an FPGA readback. The encryption script logs PASS and counter values but does not record a source commit or SOF checksum. The reference build IDs and checksums are listed in [the bitstream index](../bitstreams/README.md). No independent JTAG readback or programmer screenshot was archived for these runs.

The three submitted Python files and KAT file were verified byte-for-byte against their Git blob identities at commit `5093d7a256525a53e8937e14db738f0520defeea` (after the reference builds; the corresponding test-source inputs are unchanged). The submitted KAT SHA-256 is `bbbc34692fe05e5fda0a3b025585622ab3e3747495e5e3655b29aae8c2a4bd33`, matching both decryption report headers. The host reports Python 3.13.5 on Linux 6.18.50+rpt-rpi-2712-aarch64, with a nominal 50 MHz FPGA clock and a 5 ms GPIO hold time. The original decryption log timestamps are 2026-10-06 (09:55 and 09:56 +03:00), inconsistent with the December build and operator-reported run date. This indicates a host-clock/date inconsistency; the raw reports are preserved unchanged and the timestamps are not reliable evidence of the run date. Monotonic elapsed host times and FPGA cycle counts are separate from those wall-clock stamps.

## Verification limits

Review warnings (including the unrecognized Xilinx ASYNC_REG attribute, I/O requirements, timing coverage and CDC identification). Successful builds and positive internal timing slacks do not establish full electrical/CDC sign-off or correct physical operation. The archived hardware evidence establishes the reported functional test scope at the nominal 50 MHz clock; it does not establish operation at Fmax or full electrical, CDC, or security certification. Manual practice builds are not additional reference results. Historical Basys3 Performance data remain on the [performance branch](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/tree/performance/reports).
