# Compact ASIC RTL on Xilinx Basys 3

**Status:** planned; original RTL imported, functional acceptance pending; no new FPGA build or hardware results yet.

- Device: `xc7a35tcpg236-1`; Vivado 2024.1 reference flow.
- Board oscillator: 100 MHz. Existing reference pin mapping: [basys3_encrypt.xdc](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/blob/d49288115ff5f49844abe837b06cb3a687f7ba98/constraints/basys3_encrypt.xdc).
- Reset: Basys 3 center button active high; adapt to candidate `rst_n` active low.
- Existing board-facing port names can be retained in a thin adapter to reuse pin assignments: `CLK, RESET, ADDRESS[5:0], DATA_IN[7:0], DATA_OUT[7:0], TO_WRITE, TO_READ`. Candidate control mapping: `uio_in = {1'b0, TO_WRITE, ADDRESS[5:0]}`; the unused read strobe may be handled at the adapter boundary. Check reset release and CDC; do not blindly copy hierarchy-specific timing exceptions.
- Upstream proof-of-concept uses a 12.5 MHz divider, different control wiring, and LEDs. It is useful for reference but not a matched benchmark. Use separate benchmark builds; do not change existing reference builds.
- For a 50 MHz common-clock physical run, implement a correct clock generation/buffering solution and generated-clock constraint; changing XDC from 10 ns to 20 ns alone cannot change the board oscillator. Native 100 MHz can be a separate build if it meets timing.

## Planned archive layout

`rtl/` (board adapter), `constraints/`, `scripts/`, `simulation/`, `software/`, `reports/<build_id>/`, `bitstreams/<build_id>/`.

## Acceptance checklist

- [ ] Approved common source snapshot and shared KAT simulation pass.
- [ ] Synthesis, implementation, timing and DRC reviewed.
- [ ] Hierarchical utilization (core/round/wrapper), timing paths, power estimate, build info, tool and device recorded.
- [ ] Program the resulting bitstream and verify all KATs on hardware using the matching host protocol.
- [ ] Preserve SHA-256 of bitstream and complete raw logs.
