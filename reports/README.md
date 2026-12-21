# Implementation Reports — Altera Extended Decryption

## Encryption — reused from Basic

Refer to [Basic encryption implementation reports](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/tree/46cf6f807110e810af06049d43c3e3ceb76c79d3/reports/encryption/20261217_152102) and [Basic hardware results](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/tree/46cf6f807110e810af06049d43c3e3ceb76c79d3/reports/encryption/hardware). No duplicate encryption reports are archived in this branch. No independent Extended encryption build or test is claimed.

## 1. Extended decryption implementation

- Build: [`20261221_151008`](decryption/20261221_151008) (source commit [`f4e726c`](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/tree/f4e726c830c37d83a0516afc7fcb14857f03b082)).
- Quartus Prime 25.1std.0 Build 1129 SC Lite Edition, MAX 10 `10M50DAF484C7G`, top entity `wrapper`.
- Clean working tree at build start; compilation, Power Analyzer and extra timing reports completed without build-script report-generation errors. The operator reproduced the reported resource, Fmax and power figures in a separate manual project.
- Programming image: [ascon_extended_decrypt.sof](../bitstreams/decryption/20261221_151008/ascon_extended_decrypt.sof).
- SOF SHA-256: `c7e93aecafdbe5d98183b4ba64d14cee2bae5e3f86630cc12ad4d0019fc202dc` (verified against archived file and recorded local checksum).

| Metric | Result |
|---|---:|
| Logic elements | 3,681 / 49,760 (7%) |
| Combinational functions | 3,008 |
| Dedicated registers | 2,446 |
| User pins | 26 / 360 |
| Memory bits, multipliers, PLLs, UFM, ADC | 0 |
| Target frequency | 50 MHz |
| Fmax (slow 85 C / slow 0 C) | 77.94 / 83.04 MHz |
| Worst setup slack | +7.170 ns |
| Worst hold slack | +0.148 ns |
| Worst minimum pulse width slack | +9.325 ns |
| TNS (reported CLK checks) | 0.000 ns |
| Estimated total thermal power | 152.14 mW |
| Core dynamic / static / I/O thermal power | 27.90 / 90.19 / 34.05 mW |

Power Analyzer confidence is **low** because the toggle-rate data is insufficient; these are vectorless estimates, not physical power measurements. Fmax is the reported internal clock-domain limit, not an external-interface operating guarantee.

### Relevant report files

| Evidence | Files |
|---|---|
| Build provenance | [build_info.txt](decryption/20261221_151008/build_info.txt) |
| Compilation and device resources | [wrapper.flow.rpt](decryption/20261221_151008/wrapper.flow.rpt), [wrapper.fit.summary](decryption/20261221_151008/wrapper.fit.summary), [wrapper.map.rpt](decryption/20261221_151008/wrapper.map.rpt) |
| Fitted pin assignments | [wrapper.pin](decryption/20261221_151008/wrapper.pin) |
| Internal timing | [wrapper.sta.summary](decryption/20261221_151008/wrapper.sta.summary), [wrapper.sta.rpt](decryption/20261221_151008/wrapper.sta.rpt), [impl_timing_paths.rpt](decryption/20261221_151008/impl_timing_paths.rpt) |
| Power | [wrapper.pow.summary](decryption/20261221_151008/wrapper.pow.summary), [wrapper.pow.rpt](decryption/20261221_151008/wrapper.pow.rpt) |
| Constraint coverage and synchronization | [impl_check_timing.rpt](decryption/20261221_151008/impl_check_timing.rpt), [impl_cdc_write.rpt](decryption/20261221_151008/impl_cdc_write.rpt), [impl_cdc_read.rpt](decryption/20261221_151008/impl_cdc_read.rpt), [impl_metastability.rpt](decryption/20261221_151008/impl_metastability.rpt) |

All 26 fitted user-pin locations match the QSF. The reported CLK setup, hold and minimum pulse-width checks pass. The targeted write and read synchronizer setup paths have +18.669 ns and +19.172 ns slack respectively. However, the constraint-coverage report lists 17 inputs and 8 outputs without specified external delays; the STA report has no recovery/removal paths to report, and the metastability report identifies one-register chains sourced from RESET_N rather than establishing the complete strobe CDC paths. The Fitter also reports warning 169177 for the electrical interface. These findings are retained as engineering limitations; the build and functional verification are not complete external timing, CDC, reset-release or electrical sign-off.

## 2. Hardware functional verification

**Result: 4,290 distinct applicable tests passed over all 1,089 KAT vectors.** Tested on DE10-Lite with Raspberry Pi 5, 50 MHz clock, KEY0 reset and a 5 ms GPIO phase delay. The operator confirmed use of the same archived SOF for both complementary runs.

| Test mode | Distinct passes |
|---|---:|
| Valid authentication and recovered plaintext | 1,089 |
| Invalid authentication tag | 1,089 |
| Invalid ciphertext (nonempty ciphertext) | 1,056 |
| Invalid associated data (nonempty AD) | 1,056 |
| **Total** | **4,290** |

The consolidated coverage was checked against the repository KAT file: every expected (Count, test mode) pair is present precisely once across the two principal logs, and the logged inputs, plaintext and status agree with the KAT expectations. The KAT domain includes AD and plaintext lengths from 0 through 32 bytes, with multi-block cases.

| Raw log | Scope and outcome |
|---|---|
| [extended_decryption_positive.txt](decryption/hardware/extended_decryption_positive.txt) | Valid TAG accepted, plaintext 20, STATUS 0xD7 |
| [extended_decryption_negative.txt](decryption/hardware/extended_decryption_negative.txt) | Invalid TAG rejected; plaintext hidden, STATUS 0x0D |
| [extended_decryption_10_cases.txt](decryption/hardware/extended_decryption_10_cases.txt) | Counts 1–10: 29 PASS, 0 FAIL |
| [extended_decryption_full_4290.txt](decryption/hardware/extended_decryption_full_4290.txt) | Interrupted original full run: Counts 1–806 completed; 3,166 PASS, 1 FAIL (Count 807 positive STATUS timeout) |
| [extended_decryption_retry_807.txt](decryption/hardware/extended_decryption_retry_807.txt) | Diagnostic retry of Count 807 after reprogramming: 4 PASS, 0 FAIL |
| [extended_decryption_remaining.txt](decryption/hardware/extended_decryption_remaining.txt) | Counts 807–1089: 1,124 PASS, 0 FAIL |

### Interruption and resumption

The initial full campaign stopped at Count 807 when the FPGA board lost power as the connected computer switched off (operator reported). The raw report records `STATUS timeout: mask=0x01, expected=0x01, last=0x00`; the failure is not erased or reclassified as a successful execution. After reprogramming the same SOF and resetting with KEY0, a targeted retry passed and the entire remaining range was tested successfully. The initial run's 3,166 successful tests plus the continuation's 1,124 successful tests provide the complete 4,290 distinct-test coverage. The 29-test smoke run and the four-test diagnostic retry are overlapping checks and are not counted again. This is a complete coverage result across two runs, not an uninterrupted 4,290-test execution.

All six original reports remain unmodified. Negative tests verify rejection and hidden plaintext for the tested corruptions **under the trusted-identical-replay assumption**. They are not proof of security against a compromised host or of side-channel resistance. Host execution times include GPIO delays and are not FPGA cycle counts.

See [software](../software/README.md) for commands and [RTL](../rtl/README.md) for architectural limitations.
