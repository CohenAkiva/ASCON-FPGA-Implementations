# Official compact ASIC RTL on Xilinx Basys3

**Status:** [official RTL KAT simulation](../../reports/simulation/asic_wrapper_shlomo_full_20261227_102249.txt) passed 1,089/1,089; [automated FPGA synthesis, implementation and bitstream archive](../../reports/encryption/basys3/README.md) completed. All 1,089 physical baseline KATs passed; see [hardware archive](../../reports/encryption/basys3/20261227_104533/hardware/README.md).

## Manual Vivado project

- Vivado 2024.1 (same as the archived Basic reference if available).
- RTL Project, device `xc7a35tcpg236-1`, e.g. `ASCON_ASIC_Encryption_Basys3_Manual`.
- Use a project directory outside the repository.
- Add exactly these four Verilog Design Sources (relative to the ASIC appendix):
  1. `rtl/common/ascon_round.v`
  2. `rtl/encryption/ascon_core.v`
  3. `rtl/interfaces/tt_um_ascon.v`
  4. `rtl/interfaces/wrapper_basys3.v`
- Select top `wrapper`.
- Add [basys3_encrypt.xdc](basys3_encrypt.xdc), the byte-identical copy of Basic XDC (Git blob `3c4e73c2e47d83988dae2d05a6672eecc91aa03b`).
- If an earlier manual project referenced the removed core, remove the old source references and add the four listed files. Do not mix revisions.
- Run Synthesis, review messages and hierarchical utilization, then Run Implementation after functional acceptance; review timing, DRC, methodology, CDC and power before bitstream generation.

## Automated Vivado build

After saving and closing the manual project, run [build_basys3_encrypt.tcl](../../scripts/build_basys3_encrypt.tcl) with the Tcl Console. It creates a fresh independent project, checks exact source hashes, generates the same report family as the Basic reference, and archives the bitstream and metadata under the same build ID. See [commands](../../scripts/README.md). It does not change the manual project, commit, push, or certify physical operation.

## Adapter, physical interface and constraints

The [thin adapter](../../rtl/interfaces/wrapper_basys3.v) keeps the Basic board pinout and native 100 MHz clock. BTNC active-high reset is inverted to Tiny Tapeout active-low rst_n. ADDRESS[5:0] maps to tag/bank/byte address; TO_WRITE maps to write strobe; TO_READ is unused (combinational read). No new sequential state or clock cycles. The official core and wrapper are unchanged.

As in Basic, the asynchronous GPIO interface is not fully timing constrained. Review bundled address/data stability, strobe synchronizer and reset release before hardware tests. Internal timing closure does not establish board-interface CDC safety. A matching host driver is required; the previous Basic Python protocol is not interchangeable.

## Archive checklist

- [x] Official-source KAT simulation pass with full transcript archived.
- [x] Synthesis and implementation, hierarchical utilization (wrapper and u_tt/u_ascon_core; round logic included in the core).
- [x] Timing summary and paths, DRC, CDC, methodology, check_timing, power and build info archived and reviewed (external I/O timing/CDC caveat remains).
- [x] Bitstream SHA-256 verified against archive metadata.
- [x] Hardware KAT log — 1,089/1,089 PASS.

Archive builds in `reports/encryption/basys3/<build_id>/` and bitstreams in `bitstreams/encryption/basys3/<build_id>/`. Compare with the archived Basic 100 MHz baseline. A common physical 50 MHz clock would need real clock generation and generated-clock constraints, not just a changed XDC period.
