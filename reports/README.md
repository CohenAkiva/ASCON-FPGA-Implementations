# Basic Implementation Reports — Altera MAX 10

## Scope and Provenance

Both independent Basic configurations target the Terasic DE10-Lite (Altera MAX 10, `10M50DAF484C7G`) using Quartus Prime Lite 25.1std.0 Build 1129 with a 50 MHz (20 ns) clock. Build date: 2026-12-17. Both references include the KEY0 reset polarity adaptation.

| Parameter | Encryption | Decryption |
|---|---|---|
| Reference build ID | [20261217_152102](encryption/20261217_152102/) | [20261217_152459](decryption/20261217_152459/) |
| Source commit | `8dda83dae8b0473432127f2627d28d6c9606a6ce` | `d3b7c7bad617e6a7768806800691c99e0514b0a6` |
| Branch | altera-basic | altera-basic |
| Working tree at build start | Clean | Clean |
| Power command failed | 0 | 0 |
| Extra timing command failed | 0 | 0 |
| Missing required reports | None | None |

See [encryption build_info.txt](encryption/20261217_152102/build_info.txt) and [decryption build_info.txt](decryption/20261217_152459/build_info.txt). Exact input snapshots are preserved locally in the matching timestamped folders beneath `Altera_Projects/automated_basic_encrypt/` and `Altera_Projects/automated_basic_decrypt/`. The shared cryptographic RTL is unchanged; both wrappers adapt only reset input polarity. The source commits differ because the encryption build artifacts were committed before compiling decryption.

Only one clean-source reference build per direction is retained in the active artifact directories.

## Resource Utilization

| Metric | Encryption | Decryption | DEC vs ENC |
|---|---:|---:|---:|
| Logic cells reported in synthesis console | 3,615 | 4,141 | +14.55% |
| Post-fit logic elements (LE) | 3,369 (6.77%) | 3,644 (7.32%) | +8.16% |
| Combinational functions (post-fit) | 2,709 | 2,978 | +9.93% |
| Registers | 2,425 | 2,444 | +0.78% |
| User I/O pins | 26 | 26 | 0 |
| Memory bits | 0 | 0 | 0 |
| Embedded multiplier 9-bit elements | 0 | 0 | 0 |
| PLLs / UFM / ADC blocks | 0 / 0 / 0 | 0 / 0 / 0 | 0 |

Source: both reference `wrapper.fit.summary` files and synthesis console logs. Pre-fit logic cells are not equivalent to final fitted LEs. The MAX 10 device contains 49,760 logic elements. An LE with LUT4 and associated register resources is not a one-to-one equivalent of an Artix-7 Slice LUT.

### Hierarchical Utilization (initial manual synthesis; historical)

| Hierarchy | ENC combinational functions | DEC combinational functions | ENC registers | DEC registers |
|---|---:|---:|---:|---:|
| ASCON core including permutation | 1,986 | 2,359 | 1,691 | 1,692 |
| AEAD core excluding permutation | 1,198 | 1,571 | 1,043 | 1,044 |
| ASCON_PERMUTATION (inclusive) | 788 | 788 | 648 | 648 |
| ASCON_ROUND | 776 | 776 | 0 | 0 |

The shared permutation and round have matching initial synthesis results. Inclusive hierarchy rows overlap; do not sum them. These are historical manual synthesis counts, not separately verified fitted hierarchy counts. The decryption wrapper's total hierarchy row was not supplied in this comparison.

## Timing Analysis

The following slack values are from the reference compilation timing output, in ns:

| Model | ENC Setup | DEC Setup | ENC Hold | DEC Hold | ENC Pulse Width | DEC Pulse Width |
|---|---:|---:|---:|---:|---:|---:|
| Slow 1200 mV, 85°C | +10.853 | +7.481 | +0.340 | +0.341 | +9.637 | +9.644 |
| Slow 1200 mV, 0°C | +11.576 | +8.399 | +0.305 | +0.307 | +9.650 | +9.653 |
| Fast 1200 mV, 0°C | +15.698 | +14.252 | +0.147 | +0.149 | +9.325 | +9.325 |

Setup and hold slack are positive on the reported internal paths at the 50 MHz target; reported setup/hold TNS is 0 ns. See both `wrapper.sta.rpt` and `wrapper.sta.summary` for complete timing-model details and coverage.

### Fmax

| Metric | Encryption | Decryption |
|---|---:|---:|
| Target frequency | 50 MHz | 50 MHz |
| CLK Fmax, slow 1200 mV 85°C | 109.33 MHz | 79.88 MHz |
| Restricted Fmax, same model | 109.33 MHz | 79.88 MHz |
| CLK Fmax, slow 1200 mV 0°C | 118.71 MHz | 86.20 MHz |

