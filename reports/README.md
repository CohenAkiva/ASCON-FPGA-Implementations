# Basic Implementation Reports — Altera MAX 10

## Scope and Provenance

This directory records the initial ASCON Basic encryption implementation on the Terasic DE10-Lite (Altera MAX 10, `10M50DAF484C7G`). The build tool is Quartus Prime Lite 25.1std.0 Build 1129, with a 50 MHz (20 ns) target clock.

| Parameter | Value |
|---|---|
| Branch | `altera-basic` |
| Trial build ID | [20261216_160616](encryption/20261216_160616/) |
| Base Git commit recorded | `d49288115ff5f49844abe837b06cb3a687f7ba98` |
| Local source snapshot | `C:/FPGA_Projects/Altera_Projects/automated_basic_encrypt/20261216_160616/sources/` |
| Power command failed | 0 |
| Extra timing command failed | 0 |
| Missing required reports | None recorded |
| Build status | BUILD COMPLETE — review reports before sign-off |

The working tree at build start contained a modified `scripts/build_encrypt.tcl` and untracked `constraints/de10_lite_encrypt.qsf` and `constraints/de10_lite_encrypt.sdc`. The SHA identifies the base commit, not all actual build inputs. The automation preserves the actual input snapshot locally. Consult [build_info.txt](encryption/20261216_160616/build_info.txt).

The figures below distinguish the initial manual Quartus run and the automated trial. Where a numerical result from the archived automatic build has not yet been examined, it is not presented as a verified final value. Generate a clean committed-source reference before final cross-platform analysis.

## Resource Utilization

| Metric | Encryption (initial manual build) | Decryption |
|---|---:|---|
| Post-fit logic elements | 3,360 / 49,760 (6.75%) | Pending |
| Registers | 2,425 | Pending |
| User I/O | 26 | Pending |
| Memory bits | 0 | Pending |
| Embedded multiplier 9-bit elements | 0 | Pending |
| PLLs | 0 | Pending |
| UFM / ADC blocks | 0 / 0 | Pending |

The initial Analysis & Synthesis log reports 3,606 logic cells, also reported by the automated synthesis log. This is not a post-fit LE count. Use `wrapper.map.rpt` and `wrapper.fit.rpt` / `wrapper.fit.summary` from the same archived build to establish official resource numbers.

### Hierarchical Utilization (initial synthesis)

| Hierarchy | Combinational functions (inclusive) | Registers (inclusive) | Exclusive combinational functions |
|---|---:|---:|---:|
| Entire wrapper | 2,699 | 2,425 | 713 |
| ASCON_TOP_LEVEL | 1,986 | 1,691 | 1,198 |
| ASCON_PERMUTATION | 788 | 648 | 12 |
| ASCON_ROUND | 776 | 0 | 776 |

The original hierarchy report shows totals with exclusive counts in parentheses. The cumulative rows overlap; do not add them. Confirm report column labels and final post-fit hierarchy before using the numbers in the publication.

The MAX 10 LE combines LUT4-based logic and register resources. Artix-7 Slice LUTs, registers and slices use different packing and resource definitions. Compare vendor-native post-fit utilization and architectural capability, not a one-to-one LE/LUT count. Hold the RTL variant and measurement scope consistent.

## Timing Analysis

The automatic trial timing output reports the following internal slack values at the 20 ns clock period:

| Timing model | Setup slack (ns) | Hold slack (ns) | Minimum pulse width slack (ns) |
|---|---:|---:|---:|
| Slow 1200 mV, 85°C | +9.554 | +0.340 | +9.645 |
| Slow 1200 mV, 0°C | +10.402 | +0.306 | +9.654 |
| Fast 1200 mV, 0°C | +15.087 | +0.147 | +9.325 |

Reported setup TNS is zero on the analyzed paths. Review the native `wrapper.sta.rpt` and `wrapper.sta.summary` for full corner-specific results and timing coverage.

### Fmax

The initial manual TimeQuest Slow 1200 mV 85°C Fmax Summary reported 95.73 MHz (restricted Fmax also 95.73 MHz) for CLK. This is consistent with the reported 50 MHz setup slack: approximately 1000 / (20 − 9.554) = 95.73 MHz. The native automatic-build Fmax entry still needs to be checked.

