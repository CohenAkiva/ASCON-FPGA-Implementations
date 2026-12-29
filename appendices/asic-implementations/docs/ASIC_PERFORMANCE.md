# ASIC-origin Performance — measurement-only variant

This variant is for the reciprocal architecture/technology comparison with Shlomo Abrams. It uses the **exact same official corrected** [round and core](../rtl/README.md), upstream `1660c3c3c377fb716d26f594bf8e45191114b750`. The original `tt_um_ascon.v`, original adapters, RTL tests, constraints, bitstreams and archived results remain intact. The separate instrumented interface derives from the official wrapper and only adds observation, counter registers, and read decoding; the write protocol, data path, key/nonce/state registers and permutation FSM are not changed.

The Verilog [monitor](../rtl/performance/ascon_performance_monitor.v) follows the legacy and core-edge semantics of Akiva's [VHDL Performance monitor](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/blob/2cdaf0037216618b24f9ae5386eb3158dac47369/rtl/common/ASCON_PERFORMANCE_MONITOR.vhd). Credit the upstream authors; the derivative is measurement infrastructure, not an official new upstream ASIC release.

## Files and board selection

| Shared RTL (both boards) | Purpose |
|---|---|
| `rtl/common/ascon_round.v` | Original round, unchanged |
| `rtl/encryption/ascon_core.v` | Original core, unchanged |
| `rtl/performance/ascon_performance_monitor.v` | 32-bit clock counters |
| `rtl/performance/tt_um_ascon_performance.v` | New measurement wrapper |
| One of `rtl/performance/wrapper_basys3_performance.v` / `wrapper_de10_lite_performance.v` | Board top, module `wrapper` |

Use only the selected board adapter. Do not include the baseline board adapters in the same FPGA build: they also define `wrapper`. The original `tt_um_ascon.v` is needed only in the lockstep testbench, not for synthesizing Performance. Native pin locations, wiring, clock and reset remain the same: Basys3 BTNC (active-high, 100 MHz); DE10-Lite KEY0 (active-low, 50 MHz). Basys3 uses the existing XDC; MAX 10 uses the separate Performance QSF (only synchronizer hierarchy naming differs from the original) with the existing SDC.

## Register map

Canonical host protocol is preserved. Byte order is LSB first for counters, and external KAT byte 0 remains byte 0 of the shared buffer/tag. `TO_READ` is physically unused, as in the original wrapper; reads are combinational. Measurement adds a busy flag to status, allowing reads only after latched counters are stable.

| Read address | Meaning |
|---|---|
| 0x00–0x0F | Ciphertext / shared buffer (unchanged) |
| 0x10 | Status: original bits 0..5 (nonce/key/AD/PT ready, CT ready, tag ready); bit 6 = measurement busy; bit 7 = 0 |
| 0x11–0x14 | CORE_LAST_LATENCY (32-bit) |
| 0x15–0x18 | CORE_LAST_ACTIVE (32-bit) |
| 0x19–0x1C | CORE_TOTAL_ACTIVE (32-bit) |
| 0x1D / 0x1E | Measurement signature 0xA5 / version 0x01 |
| 0x20–0x2F | Authentication tag (canonical address unchanged) |
| 0x36–0x39 (54–57) | LAST_CYCLES, same counter addresses as Akiva's Performance |
| 0x3A–0x3D (58–61) | TOTAL_CYCLES, same counter addresses as Akiva's Performance |

The original redundant tag mirror at 0x36..0x3D is repurposed only in this measurement copy. Use 0x20..0x2F for tag reads. All writes remain original: write buffer bytes to 0x00..0x0F, control at 0x10 (load bit 0, last bit 1, partial length bits 5:2, AD-empty bit 6). The monitor assumes the original legal, nonoverlapping command protocol; it does not police or alter invalid upstream commands. Wait for the expected ready status **and measurement busy = 0** between commands.

## Exact measurement definition

The **command** counter starts on the sampled synchronized control-write dispatch, counts subsequent edges while the command is active, and latches the pre-stop count on the first sampled ready edge after the core accepted the command. Both dispatch and stop edges are excluded. Buffer byte transfers, GPIO strobes before dispatch, user idle gaps, counter reads and Raspberry Pi polling are excluded. TOTAL_CYCLES resets on dispatch of a new nonce; it accumulates the completed command counts. Board reset clears all counters. 32-bit counters wrap modulo 2^32.

