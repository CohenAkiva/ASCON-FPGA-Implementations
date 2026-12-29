# DE10-Lite — instrumented compact ASIC-origin physical KAT and cycle counters

## Result and coverage

**All 1,089 distinct KAT vectors eventually PASS, including exact cycle counters.** This is cumulative coverage across segmented runs and retries, not an uninterrupted zero-failure run. Nine paired original TXT/CSV reports contain 1,099 executed attempts: 1,096 PASS and 3 FAIL. The three failures each subsequently passed. Four supplied subset KAT inputs are archived unchanged; their Count, key, nonce, AD, PT and expected CT/tag fields were compared with the full [canonical KAT](../../../../../verification/KAT/LWC_AEAD_KAT_128_128.txt). All matched exactly, and no Count is missing.

| Raw TXT and CSV | Selected vectors | Executed / pass / fail |
|---|---|---:|
| [Full TXT](de10_lite_performance_full.txt) / [CSV](de10_lite_performance_full.csv) | 1–1089 | 247 / 246 / 1 |
| [Retry 247 TXT](de10_lite_performance_retry247.txt) / [CSV](de10_lite_performance_retry247.csv) | 247 | 1 / 1 / 0 |
| [Retry 247, 10 ms TXT](de10_lite_performance_retry247_slow.txt) / [CSV](de10_lite_performance_retry247_slow.csv) | 247 | 1 / 1 / 0 |
| [Remaining TXT](de10_lite_performance_remaining.txt) / [CSV](de10_lite_performance_remaining.csv) | 248–1089 | 561 / 560 / 1 |
| [Retry 808 TXT](de10_lite_performance_retry808.txt) / [CSV](de10_lite_performance_retry808.csv) | 808 | 1 / 1 / 0 |
| [Retry 808, 10 ms TXT](de10_lite_performance_retry808_slow.txt) / [CSV](de10_lite_performance_retry808_slow.csv) | 808 | 1 / 1 / 0 |
| [Remaining 809 TXT](de10_lite_performance_remaining_809.txt) / [CSV](de10_lite_performance_remaining_809.csv) | 809–1089 | 33 / 32 / 1 |
| [Diagnostic TXT](de10_lite_performance_diagnostic.txt) / [CSV](de10_lite_performance_diagnostic.csv) | 246, 247, 807, 808, 840, 841 | 6 / 6 / 0 |
| [Remaining 842 TXT](de10_lite_performance_remaining_842.txt) / [CSV](de10_lite_performance_remaining_842.csv) | 842–1089 | 248 / 248 / 0 |

Subset inputs: [248–1089](kat_subsets/KAT_remaining_248_1089.txt), [809–1089](kat_subsets/KAT_remaining_809_1089.txt), [842–1089](kat_subsets/KAT_remaining_842_1089.txt), [six-case diagnostic](kat_subsets/KAT_diagnostic.txt).

## Independent audit and measurement summary

[All attempts extracted from TXT](all_attempts_from_txt.csv) and [consolidated unique passing cases extracted from TXT](consolidated_from_txt.csv) are derived tables, **not native Raspberry Pi CSVs**. All raw TXT files are retained unchanged. All nine native CSVs have now been added under their original run names (upload duplicate suffixes normalized; byte contents unchanged). The [consolidated native CSV](consolidated_from_native_csv.csv) selects the same 1,089 passing 5 ms rows, keeps the original unrounded numeric fields and adds the source CSV and GPIO hold columns. All 1,099 native CSV records match the associated TXT status, Count, lengths, phase/total cycles and rounded timing results. Independent checks additionally verified per-phase core-active counts, core-active latency, nominal clock, FPGA and host throughput conversions against the FSM schedule and Basys3 records. Eight retransmitted TXT files were byte-identical to the archived originals; no duplicates added. The TXT host times and throughput are rounded as printed. The consolidated table takes one passing 5 ms result for each Count; it does not discard failed attempts from the archive. All 1,099 reported count records (including the three CT mismatch attempts) match the independent FSM schedule, the [full simulation CSV](../../../simulation/asic_performance_20261227_151944.csv) and the [Basys3 physical measurement archive](../../basys3/20261228_151422/README.md) for Count, AD/PT lengths, INIT/AD/PT/total cycles and total core-active cycles. All 33 × 33 length combinations (0–32 bytes) are represented. For each successful KAT the runner reports CT and TAG acceptance; successful log rows do not print actual CT/tag bytes, unlike the separately audited [baseline archive](../../../../encryption/de10-lite/20261227_113222/hardware/README.md).

