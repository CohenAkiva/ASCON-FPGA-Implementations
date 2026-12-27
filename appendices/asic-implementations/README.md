# Appendix — ASIC Implementations on FPGA

Cross-platform encryption-only study for the joint research with Shlomo Abrams. This appendix is isolated from the completed FPGA implementation branches. It is a research workspace, not a released or verified new FPGA design.

## Scope

- Reference architecture (Akiva Cohen): existing VHDL Basic encryption on Basys 3 and DE10-Lite; Performance branch used for cycle measurement.
- Compact architecture (Shlomo Abrams): Verilog RTL from [upstream repository](https://github.com/ShlomoAbrams/ascon/tree/0fa79acec434b78a56298d4d4f81ecf5bc80b1f7); two reported ASIC process targets (SkyWater 130 nm and GF180 180 nm), not two confirmed distinct RTL architectures.
- Port the same agreed, standards-validated compact RTL once to each FPGA. If Shlomo identifies a genuinely different ASIC RTL variant, evaluate it as a separate architecture rather than assuming all PDKs use it.
- Encryption only. Do not reuse decryption or extended-decryption results as encryption results.

## Structure

| Directory | Purpose |
|---|---|
| [sources](sources/README.md) | Source revision, file manifest, protocol and interoperability acceptance gate |
| [fpga/basys3](fpga/basys3/README.md) | Vivado board adapter, constraints, scripts, and build / verification plan |
| [fpga/de10-lite](fpga/de10-lite/README.md) | Quartus board adapter, constraints, scripts, and build / verification plan |
| [comparison](comparison/README.md) | Baseline data, metric definitions, paired experiment methodology, and result tables |

## Work order

1. Agree on the golden RTL commit, licensing/permission for vendoring source, matching Ascon-AEAD128 standard, and exact control/byte protocol.
2. Simulate the core and wrapper against the same official KAT set used by the reference project. Resolve any discrepancies before claiming compliance.
3. Preserve the compact RTL; make only minimal board-specific adapters and reviewed constraints. Validate the host protocol separately.
4. Run Vivado and Quartus at a documented common target clock for post-route comparison; additionally record native-clock configurations. Do not equate a clock constraint with changing the physical oscillator.
5. Run identical hardware KATs, capture build provenance and raw post-route reports, and compare equal measurement boundaries.
6. Publish paired area, timing, cycles, throughput, and qualified power/energy results. Keep failed and preliminary runs identified as such.

Existing FPGA results are archived on their original branches; this appendix neither replaces them nor implies that new builds have been performed.
