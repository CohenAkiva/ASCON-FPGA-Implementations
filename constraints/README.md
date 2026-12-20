# DE10-Lite FPGA Constraints — Performance

This branch targets the Terasic DE10-Lite board (MAX 10, `10M50DAF484C7G`). Its board-level constraints are reused from [Altera Basic](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/tree/altera-basic/constraints); only variant labels in comments have been updated.

| Configuration | Quartus assignments | Timing constraints |
|---|---|---|
| Performance encryption | `de10_lite_encrypt.qsf` | `de10_lite_encrypt.sdc` |
| Performance decryption | `de10_lite_decrypt.qsf` | `de10_lite_decrypt.sdc` |

- Onboard 50 MHz clock (20 ns), `CLK` on P11.
- Onboard active-low KEY0, `RESET_N` on B8.
- Same six-bit address bus, eight-bit input and output buses, and two control strobes as Altera Basic.
- 3.3-V LVTTL GPIO, with Schmitt-trigger standard for KEY0 as in the Basic templates.
- Two-stage strobe synchronization assignments and initial timing exceptions inherited from Altera Basic.

**Status:** staged, not yet applied to a compiled Performance design. Both Performance wrappers now expose `RESET_N` and invert it to the unchanged active-high internal `RESET` used by the datapath, state machines, and performance monitor. Source review is complete; functional simulation and Quartus compilation of this change remain pending. Re-run fitting, timing and CDC checks and review I/O requirements (including AN 447) for the actual Performance netlists before loading hardware. These templates alone do not establish timing closure or full electrical sign-off.

The original Xilinx constraints remain on [performance](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/tree/performance/constraints).
