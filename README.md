# ASCON FPGA Implementations — Performance

> **Altera Performance port — automated and manual encryption/decryption builds completed; full hardware KAT regressions passed (operator-reported 2026-12-20).** This branch targets Terasic DE10-Lite / MAX 10 `10M50DAF484C7G`, 50 MHz, active-low KEY0 reset, Raspberry Pi 5 GPIO. It is derived from [performance (Basys3)](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/tree/performance). Both wrappers, board constraints, wrapper testbenches, Quartus scripts and Python utilities have been adapted. The operator reported passing the three selected adapted wrapper simulations (1,089 full encryption KATs, 24 encryption performance KATs, 8 decryption integration tests); independent transcripts have not been archived. See [simulation](simulation/README.md), [constraints](constraints/README.md), [Quartus build instructions](scripts/README.md) and [hardware test instructions](software/README.md).

## Current MAX 10 reference builds

| Metric | Encryption | Decryption |
|---|---:|---:|
| Build ID | `20261220_162028` | `20261220_162618` |
| Logic elements (post-fit) | 3,525 | 3,796 |
| Combinational functions | 2,864 | 3,137 |
| Registers | 2,521 | 2,540 |
| Fmax, slow 85°C (MHz) | 100.59 | 73.14 |
| Setup slack, slow 85°C (ns) | 10.059 | 6.328 |
| Hold slack, slow 85°C (ns) | 0.340 | 0.341 |
| Estimated total thermal power (mW) | 153.01 | 154.12 |

Both automated builds completed from clean working trees with Quartus Prime Lite 25.1std.0. All reported CLK setup/hold and minimum pulse width slacks are nonnegative across the three reported corners at 50 MHz. Fmax is an internal timing estimate, not a measured frequency; power estimates have low confidence. See [full report index and limitations](reports/README.md) and [reference SOFs and checksums](bitstreams/README.md). The manual Quartus exercises reproduced the archived reference resource, timing and power metrics for both configurations; no additional manual artifacts are archived in this branch. Hardware testing used the automatic reference images as reported by the operator.


## Current MAX 10 hardware verification

**2,211 / 2,211 full regression tests passed**, and 2,244 executions including smoke repetitions. Encryption covered all 1,089 KATs; decryption covered all 561 supported KAT vectors (ciphertext lengths 0–16 bytes) with one valid and one corrupted tag each. The latter released no plaintext. All 561 paired tests had equal total cycle counts, without establishing constant-time or side-channel resistance.

| Metric | Encryption | Valid-tag decryption | Invalid-tag decryption |
|---|---:|---:|---:|
| Full regression tests passed | 1,089 / 1,089 | 561 / 561 | 561 / 561 |
| Total input payload bytes | 17,424 | 4,488 | 4,488 |
| Total released/output payload bytes | 17,424 | 4,488 | 0 |
| Total wrapper cycles | 65,043 | 30,231 | 30,231 |
| Minimum cycles | 35 | 35 | 35 |
| Maximum cycles | 95 | 83 | 83 |
| Average cycles | 59.73 | 53.89 | 53.89 |
| Average FPGA latency (ns) | 1,194.55 | 1,077.75 | 1,077.75 |
| Aggregate input/payload throughput (Mbit/s) | 107.15 | 59.38 | 59.38 |
| Aggregate released/output payload throughput (Mbit/s) | 107.15 | 59.38 | 0.00 |
| Summed measured host transaction time (ms) | 2,193,544.863 | 1,179,542.344 | 1,179,484.126 |

All twelve original TXT/CSV reports are indexed in [reports/README.md](reports/README.md), with exact build provenance, offline evidence checks and nominal clock calculations. For hardware reproduction use the current [software guide](software/README.md) and [configuration images](bitstreams/README.md).

---

## Architecture and reproduction

The Performance design adds wrapper-level command-cycle instrumentation to Basic without changing the cryptographic algorithm. Core-level monitoring is available in simulation; the wrapper exposes the measured host-readable counters. For the inherited architectural explanation and historical 100 MHz comparison, refer to the [Basys3 Performance branch](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/tree/performance). This branch uses the native DE10-Lite 50 MHz clock only.

| Documentation | Purpose |
|---|---|
| [RTL](rtl/README.md) | Cryptographic datapath and measurement architecture |
| [Simulation](simulation/README.md) | Adapted testbenches and regression scope |
| [Constraints](constraints/README.md) | DE10-Lite assignments and timing |
| [Build scripts](scripts/README.md) | Reproducible Quartus flow |
| [Software](software/README.md) | Raspberry Pi KAT and measurement commands |
| [Reports](reports/README.md) | Complete archived implementation and hardware evidence |
| [Bitstreams](bitstreams/README.md) | Archived reference SOFs |

**Conclusion:** both Performance FPGA configurations passed their full applicable physical KAT campaigns at 50 MHz. Hardware cycle and host-time measurements are complete. The 561 equal-cycle TAG pairs demonstrate equality for the tested cases, not proof of constant-time or side-channel resistance. Power and Fmax remain tool-derived estimates; full electrical/timing/CDC certification is outside this experimental scope.
