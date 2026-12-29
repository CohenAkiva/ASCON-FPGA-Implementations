# ASIC-origin ASCON implementation on FPGA

Independent encryption-only research with Shlomo Abrams. This branch preserves the official compact RTL, the Basic and Performance FPGA implementations on Basys3 and DE10-Lite, and their verification and measurement results.

**[Open the complete ASIC implementation appendix](appendices/asic-implementations/README.md)**

| Section | Contents |
|---|---|
| [RTL](appendices/asic-implementations/rtl) | Official corrected ASIC-origin source and FPGA interfaces |
| [Simulation](appendices/asic-implementations/simulation) | KAT and cycle-counter verification |
| [Constraints](appendices/asic-implementations/constraints) | Board-specific constraints |
| [Build scripts](appendices/asic-implementations/scripts/README.md) | Automated builds |
| [Software](appendices/asic-implementations/software/README.md) | Raspberry Pi test runners |
| [Reports](appendices/asic-implementations/reports/README.md) | Simulation, synthesis, timing, power and hardware tests |
| [Bitstreams](appendices/asic-implementations/bitstreams/README.md) | Archived FPGA programming files |
| [Technical documentation](appendices/asic-implementations/docs/README.md) | Source provenance, measurement methodology and comparison |

The existing `appendices/asic-implementations/` path is intentionally retained so that all build scripts, archived results and relative paths remain valid. The original reference FPGA implementations and project-wide documentation are available from the [main branch](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/tree/main).