This is a tool-derived estimate for eligible paths, not a validated operating frequency. A faster constrained implementation, complete timing review and hardware validation would be required to establish faster operation. Latency and throughput additionally require cycle counts and a defined measurement scope.

### Critical Setup Path (initial manual analysis)

| Metric | Value |
|---|---|
| Source | `u_ascon\|PERM_INST\|DONE` |
| Destination | `u_ascon\|state_reg[98]` |
| Logic levels | 3 |
| Data path delay | 10.408 ns |
| Interconnect delay | 8.549 ns (approximately 82% of data delay) |
| Cell delay | 1.652 ns |
| Clock-to-output component | 0.207 ns |
| Reported setup slack | +9.554 ns |

The path is routing-dominated. Confirm endpoint names and delay breakdown in the archived `impl_timing_paths.rpt` and native STA reports before using this preliminary result as the automated reference measurement. The extra timing report uses the default netlist corner rather than explicitly enumerating all corners.

## Estimated Power

| Thermal power component | Encryption (initial manual Power Analyzer) |
|---|---:|
| Total | 143.94 mW |
| Core static | 90.15 mW |
| Core dynamic | 26.88 mW |
| I/O | 26.91 mW |
| Estimation confidence | Low — insufficient user toggle-rate data |

The automated power command succeeded. Its actual numerical results must be read from the archived `wrapper.pow.rpt` / `wrapper.pow.summary`; the table is the earlier manual estimate. These are model-based thermal power estimates, not measured board power. Compare power only with documented operating conditions, clock frequency and switching activity.

## Design Checks and Limitations

- Quartus completed encryption synthesis and fitting; compilation warnings require review.
- Warning 10335: inherited Xilinx `ASYNC_REG` attributes are not recognized. The QSF specifies Quartus synchronizer-identification assignments.
- Warning 169177: electrical interface review for 3.3-/3.0-/2.5-V I/O is required before physical connection. Do not interpret fitting as electrical approval.
- Some I/O/time paths are not fully constrained; the initial SDC covers CLK and the two asynchronous strobe-to-first-register exceptions.
- The initial targeted timing reports showed setup slack of +19.170 ns from write_sync1 to write_sync2 and +19.171 ns from read_sync1 to read_sync2.
- The preliminary metastability report identified four chains, with shortest reported chain length one register and reported design MTBF of 1e+09 years. These are model/tool results, not a hardware reliability measurement; inspect individual chain identification, assumptions and the additional single-stage crossings. The intended read/write strobe chains remain two-stage in RTL.
- Review bundled-data stability, reset assertion/deassertion, electrical conditions and timing coverage before wiring or testing. Internal timing closure alone is not complete interface sign-off.

## Report Inventory

The current trial directory contains 21 files:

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
| Encryption (trial) | 20261216_160616 | [ascon_basic_encrypt.sof](../bitstreams/encryption/20261216_160616/ascon_basic_encrypt.sof) |
| Decryption | — | Pending |

See [bitstreams](../bitstreams/README.md). File size and hash should be recorded for the final reference. The current artifacts are local, not yet confirmed on GitHub.

## Verification Status

| Verification stage | Encryption | Decryption |
|---|---|---|
| Synthesis / fitting | Completed | Pending |
| Internal timing at 50 MHz | Positive reported slack | Pending |
| Report and programming file generation | Completed | Pending |
| Clean committed-source reference build | Pending | Pending |
| External interface timing, CDC and electrical review | Pending | Pending |
| Physical FPGA programming (ASCON) | Pending | Pending |
| Raspberry Pi KAT testing | Pending | Pending |
| Physical power measurement | Pending | Pending |

Historical Xilinx results are maintained in the original Xilinx branches. New DE10-Lite hardware test logs should be stored under the matching operation in `reports/` and identify the exact programmed build. Do not mix them with the Basys3 results.

## Related Documentation

- [Build Instructions](../scripts/README.md)
- [FPGA Constraints](../constraints/README.md)
- [FPGA Bitstreams](../bitstreams/README.md)
- [Simulation Documentation](../simulation/README.md)
- [Software Documentation](../software/README.md)
- [Main Project Documentation](../README.md)

---

**ASCON Basic — MAX 10 Preliminary Implementation Results**
