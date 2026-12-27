# Compact ASIC RTL on Altera DE10-Lite

**Status:** planned; official corrected RTL imported, its [full RTL KAT simulation](../../reports/simulation/asic_wrapper_shlomo_full_20261227_102249.txt) passed; no new FPGA build or hardware results yet.

- Device: `10M50DAF484C7G`; Quartus Prime 25.1std.0 Lite reference flow.
- Board oscillator: 50 MHz (20 ns). Existing board pin assignments: [de10_lite_encrypt.qsf](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/blob/46cf6f807110e810af06049d43c3e3ceb76c79d3/constraints/de10_lite_encrypt.qsf).
- Reset: KEY0 active low (`RESET_N`); connect through a thin adapter to candidate `rst_n`, with verified reset release behavior.
- Keep the existing local pin assignment where possible. Map `uio_in = {1'b0, TO_WRITE, ADDRESS[5:0]}`, `ui_in = DATA_IN`, and `uo_out = DATA_OUT` through the board adapter. Review the unused read strobe, I/O directions, and CDC constraints; existing `read_sync1` exception is not automatically applicable.
- Create a project-specific QSF and SDC, preserving the board pin locations and clock constraint. Do not overwrite the existing reference QSF/SDC. Use Verilog source directly; no VHDL translation is required.
- Use the same confirmed protocol and KAT driver as the Basys 3 port, with the already tested Raspberry Pi 5 GPIO backend and local pin assignment.

## Planned archive layout

`rtl/`, `constraints/`, `scripts/`, `simulation/`, `software/`, `reports/<build_id>/`, `bitstreams/<build_id>/`.

## Acceptance checklist

- [x] Common source snapshot and shared KAT simulation pass (full transcript archived).
- [ ] Full Quartus compilation, Fitter, Timing Analyzer and design warnings reviewed.
- [ ] Hierarchical resource counts, setup/hold, timing paths, power estimate, build info and device recorded.
- [ ] Program the SOF and verify all KATs on hardware.
- [ ] Preserve SHA-256 of SOF and complete raw logs.