The native Fmax entries have been examined for both selected references, and the values agree with the estimate 1000 / (20 − setup slack) MHz for these paths. Fmax is a timing-model estimate for eligible clock paths, not a measured or guaranteed operating frequency. A higher operating frequency would require a suitable clock source, new timing requirements, and verification. Neither frequency nor slack alone establishes throughput or latency.

### Critical Setup Paths

See the reference `impl_timing_paths.rpt` reports for detailed setup paths. The initial manual encryption analysis reported a routing-dominated path from `u_ascon|PERM_INST|DONE` to `u_ascon|state_reg[98]` with 3 logic levels and 10.408 ns data delay, including 8.549 ns interconnect delay. This is a historical observation; confirm the specific path in each archived reference before using exact path figures in comparative analysis. The separate extra timing reports use the timing-netlist default corner, not an explicit multicorner sweep.

## Estimated Power

| Thermal power component | Encryption | Decryption |
|---|---:|---:|
| Total | 151.52 mW | 152.12 mW |
| Core static | 90.18 mW | 90.19 mW |
| Core dynamic | 27.28 mW | 27.88 mW |
| I/O | 34.05 mW | 34.05 mW |
| Estimation confidence | Low | Low |

Source: both reference `wrapper.pow.summary` files. The decryption estimate is 0.60 mW higher (approximately 0.40%). The models report insufficient user-provided toggle-rate data. These are estimated thermal power values, not measured board power. Fair cross-platform comparisons require representative switching activity and documented operating conditions.

## Design Checks and Limitations

- Full reference compilation completed with zero errors and 11 warnings for encryption, 12 for decryption.
- Quartus warning 10335 concerns inherited Xilinx `ASYNC_REG` attributes; both Quartus QSF files use synchronizer-identification assignments. The extra warning in the decryption front-end concerns an assigned but unread signal (`is_ad_latched`).
- Warning 169177 identifies MAX 10 I/O electrical requirements. This is not resolved by a successful Fitter run. Both current compilation logs report RESET_N using 3.3 V Schmitt Trigger at B8.
- The SDC defines CLK and sets false-path exceptions for the two asynchronous strobe-to-first-stage paths. External GPIO timing is not fully constrained.
- The intended read/write strobe chains each have two stages in the RTL. TimeQuest reports four synchronizer chains, with a shortest identified chain of one register, and a modeled MTBF of 1e+09 years in the preliminary analyses. Individual chain identity and assumptions must be reviewed; this is not a hardware reliability guarantee.
- Both configurations passed functional Raspberry Pi hardware verification; external interface and electrical analysis, bundled address/data stability and timing, and reset-release review remain open. No reset synchronizer was added; the logs report no recovery/removal paths, not proof that reset release is safe.

## Report Inventory

Each reference build uses the following 21-file report layout; both metadata files confirm that all required reports were generated:

| Category | Files |
|---|---|
| Build provenance | `build_info.txt` |
| Analysis & Synthesis | `wrapper.map.rpt`, `wrapper.map.summary` |
| Fitter / I/O | `wrapper.fit.rpt`, `wrapper.fit.summary`, `wrapper.fit.smsg`, `wrapper.pin` |
| Compilation flow / Assembler / EDA | `wrapper.flow.rpt`, `wrapper.asm.rpt`, `wrapper.eda.rpt` |
| Timing Analyzer | `wrapper.sta.rpt`, `wrapper.sta.summary`, `timing_console.log` |
| Extra timing / CDC | `impl_timing_paths.rpt`, `impl_check_timing.rpt`, `impl_metastability.rpt`, `impl_cdc_write.rpt`, `impl_cdc_read.rpt` |
| Power Analyzer | `wrapper.pow.rpt`, `wrapper.pow.summary`, `power_console.log` |

Keep the native Quartus reports unchanged. The extra reports aid comparison with the previous Vivado report set but are not exact equivalents of Vivado DRC, methodology or CDC reports.


## Reference Bitstreams

| Direction | Build ID | File |
|---|---|---|
| Encryption | 20261217_152102 | [ascon_basic_encrypt.sof](../bitstreams/encryption/20261217_152102/ascon_basic_encrypt.sof) |
| Decryption | 20261217_152459 | [ascon_basic_decrypt.sof](../bitstreams/decryption/20261217_152459/ascon_basic_decrypt.sof) |

The locally computed SHA-256 values are recorded in [bitstreams](../bitstreams/README.md). Both selected reference artifacts and their report sets were verified present on the GitHub branch.

