# Comparative experiment

## Existing reference results (encryption)

[baseline.csv](baseline.csv) contains archived Basic and Performance encryption data for both FPGA families. Basic is the uninstrumented resource baseline; Performance provides cycle measurements and includes instrumentation overhead. The official corrected compact RTL snapshot is now the only active candidate. Its equation-level model and [archived official-source RTL simulation](../../reports/simulation/asic_wrapper_shlomo_full_20261227_102249.txt) passed the full 1,089-vector KAT suite. The [Basys3 build](../../reports/encryption/basys3/README.md) and [DE10-Lite build](../../reports/encryption/de10-lite/README.md) are archived; Both compact FPGA baseline physical KAT suites passed 1,089/1,089, with actual CT/tag bytes independently verified on each. Exact programmed-file hashes remain unrecorded for the baseline. Measurement-only physical cycle results are also available for [Basys3](../../reports/performance/hardware/basys3/20261228_151422/README.md) and [DE10-Lite](../../reports/performance/hardware/de10-lite/20261229_163458/README.md): all 1,089 distinct KAT/counter cases passed, DE10-Lite across retries with three initial CT failures retained, and reported counts exactly agree across the two boards and RTL simulation. See [completed FPGA results](PRELIMINARY_FPGA_RESULTS.md).

The reference core files `ASCON_TOP_LEVEL.vhd`, `ASCON_PERMUTATION.vhd`, and `ASCON_ROUND.vhd` have identical Git blob IDs within each corresponding Xilinx/Altera variant as inspected in the repository. The board wrapper differs for reset polarity.

## Paired experiment and architecture

Compare two architectural designs (reference and compact) within each platform. A full cross-platform study has four technology columns (Artix-7, MAX 10, Sky130 and GF180); two designs in every technology would yield eight architecture/platform combinations. All eight architecture/platform combinations have implementation results. Both FPGA platforms have complete physical KAT and cycle-counter coverage; corrected compact RTL is matched across the FPGA and both ASIC PDKs. ASIC full common KAT and timing closure are not complete.

Both current encryption designs use a full combinational round per cycle, iterated for p12/p8. The reference separates the permutation controller and state handoff; the candidate integrates the round counter and a single working state inside the AEAD FSM. It also shares one 128-bit wrapper buffer rather than separate input/output slots. Compare architecture and interface costs separately; use resource hierarchy and a consistent registered benchmark boundary if necessary.

## Metrics and controls

| Metric | Protocol |
|---|---|
| Functional correctness | Same algorithm revision, same 1,089 KATs, full CT and tag equality; record verification scope |
| FPGA resources | Post-route combinational LUTs/functions, LEs (MAX 10), FFs, RAM/DSP, hierarchy; LUT6 and LE/LUT4 are not equivalent area units |
| ASIC area | Post-layout standard-cell area (um^2), die area separately, GE normalized to NAND2 in its own library; report PDK/corner |
| Timing | Same target for paired reference/compact builds on each FPGA; common 50 MHz FPGA benchmark, 25 MHz cross-platform common clock if feasible; native and maximum-frequency runs separately; report actual constraints, setup/hold, critical paths, logic versus route, and method for estimated Fmax |
| Cycle latency | Use same transaction boundaries and inputs: first accepted initialization input to final tag valid; report active computation cycles excluding host wait separately from load/host overhead. Both designs use different protocols; do not directly compare existing counter totals without matching definitions |
| Throughput | Payload bits / measured or calculated interval (cycles / actual clock); report lengths and AD, both short-message overhead and multi-block behavior |
| Power | Same clock, activity vectors, reset/idle assumptions, voltage and temperature as applicable; distinguish estimate from measurement and static/dynamic/I/O. No energy ranking from low-confidence mismatched estimates |
| Efficiency | Throughput per native resource within a technology; area and energy/bit for ASIC as available. Do not convert FPGA LUTs directly to ASIC GE |
| Reproducibility | Source commit and dirty state, exact part/PDK, tool, settings, constraints, build ID, SHA-256 artifacts, raw reports and KAT logs |

Analyze the reference and compact architecture first **within each FPGA**. Separate core-only (hierarchical or appropriate out-of-context methodology) from complete host-connected design; do not attempt to bind hundreds of core-only signals to physical pins. If using a common adapter or instrumentation, include it consistently or report it separately.

Historical example: Basic Xilinx has 1,899 LUTs and 2,425 FFs; MAX 10 has 3,369 LEs, 2,709 combinational functions and 2,425 registers. In MAX 10 the 3,369 LEs include 944 combinational-only, 660 register-only and 1,765 combined LEs. These counts are not directly equivalent to Xilinx LUTs. The archived target clocks differ (100 vs 50 MHz), so they do not establish a pure technology advantage.

## New results

Record each complete run in the appropriate platform's report directory under `reports/encryption/`, then add its metrics to a comparison table with the same definitions and link the raw reports. A preliminary run that does not pass the common KAT gate may be retained as diagnostic evidence but not used as a compliant final benchmark.

## Combined FPGA/ASIC comparison

See the [cross-technology comparison](CROSS_TECHNOLOGY_COMPARISON.md) for occupied slices, MAX 10 LEs, GF180 standard-cell area and Sky130 non-filler cell area with timing and power indicators. The [GF180 metric CSVs](../../reports/asic/gf180/README.md) and [Sky130 log evidence](../../reports/asic/sky130/README.md) retain run/source provenance. The corrected compact source matches the FPGA RTL; all four paired ASIC layouts have worst-corner setup violations. The area observations are established for the evaluated runs; ASIC timing sign-off and full common KAT remain separate tasks.