| Metric | DE10-Lite |
|---|---:|
| Nominal CLK | 50 MHz |
| Total transaction cycles (1,089 unique cases) | 49,632 |
| Total round-active cycles | 44,088 |
| Mean total cycles | 45.5758 |
| Mean round-active cycles | 40.4848 |
| Mean remaining cycles | 5.0909 |
| Min / max total cycles | 28 / 72 |
| Mean transaction duration at nominal 50 MHz | 911.52 ns |
| Total plaintext payload | 17,424 bytes |
| Pooled payload throughput at nominal 50 MHz | 140.43 Mbit/s |
| Total host time (native CSV, unique 5 ms passing rows only) | 3,279.10 s |

All count totals are identical to Basys3 at 100 MHz (455.76 ns mean; 280.85 Mbit/s pooled). These are cycle-derived service metrics at nominal board clocks, excluding GPIO transfer, poll and readout overhead; neither is measured operation at Fmax.

## Observed failures and limits

All three original failures had AD=15 bytes, CT byte index 1 (zero-based) unequal, correct TAG and exact expected counters:

| Count | PT bytes | Expected CT byte 1 | Read CT byte 1 | Last control byte for the affected PT block |
|---:|---:|---|---|---|
| 247 | 7 | FD | 1F | 1F (last partial length 7) |
| 808 | 24 | FD | 01 | 01 (nonfinal full block) |
| 841 | 25 | FD | 01 | 01 (nonfinal full block) |

The expected CT and TAG in the failure records were independently compared to the canonical KAT. Every other CT byte matches. The observed erroneous byte equals the last written control byte according to the host protocol. This suggests a possible read/write interface or buffer corruption/transfer issue, e.g. an unintended write, **not a demonstrated root cause**. Both 247 and 808 passed individually at 5 and 10 ms; all six paired diagnostic cases passed in one 5 ms invocation with no per-vector manual reset. 841 also passed in that diagnostic. No RTL change or rebuild was reported. The segmented run records three intermittent failures, not a clean reliability sign-off; a continuous repeat and instrumented bus-level diagnosis are appropriate if required for a final reliability claim. The baseline full hardware KAT already passed independently.

## Associated archived build and provenance

- Build ID `20261229_163458`, Quartus Prime Lite 25.1std.0 Build 1129, device 10M50DAF484C7G, native 50 MHz. Source commit `0d8dfead63cab08865196a008aae3afc0903fa10`; upstream corrected RTL `1660c3c3c377fb716d26f594bf8e45191114b750`; measurement map v1.
- [Operator's original build console transcript](operator_build_console.txt) records completed compilation, power and extra timing commands, no missing reports/report errors, 2,277 LEs, 2,261 combinational functions, 860 registers, 26 pins, estimated 143.67 mW total and 14.99 mW core dynamic, low-confidence toggle/activity data; slow 85 C Fmax 120.67 MHz, slow 0 C Fmax 128.92 MHz; worst internal setup +11.713 ns, worst hold +0.148 ns, all displayed TNS zero. The transcript also reports setup/hold constraint coverage limitations and electrical warnings. No sign-off claim is made; compare uninstrumented Basic for area/power.
- [Archived programming file](../../../../../bitstreams/performance/encryption/de10-lite/20261229_163458/ascon_asic_performance_encrypt.sof), 3,216,561 bytes; independently verified against [build metadata](../../../encryption/de10-lite/20261229_163458/build_info.txt). SHA-256 `03330b1bf62c17ecac61e509dcc3e23b7e6c27939feb7745dd62b8a7b6c3e094` matches the operator's reported local certutil verification. Three remaining-range transcripts record this operator-supplied hash; the original full and diagnostic/retry logs do not record it. The signature/version confirms the measurement variant, not the exact bitstream bytes. Exact programming operation evidence has not been provided for this build. All 15 required build reports and two console logs are present and nonempty in the [Quartus build archive](../../../encryption/de10-lite/20261229_163458/). The archived Fitter, Power and STA summaries match the previously supplied console transcript. The SOF SHA-256 was computed independently from the GitHub file bytes and matches build metadata. This is archive and summary verification, not full timing, CDC or electrical sign-off.
- Pending: exact programming-operation evidence; the archived SOF and all required reports are present. No rebuild is required.

Keep the uninstrumented baseline and this measurement-only variant separate. No design or constraints were changed by this archival update.
