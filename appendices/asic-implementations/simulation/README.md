# Simulation

Full encryption testbench at [encryption/tb_asic_wrapper_full.sv](encryption/tb_asic_wrapper_full.sv). Written in SystemVerilog so it talks directly to the original Verilog wrapper without mixed-language translation. The structure mirrors the reference VHDL testbench: `wr`, `rd`, status polling, block send, and `run_case`.

- [kat_vectors_full.svh](encryption/kat_vectors_full.svh): all 1,089 explicit run_case calls, generated from the original KAT file and independently compared against the original VHDL testbench.
- [run_asic_full.do](encryption/run_asic_full.do): compiles the three original RTL files and the SV testbench, loads the DUT, runs all vectors, and saves a timestamped text transcript.
- The testbench uses 10 ns simulation clock period, matching the Basys 3 reference testbench. This is behavioral RTL simulation, not a physical frequency sign-off.
- Exact 16-byte aligned nonempty AD or PT is transmitted as non-last full blocks followed by an empty last block to exercise the candidate protocol. Empty AD is skipped using ad_empty; empty PT still sends a final empty block.
- Key/nonce are fixed across the existing 1,089 vectors and are exactly the same values as the reference.
- Ciphertext bytes and all 16 tag bytes are checked independently. No DUT internals are used as an expected-output oracle.
- Mismatches are counted per case and shown with expected/actual bytes. Bounded timeout recovery resets only after an incomplete transaction. Completed transactions run back-to-back without reset.
- A failed cryptographic test is not an exception that stops the full suite. Only a malformed test definition / unexpected Count is fatal. The final summary explicitly identifies success or failure.

Run from repo root:

```tcl
quit -sim
cd C:/FPGA_Projects/ASCON-FPGA-Implementations
do appendices/asic-implementations/simulation/encryption/run_asic_full.do
```

A timestamped transcript is saved to `reports/simulation/`. Expected success marker is `ALL 1089 ASIC WRAPPER KAT CASES PASSED`. A result with any FAIL is not a passing suite.

## Corrected candidate

[run_asic_nist_full.do](encryption/run_asic_nist_full.do) compiles only the separate NIST core in an isolated library and runs exactly the same bench and vectors. The original script remains available unchanged. For the corrected run from the repository root:

```tcl
do appendices/asic-implementations/simulation/encryption/run_asic_nist_full.do
```

The log is `reports/simulation/asic_wrapper_nist_full_YYYYMMDD_HHMMSS.txt`. See [correction and acceptance status](../docs/NIST_CORRECTION.md).
