# Appendix — ASIC Implementations on FPGA

Encryption-only cross-platform research with Shlomo Abrams. The folder follows the same layout as the existing FPGA branches. The original Verilog RTL is preserved unchanged; only new verification and organization files were added. No existing FPGA implementation branch is modified.

## Repository organization

| Path | Purpose |
|---|---|
| [rtl/common](rtl/common) | Shared Ascon round |
| [rtl/encryption](rtl/encryption) | Compact AEAD encryption FSM |
| [rtl/interfaces](rtl/interfaces) | Original Tiny Tapeout wrapper |
| [simulation/encryption](simulation/encryption) | Full wrapper testbench, 1,089 KAT calls, ModelSim/Questa DO script |
| [verification/KAT](verification/KAT) | Identical KAT dataset from the reference Basic branch |
| [constraints](constraints/README.md) | Board-specific constraint plans |
| [software](software/README.md) | Host software plan |
| [scripts](scripts/README.md) | Automation / reproducibility |
| [reports](reports/README.md) | Simulation and later implementation reports |
| [bitstreams](bitstreams/README.md) | Future board programming files |
| [docs](docs/README.md) | Source provenance, baseline, and comparison methodology |

The original planning folders (`sources/`, `fpga/`, `comparison/`) are retained as historical documentation; the table above points to the active organized layout. The previous source manifest predates the approved RTL import.

## First experiment: full KAT simulation

In ModelSim/Questa Transcript, unload any running simulation, enter the repository root, and execute:

```tcl
quit -sim
cd C:/FPGA_Projects/ASCON-FPGA-Implementations
do appendices/asic-implementations/simulation/encryption/run_asic_full.do
```

The testbench uses the original Tiny Tapeout byte-register interface, performs initialization, AD absorption, plaintext encryption and tag comparison for every vector, and prints a final PASS/FAIL summary. It continues after ciphertext/tag mismatches; on a protocol timeout it records a failure and resets only for recovery. The timestamped text transcript goes to `reports/simulation/`.

All 1,089 generated KAT cases were cross-checked byte-for-byte against the existing VHDL testbench and KAT file. The new HDL testbench has **not yet been compiled or simulated in ModelSim/Questa** in this workspace; the local simulator run is the next acceptance step. The original candidate RTL is not yet validated against the common KAT set.

## Research boundaries

The compact candidate is pinned to [Shlomo's repository commit 0fa79acec434b78a56298d4d4f81ecf5bc80b1f7](https://github.com/ShlomoAbrams/ascon/commit/0fa79acec434b78a56298d4d4f81ecf5bc80b1f7). Confirm it is the exact source used in both ASIC PDK runs before drawing final conclusions. Preserve the existing reference FPGA results and record any later corrections separately with source hashes.

See [source provenance](docs/SOURCE_PROVENANCE.md) and [comparative experiment](docs/comparison/README.md) for details.