The separate **core** interval starts on the edge where the core consumes load or AD-empty. As in the reference VHDL monitor, the acceptance and stop edges are excluded; CORE_LAST_LATENCY counts intermediate edges and CORE_LAST_ACTIVE counts only those with no core-ready flag asserted. CORE_TOTAL_ACTIVE sums the latter. The compact core has no internal waiting between acceptance and return-to-ready on legal commands, so these per-command core metrics coincide for this revision; a zero core-active count for nonce or AD-skip does not mean the command itself took no clock. Neither metric includes host delay. The status busy flag stays asserted until the monitor latches both sets of counters, including ready-to-ready transitions.

Expected counts from the reviewed FSM (predictions to verify, not measured results):

| Compact command | LAST_CYCLES | CORE_LAST_ACTIVE |
|---|---:|---:|
| Load nonce | 1 | 0 |
| Load key + p12 | 13 | 12 |
| Skip empty AD | 1 | 0 |
| Absorb AD + p8, including explicit padded last block | 9 | 8 |
| Process full PT + p8 | 9 | 8 |
| Last partial/empty PT + final p12 | 13 | 12 |

Phase grouping follows Akiva's Performance CSV: INIT includes nonce + key and, if AD is empty, the separate domain-separation/skip command. AD sums all AD commands; PT sums all plaintext commands, including finalization. The compact protocol explicitly sends an empty padded last block for aligned nonempty AD and aligned PT; Akiva's reference does this internally. Always group these into the same logical phase. With A associated-data bytes and P plaintext bytes:

- INIT = 14 + (1 if A=0 else 0)
- AD = 0 if A=0 else 9 × (floor(A/16) + 1)
- PT = 9 × floor(P/16) + 13
- TOTAL = INIT + AD + PT
- CORE_TOTAL_ACTIVE = 24 + (0 if A=0 else 8 × (floor(A/16)+1)) + 8 × floor(P/16)

The reference command counter starts at its wrapper's START_INIT/START_BLOCK state rather than at a raw GPIO edge. The compact counter starts at the corresponding synchronized dispatch; both exclude host transfer/idle, but command decomposition and control overhead differ. Compare **whole-message** counts and phase groups, not an individual command as if the protocols were identical. The reference also excludes its core acceptance edge using CORE_START/CORE_STOP, while its CORE_PROCESSING includes architectural control overhead. These are architecture-specific service metrics, not just a count of algorithmic rounds or a GPIO end-to-end latency. `host_time_ms` includes software transfer, polling and measurement reads and is not a controlled comparison of the encryption cores.

For actual board clock f, report FPGA processing time = TOTAL/f; payload throughput = 8P × f/TOTAL. Use 50 MHz or 100 MHz as actually clocked, **not** the static timing Fmax indicator. At P=0 throughput is zero. For area/power comparisons retain the uninstrumented Basic and official compact builds; report measurement-counter overhead separately. Do not infer measured energy or sign-off from cycle counts.

## 1. ModelSim / Questa — full regression

From the repository root in the Transcript:

```tcl
quit -sim
cd C:/FPGA_Projects/ASCON-FPGA-Implementations
do appendices/asic-implementations/simulation/encryption/run_asic_performance.do
```

The testbench reuses the exact existing 1,089 KAT vectors and sends identical signals to the baseline and measurement wrappers in lockstep. It checks canonical read equality, every CT/tag against the KAT, every command count against the independent FSM schedule, transaction totals, idle stability, reset and sequential transactions. TXT transcript and CSV (passed cases) are saved under `reports/performance/simulation/`. Required completion marker:

```text
FINAL SUMMARY: 1089 PASS, 0 FAIL, 1089 EXECUTED; 1089 KAT vectors selected
ALL 1089 ASIC PERFORMANCE KAT AND COUNTER CASES PASSED
```

