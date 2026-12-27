# Appendix — ASIC Implementations on FPGA

Encryption-only cross-platform research with Shlomo Abrams. The folder follows the same layout as the existing FPGA branches. The original Verilog RTL is preserved unchanged, alongside a separate NIST-corrected encryption core. No existing FPGA implementation branch is modified.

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

## Original experiment: full KAT simulation

In ModelSim/Questa Transcript, unload any running simulation, enter the repository root, and execute:

```tcl
quit -sim
cd C:/FPGA_Projects/ASCON-FPGA-Implementations
do appendices/asic-implementations/simulation/encryption/run_asic_full.do
```

The testbench uses the original Tiny Tapeout byte-register interface, performs initialization, AD absorption, plaintext encryption and tag comparison for every vector, and prints a final PASS/FAIL summary. It continues after ciphertext/tag mismatches; on a protocol timeout it records a failure and resets only for recovery. The timestamped text transcript goes to `reports/simulation/`.

All 1,089 generated KAT cases were cross-checked byte-for-byte against the existing VHDL testbench and KAT file. The original candidate completed its local ModelSim simulation with 0 PASS, 1,089 FAIL, 1,056 ciphertext mismatches, 1,089 tag mismatches and zero protocol failures (user-reported). The first observed tag exactly matched the equation-model prediction.

## Corrected candidate — full KAT simulation passed

The separate [NIST-corrected encryption core](rtl/encryption/nist/ascon_encryption.v) corrects byte conversion, padding and domain separation. The original wrapper and round are shared, and the same full KAT testbench is used. Compile one variant only (same module name).

```tcl
quit -sim
cd C:/FPGA_Projects/ASCON-FPGA-Implementations
do appendices/asic-implementations/simulation/encryption/run_asic_nist_full.do
```

An independent equation model matched all 1,089 vectors, and Akiva's subsequent local ModelSim run reported **1,089 PASS, 0 FAIL**, with zero ciphertext/tag mismatches, protocol failures and reset recoveries. The corrected full transcript is still to be archived. The original failure transcript is [available here](reports/simulation/asic_wrapper_full_20261227_090709.txt). See [diagnosis and minimal corrections](docs/NIST_CORRECTION.md).

## Xilinx Basys3 native-clock build

The [manual Vivado instructions and constraints](constraints/basys3/README.md) are ready. Use the corrected core, shared round, original Tiny Tapeout wrapper, and new thin Basys3 adapter. Target the same Artix-7 device and 100 MHz as the Basic reference, then collect core and complete-design results separately. FPGA build and hardware validation are pending.

## Research boundaries

The compact candidate is pinned to [Shlomo's repository commit 0fa79acec434b78a56298d4d4f81ecf5bc80b1f7](https://github.com/ShlomoAbrams/ascon/commit/0fa79acec434b78a56298d4d4f81ecf5bc80b1f7). Confirm it is the exact source used in both ASIC PDK runs before drawing final conclusions. Preserve the existing reference FPGA results and record any later corrections separately with source hashes.

See [source provenance](docs/SOURCE_PROVENANCE.md) and [comparative experiment](docs/comparison/README.md) for details.
