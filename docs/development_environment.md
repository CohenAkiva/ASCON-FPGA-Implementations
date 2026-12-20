# Development Environment and Reproducibility — Altera Performance

Current branch: `altera-performance`. Historical Basys3-specific environment, commands and Xilinx results are preserved in the [performance branch](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/tree/performance/docs/development_environment.md).

## Verified environment

| Item | Configuration |
|---|---|
| FPGA development board | Terasic DE10-Lite |
| FPGA | Altera MAX 10 `10M50DAF484C7G` |
| Design top / revision | `wrapper` |
| FPGA implementation tool | Quartus Prime Lite 25.1std.0 Build 1129 |
| FPGA clock | Onboard 50 MHz, 20 ns |
| Reset | Onboard active-low KEY0 (`RESET_N`) |
| Simulation | ModelSim, selected wrapper simulations rerun; 10 ns testbench clock; archived transcripts unavailable |
| External verification host | Raspberry Pi 5 |
| Reported OS/kernel | Linux 6.18.50+rpt-rpi-2712-aarch64 |
| Python | 3.13.5 (decryption report) |
| GPIO | gpiozero, LGPIOFactory / lgpio, common GND and 3.3 V logic |
| GPIO hold time (reported in decryption reports) | 5.0 ms |

Use [constraints](../constraints/README.md) and [software wiring and GPIO instructions](../software/README.md). Do not connect the boards' power rails together. Ensure correct pin directions, logic levels, clock and reset before hardware testing.

## Reproducibility workflow

1. Check out the correct branch and commit, confirm the working tree is clean, and use the matching wrapper and core for separate encryption/decryption projects. Both wrappers define `wrapper`; do not compile both into a single project or simulation library.
2. Follow the [simulation guide](../simulation/README.md) for RTL checks.
3. Follow [Quartus automation](../scripts/README.md). Archive the generated reports and matching SOF under their common timestamp. The reference builds are encryption `20261220_162028` and decryption `20261220_162618`, with exact source commits recorded in their build metadata.
4. Review Fitter, timing at all reported corners, unconstrained paths, CDC and I/O warnings, as well as estimated power confidence.
5. Use the matching [SOF](../bitstreams/README.md) for the target operation. Record its identity, run the Python tests per [software instructions](../software/README.md), and retain the original TXT and CSV reports.
6. Distinguish FPGA wrapper-cycle processing time calculated at 50 MHz from elapsed host execution time, and Fmax estimates from an actual frequency sweep.

## Baseline status

Both automatic and manual Quartus builds succeeded with matching resource, internal timing and estimated power metrics. The 2,211 supported full hardware tests passed, plus 33 repeated smoke executions. See [full results and provenance](../reports/README.md).

The four submitted input files (three Python scripts and reference KAT) match the corresponding Git blobs. The decryption reports record the nominal clock and host configuration. The recorded Raspberry Pi wall-clock date (2026-10-06) differs from the December build/run chronology; original logs are preserved unchanged. Exact OS release, installed GPIO library package versions, independent programmer readback, fresh simulation transcripts, and complete electrical/CDC sign-off have not been captured. Fmax and power are tool estimates, not physical measurements. No claim of constant-time or side-channel certification follows from the observed equal cycle counts.
