# Simulation

Run the single [run_asic_full.do](encryption/run_asic_full.do) in ModelSim/Questa from the repository root (or from this appendix with the relative script path).

```tcl
quit -sim
cd C:/FPGA_Projects/ASCON-FPGA-Implementations
do appendices/asic-implementations/simulation/encryption/run_asic_full.do
```

The runner compiles the official round, `ascon_core.v`, official Tiny Tapeout wrapper and [tb_asic_wrapper_full.sv](encryption/tb_asic_wrapper_full.sv) in an isolated work library. The testbench and [1,089 vector calls](encryption/kat_vectors_full.svh) are unchanged from the verified previous bench; the external host address sequence is preserved.

The 10 ns clock is a behavioral simulation setting. All CT and tag bytes are checked, mismatches are reported, bounded polling continues with reset recovery on timeout, and every case is attempted. Exact aligned full blocks are followed by an empty final pad block. The log is `reports/simulation/asic_wrapper_shlomo_full_YYYYMMDD_HHMMSS.txt`. Expected marker: `ALL 1089 ASIC WRAPPER KAT CASES PASSED`, with zero errors. The [archived official-source transcript](../reports/simulation/asic_wrapper_shlomo_full_20261227_102249.txt) records 1,089 PASS, zero FAIL, zero mismatches/protocol failures/recoveries. This verifies RTL behavior for the tested vectors, not physical FPGA operation.

## Performance full KAT and cycle check

Run [run_asic_performance.do](encryption/run_asic_performance.do) separately. It checks all 1,089 KATs, baseline/measurement lockstep, individual and cumulative cycle counts, idle exclusion and reset; reports go to `reports/performance/simulation/`. See [instructions](../docs/ASIC_PERFORMANCE.md). HDL execution completed: [1,089/1,089 KAT and counter cases passed](../reports/performance/simulation/asic_performance_20261227_151944.txt).
