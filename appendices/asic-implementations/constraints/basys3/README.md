# Compact ASIC RTL on Xilinx Basys 3

**Status:** corrected encryption candidate passed the 1,089-vector behavioral KAT suite; Basys3 build inputs are prepared. FPGA synthesis, implementation and hardware validation are pending.

## Manual Vivado project (matched native-clock baseline)

- Vivado 2024.1 (same version as the archived Basic reference if available).
- RTL Project, device `xc7a35tcpg236-1`, project name e.g. `ASCON_ASIC_Encryption_Basys3_Manual`.
- Use a project directory outside the Git repository, e.g. `C:/FPGA_Projects/Xilinx_Projects/ASCON_ASIC_Encryption_Basys3_Manual`.
- Add exactly these four Verilog design sources (relative to the ASIC appendix):
  1. `rtl/common/ascon_round.v`
  2. `rtl/encryption/nist/ascon_encryption.v`
  3. `rtl/interfaces/tt_um_ascon.v`
  4. `rtl/interfaces/wrapper_basys3.v`
- Select top `wrapper` (not `tt_um_ascon` or `encryption`).
- Add the XDC [basys3_encrypt.xdc](basys3_encrypt.xdc). It is copied byte-for-byte from the Basic reference, blob `3c4e73c2e47d83988dae2d05a6672eecc91aa03b`.
- Do **not** add the original uncorrected encryption file, old VHDL sources, upstream proof-of-concept clock divider, or KAT simulation files as synthesis sources.
- Run Synthesis first, review messages and hierarchical utilization, then Run Implementation. Review post-route timing, DRC, methodology, CDC, hierarchical utilization and estimated power before generating a bitstream.

## Adapter and constraints

The [thin adapter](../../rtl/interfaces/wrapper_basys3.v) preserves the Basic board port interface and pin locations. CLK is wired directly to the 100 MHz on-board oscillator; the 10 ns XDC is unchanged. The active-high center button reset is inverted to active-low rst_n. ADDRESS[5:0] maps to tag/bank/byte address; TO_WRITE maps to the write strobe; TO_READ remains an unused input because the original wrapper has combinational reads. No registers, new FSM, clock divider or extra cycle are introduced by the adapter. Unused ports may be optimized; record actual I/O utilization. The original corrected core and Tiny Tapeout wrapper are not modified.

The constraints deliberately retain the reference clock and pin assignment only; as in Basic, asynchronous Raspberry Pi I/O is not fully timing constrained. Review bundled data/address stability, the original write synchronizer and asynchronous reset release before physical tests. Do not interpret internal timing closure as CDC or board-interface sign-off. No hardware programming or use of the previous Basic Python protocol is authorized by synthesis success; a matching host driver is still required.

A physical common 50 MHz benchmark would require appropriate clock generation and generated-clock constraints on Basys3; merely changing the XDC period would not change the oscillator. Start with the native 100 MHz matched reference comparison.

## Report checklist

- [x] Common KAT simulation pass for corrected core and original wrapper (pre-adapter).
- [ ] Synthesis and implementation of the new board adapter.
- [ ] Hierarchical utilization: wrapper, u_tt/u_encryption including u_ascon_round, and round.
- [ ] Post-route utilization, timing summary and critical paths, DRC, CDC, methodology, check_timing, power estimate and build info.
- [ ] Archived bitstream SHA-256 and hardware KAT transcript after adapting the host protocol.

Store completed builds in `reports/encryption/basys3/<build_id>/` and `bitstreams/encryption/basys3/<build_id>/` within the appendix. Compare against the archived 100 MHz Basic Basys3 result, not against a different target-clock run.