The archived [ModelSim transcript](../reports/performance/simulation/asic_performance_20261227_151944.txt) and [CSV](../reports/performance/simulation/asic_performance_20261227_151944.csv) contain a successful full run (1,089/1,089 PASS, zero mismatches/protocol errors). If any future counter, KAT, or protocol assertion fails, stop before generating a bitstream.

## 2. Independent FPGA builds (only after the simulation passes)

Vivado Tcl Console, with no other project open:

```tcl
cd C:/FPGA_Projects/ASCON-FPGA-Implementations
source appendices/asic-implementations/scripts/build_basys3_performance.tcl
```

Quartus Command Prompt:

```bat
cd /d C:\FPGA_Projects\ASCON-FPGA-Implementations
quartus_sh -t appendices/asic-implementations/scripts/build_de10_lite_performance.tcl
```

Local projects/snapshots are independent of the uninstrumented projects. Build scripts verify input Git blob hashes and archive the reports and programming file under `reports/performance/encryption/<board>/<build-ID>/` and `bitstreams/performance/encryption/<board>/<build-ID>/`. Review timing, power/CDC warnings and hash before loading the programming file.

## 3. Raspberry Pi 5 — same wiring

Copy `software/encryption/ascon_asic_kat_performance.py` and the existing `verification/KAT/LWC_AEAD_KAT_128_128.txt` to the Pi directory. Use the matching new bitstream, confirm common GND and 3.3 V GPIO, never drive FPGA and Pi outputs against one another. Use the Pi's existing gpiozero/lgpio installation. Run the one-case check, 10 cases, then full suite. Select board explicitly; filenames below are examples.

```bash
python3 -u ascon_asic_kat_performance.py LWC_AEAD_KAT_128_128.txt --board basys3 --count 529 --output basys3_1.csv
python3 -u ascon_asic_kat_performance.py LWC_AEAD_KAT_128_128.txt --board basys3 --limit 10 --output basys3_10.csv
python3 -u ascon_asic_kat_performance.py LWC_AEAD_KAT_128_128.txt --board basys3 --all --output basys3_full.csv
```

For DE10-Lite replace `--board basys3` with `--board de10-lite` and use separate filenames. Default GPIO hold is 5 ms; shorter hold may be used only after a successful short check (minimum 1 ms). The script checks Performance ID/version before encrypting, validates all counters and CT/tag, writes CSV plus TXT automatically, flushes after each case and stops on failure. Existing report filenames cannot be overwritten. Optional `--bitstream-sha256 <64 hex digits>` records the operator-verified programming file identity. Save complete paired reports in `reports/performance/hardware/<board>/<build-ID>/` with build ID and actual programmer evidence.

The leading CSV columns match the reference Performance runner (`count, ad_bytes, pt_bytes, passed, init_cycles, ad_cycles, pt_cycles, total_cycles, latency_ns, throughput_mbps, host_time_ms, host_throughput_mbps`); the additional core-active columns and clock frequency make the metric explicit. The simulation CSV contains counts only, independent of device clock.

## Development checks

```bash
python -m unittest discover -s appendices/asic-implementations/software/tests -v
```

Four host-level tests pass, covering all 1,089 KAT length pairs on a mock bus, wrong-build and counter-error detection, and the board-clock conversion. The mock provides expected KAT CT/tag bytes and exercises command grouping and counter checks; it does not implement cryptography and cannot establish HDL or hardware correctness. The [Basys3 instrumented build and physical hardware archive](../reports/performance/hardware/basys3/20261228_151422/README.md) record 1,089/1,089 hardware KAT/counter PASS, every count matching RTL simulation, and independent verification of the archived bitstream hash. Exact actual programmed-file identity is not recorded for Basys3. The [DE10-Lite physical hardware archive](../reports/performance/hardware/de10-lite/20261229_163458/README.md) records 1,089/1,089 distinct KAT and counter cases eventually PASS across segmented runs/retries, with three CT mismatches followed by passing retries. Every recorded phase/total cycle count matches Basys3 and the RTL simulation. The [Quartus build reports](../reports/performance/encryption/de10-lite/20261229_163458/build_info.txt) and SOF are archived; SOF SHA-256 independently matches build metadata. Independent programmed-file readback is not claimed; functional KAT and counter coverage are complete. Do not describe this as a single uninterrupted zero-failure run.