## Superseded Builds and Reset Change Comparison

The December 16 reference builds used an external active-high RESET (AA8). The active December 17 references use the onboard KEY0 active-low RESET_N input at B8 with an internal polarity inversion. The old references remain in Git history; the decryption and encryption trial build notes remain in the [changelog](../docs/CHANGELOG.md).

| Metric | ENC previous | ENC KEY0 | DEC previous | DEC KEY0 |
|---|---:|---:|---:|---:|
| Reference ID | 20261216_164705 | 20261217_152102 | 20261216_180843 | 20261217_152459 |
| Fitted logic elements | 3,360 | 3,369 | 3,642 | 3,644 |
| Combinational functions | 2,700 | 2,709 | 2,977 | 2,978 |
| Registers | 2,425 | 2,425 | 2,444 | 2,444 |
| Fmax, slow 85°C | 95.73 MHz | 109.33 MHz | 78.25 MHz | 79.88 MHz |
| Setup slack, slow 85°C | +9.554 ns | +10.853 ns | +7.220 ns | +7.481 ns |
| Estimated thermal power | 143.94 mW | 151.52 mW | 145.95 mW | 152.12 mW |

Changes in fitted resources, timing and power reflect the whole compilation, including changes in placement, routing and I/O settings. They cannot be attributed to a single inverter or treated as an isolated architectural comparison. All power estimates have low confidence. No hardware speed, power, or functional result is inferred from these builds.

Both new clean-source build metadata files record independent source snapshots. The source commits differ because the new encryption artifacts were committed before compiling decryption; the reset adaptation and build source files were already committed in the encryption source commit. Full-file hashes identify configurations, not equivalence of their internal payloads.

## Hardware Verification

**Archive date:** 2026-12-20. **Platform:** Raspberry Pi 5 connected over GPIO/JP1 to Terasic DE10-Lite (MAX 10), onboard 50 MHz clock, manual KEY0 reset. The operator confirmed that the programmed images were the final ENC `20261217_152102` and DEC `20261217_152459` reference SOFs listed above. Their archived hashes appear in [bitstreams](../bitstreams/README.md). The hardware logs do not themselves embed the SOF hashes, exact command lines, or build commit, so historical image association relies on the operator's confirmation, with additional corroboration for decryption below.

**Additional image identity check (2026-12-20):** The operator reran CertUtil SHA-256 on both local reference SOFs; both matched their previously recorded hashes. The supplied decryption Quartus Programmer screenshot shows JTAG, the 10M50DAF484 device, 100% (Successful), Checksum and Usercode `0050A265`, matching the [final decryption Assembler report](decryption/20261217_152459/wrapper.asm.rpt) (both `0x0050A265`). The [final encryption Assembler report](encryption/20261217_152102/wrapper.asm.rpt) records Checksum and Usercode `0x004C290B`; no historical encryption Programmer screenshot was available. The screenshot corroborates the reported decryption programming, but does not independently establish the exact historical image hash; the encryption programming remains operator-confirmed.\n\n| Direction / test | Report | PASS | FAIL |
|---|---|---:|---:|
| Encryption — Count 529 | [log](encryption/hardware/basic_encryption_count529.txt) | 1 | 0 |
| Encryption — first 10 vectors | [log](encryption/hardware/basic_encryption_10_cases.txt) | 10 | 0 |
| Encryption — all 1,089 vectors | [log](encryption/hardware/basic_encryption_full_1089.txt) | 1,089 | 0 |
| Decryption — valid TAG | [log](decryption/hardware/basic_decryption_positive.txt) | 1 | 0 |
| Decryption — corrupted TAG | [log](decryption/hardware/basic_decryption_negative.txt) | 1 | 0 |
| Decryption — first 10 vectors, both modes | [log](decryption/hardware/basic_decryption_10_cases.txt) | 20 | 0 |
| Decryption — all 561 supported vectors, both modes | [log](decryption/hardware/basic_decryption_full_1122.txt) | 1,122 | 0 |
| **Full regressions only** | | **2,211** | **0** |
| **All recorded executions including repeated smoke tests** | | **2,244** | **0** |

The encryption full regression covers all 1,089 records (AD and plaintext lengths 0–32 bytes in the dataset). The Basic decryption wrapper restricts ciphertext to 0–16 bytes per transaction, yielding 561 eligible records with AD lengths 0–32 bytes. Each eligible vector was tested with its valid TAG and a corrupted TAG (first byte XOR 0x80). Valid cases returned status 0x17 (AUTH=1, VALID=1, DONE=1, ERROR=0), exact plaintext and length. Rejected cases returned 0x05 (AUTH=0, VALID=0, DONE=1, ERROR=0), zero length and hidden plaintext. The test utility additionally checks the hidden result register; the report records the displayed empty result, flags and PASS outcome. These results demonstrate tested functional behavior, not formal security or side-channel resistance.

