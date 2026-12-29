# DE10-Lite — official compact ASIC-origin encryption

## Archived build 20261227_113222

- [Build metadata](20261227_113222/build_info.txt): clean source commit `980b82ecc1ec9a640578017c7d434740e87a4171`; upstream RTL commit `1660c3c3c377fb716d26f594bf8e45191114b750`. All six input blob IDs match the archived sources; the three upstream RTL blobs match Shlomo's upstream main at audit time.
- Quartus Prime 25.1std.0 Lite, MAX 10 `10M50DAF484C7G`, 50 MHz (20 ns), top `wrapper`. Full manual and automated compilation completed; reported metrics match.
- [SOF](../../../bitstreams/encryption/de10-lite/20261227_113222/ascon_asic_encrypt.sof): 3,216,561 bytes. SHA-256 independently checked from the GitHub file: `2405be21f4aa0dfc20d649d53bf8bf3d1febdd4349866dcf3b4e6ff7aa707d21`.
- All 15 required nonempty raw reports, build metadata and Fitter message file are present, no report-error files. The two auxiliary console logs (`power_console.log`, `timing_console.log`) were excluded by .gitignore and are not archived. No rebuilt or fabricated log is substituted.

## Post-fit results

| Metric | Result |
|---|---:|
| Logic elements / combinational functions | 1,880 / 1,880 |
| Registers | 601 |
| Core logic cells / dedicated registers (hierarchy) | 1,498 / 461 |
| Pins | 26 |
| Memory bits / multiplier elements | 0 / 0 |
| Slow 85 C Fmax | 89.03 MHz |
| Slow 85 C setup / hold slack | +8.768 / +0.342 ns |
| Minimum hold slack across reported models | +0.148 ns |
| Total estimated thermal power | 137.70 mW |
| Core dynamic / static / I/O | 12.77 / 90.12 / 34.81 mW |
| Power estimate confidence | Low |

Sources: [fit summary](20261227_113222/wrapper.fit.summary), [hierarchy](20261227_113222/wrapper.fit.rpt), [Fmax](20261227_113222/wrapper.sta.rpt), [timing summary](20261227_113222/wrapper.sta.summary), [timing paths](20261227_113222/impl_timing_paths.rpt), [power summary](20261227_113222/wrapper.pow.summary). Fmax is a post-fit timing estimate; power is vectorless.

## Verification boundaries

- All 26 assigned board locations match the [fitted pin report](20261227_113222/wrapper.pin); CLK P11, KEY0 RESET_N B8. Physical GPIO operation was verified by the full KAT campaign; complete electrical sign-off is distinct from functional acceptance.
- Reported clock-bound setup, hold and pulse width slacks are positive, no missing internal clocks. [check_timing](20261227_113222/impl_check_timing.rpt) lists 16 inputs and 8 outputs without external delays and no virtual clock. External GPIO timing/reset release are not signed off.
- The [write synchronizer path](20261227_113222/impl_cdc_write.rpt) has setup slack +18.645 ns; [metastability report](20261227_113222/impl_metastability.rpt) identifies one two-register chain. This does not establish safety of the whole bundled GPIO interface.
- The [official RTL KAT transcript](../../simulation/asic_wrapper_shlomo_full_20261227_102249.txt) passed 1,089/1,089. [Physical baseline hardware KATs](20261227_113222/hardware/README.md) passed 1,089/1,089, independently audited for all CT/tag bytes against the original dataset. The exact loaded-file SHA-256 remains unrecorded; a prior reset-startup error was followed by a passing retry.
