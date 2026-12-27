# Compact ASIC RTL on Altera DE10-Lite

**Status:** manual build inputs prepared; [full official RTL KAT simulation](../../reports/simulation/asic_wrapper_shlomo_full_20261227_102249.txt) passed. Quartus implementation and physical verification pending.

## Manual Quartus project

- Quartus Prime 25.1std.0 Lite, MAX 10, device `10M50DAF484C7G`.
- Project name: `ASCON_ASIC_Encryption_DE10_Lite_Manual`; revision may retain that project name. Top-level entity: `wrapper`.
- Use a project directory outside the Git repository.
- Add exactly these four Verilog files (relative to the appendix):
  1. `rtl/common/ascon_round.v`
  2. `rtl/encryption/ascon_core.v`
  3. `rtl/interfaces/tt_um_ascon.v`
  4. `rtl/interfaces/wrapper_de10_lite.v`
- Add [de10_lite_encrypt.sdc](de10_lite_encrypt.sdc) as a Timing Analyzer SDC file.
- Check Analysis & Elaboration, then import [de10_lite_encrypt.qsf](de10_lite_encrypt.qsf) via Assignments > Import Assignments. The QSF contains no project-relative RTL file assignments.
- Verify device, clock and pin assignments; run full compilation and Power Analyzer. Archive the automated build separately after the manual flow has been learned and verified.

## Board adaptation

- The three official Verilog source files are unchanged; [wrapper_de10_lite.v](../../rtl/interfaces/wrapper_de10_lite.v) is a separate thin adapter. Do not add wrapper_basys3.v to the same project (both define module wrapper).
- KEY0 is active low and maps directly to `rst_n` without inversion. Native 50 MHz oscillator, 20 ns SDC period.
- Same physical pin assignments, I/O standards, output drive strength and unused-pin policy as the [validated altera-basic QSF](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/blob/46cf6f807110e810af06049d43c3e3ceb76c79d3/constraints/de10_lite_encrypt.qsf).
- `uio_in = {1'b0, TO_WRITE, ADDRESS[5:0]}`; reads are combinational, so `TO_READ` is retained for pin compatibility but unused. Host register protocol differs from Basic.
- The write synchronizer is inside `tt_um_ascon:u_tt`, with registers `w_sync1` and `w_sync2`. The SDC excludes the asynchronous TO_WRITE path only to the first stage if exactly one register matches. Verify the names and effective exception in the fitted design. No obsolete read synchronizer constraints. The external asynchronous address/data stability, read timing and reset release remain outside full timing sign-off; do not treat internal timing closure as CDC or physical validation.

## Acceptance checklist

- [x] Common official source and complete RTL KAT transcript.
- [x] Board adapter and QSF/SDC prepared; not yet Quartus-tested.
- [ ] Full Quartus compilation, Fitter, Timing Analyzer and design warnings reviewed.
- [ ] Hierarchical resource counts, setup/hold, timing paths, power estimate, build info and device recorded.
- [ ] Preserve SOF and hash plus raw automated-build reports in `bitstreams/encryption/de10-lite/<build_id>/` and `reports/encryption/de10-lite/<build_id>/`.
- [ ] Prepare matching host driver and run physical KATs.