**Independent archive review:** All expected KAT Count/AD/PT-length records and PASS outcomes were matched against [the repository dataset](../verification/KAT/LWC_AEAD_KAT_128_128.txt) (Git blob `59c21f0a13209f95567a06e3f9066a38ce223a16`, SHA-256 `bbbc34692fe05e5fda0a3b025585622ab3e3747495e5e3655b29aae8c2a4bd33`). The encryption console logs contain validation outcomes rather than raw ciphertext/TAG values; those values were checked by the Python runner. The detailed decryption reports were cross-checked against reference KEY, NONCE, AD, ciphertext, valid/corrupted TAG, displayed plaintext, status, length and expected results for every record. All seven supplied files were archived byte-for-byte.

**Timestamp caveat:** The two detailed decryption reports contain host-generated timestamps `2026-10-06T06:13:08` and `2026-10-06T06:14:33`, which precede the final December 17 builds. These host clock readings cannot establish the actual test date. The operator confirmed the final SOFs; the logs were supplied and reviewed in the December 20 session. Original timestamps are preserved unmodified.

### Hardware report SHA-256 checksums

| Original report | SHA-256 |
|---|---|
| [basic_decryption_10_cases.txt](decryption/hardware/basic_decryption_10_cases.txt) | `209e48468c61a031def06ffe2b7fbe391dce979bb0a9cc5973b013ad136ce4fb` |
| [basic_decryption_full_1122.txt](decryption/hardware/basic_decryption_full_1122.txt) | `ee1a69f0e5856c81475cbba609fc113bc52a15490811596728a250eb17d563e6` |
| [basic_decryption_negative.txt](decryption/hardware/basic_decryption_negative.txt) | `175fa301529a671e436799ba49152109d31d143a3de4375b75b4de707703e886` |
| [basic_decryption_positive.txt](decryption/hardware/basic_decryption_positive.txt) | `5fe898d468d59c537c66a495455565694d418e6b3b807c88cec374228a70ec50` |
| [basic_encryption_10_cases.txt](encryption/hardware/basic_encryption_10_cases.txt) | `fc4a030d2634f48c72d78c50a08976b906117b86ed7a58963eaa97ca53d89bb7` |
| [basic_encryption_count529.txt](encryption/hardware/basic_encryption_count529.txt) | `ff9980a6551d4f2559f8bbc0a8f389f8178c393565ddd23ca53e3e4963b00899` |
| [basic_encryption_full_1089.txt](encryption/hardware/basic_encryption_full_1089.txt) | `e5594300e5c1992015be1a2c34af0aead9c81013eb7ec66d725b22caa2b9a958` |

The Basic RTL has no dedicated performance counters; these are functional test outcomes, not measured cycle counts, latency, throughput, Fmax or power. Updated wrapper RTL simulation regressions, full external GPIO electrical/timing/CDC and reset-release review, and physical power measurement remain separate pending tasks.

## Verification Status

| Stage | Encryption | Decryption |
|---|---|---|
| Synthesis / fitting | Completed | Completed |
| Reported internal timing at 50 MHz | Passed | Passed |
| Reports and SOF generation | Completed | Completed |
| Clean committed-source reference build | Completed | Completed |
| KEY0 reset adaptation | Compiled; manual operation exercised; release analysis pending | Compiled; manual operation exercised; release analysis pending |
| Updated wrapper simulation regressions | Pending | Pending |
| External interface timing, CDC and electrical review | Pending | Pending |
| Physical ASCON FPGA programming | Completed (operator-confirmed) | Completed (operator-confirmed) |
| Raspberry Pi hardware KAT verification | Passed 1,089/1,089 | Passed 1,122/1,122 (both TAG modes) |
| Negative authentication verification on hardware | N/A | Passed 561/561 in full regression |
| Physical power measurement | Pending | Pending |

Historical Xilinx artifacts and hardware logs are maintained in the original Xilinx branches. The new DE10-Lite logs are archived above with reference build provenance and stated limitations.

## Related Documentation

- [Build Instructions](../scripts/README.md)
- [FPGA Constraints](../constraints/README.md)
- [FPGA Bitstreams](../bitstreams/README.md)
- [Simulation Documentation](../simulation/README.md)
- [Software Documentation](../software/README.md)
- [Main Project Documentation](../README.md)

---

**ASCON Basic — MAX 10 reference build and functional hardware verification results**
