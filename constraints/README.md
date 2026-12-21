# FPGA Constraints — ASCON Extended Decryption (DE10-Lite)

**Scope:** This branch contains only the Extended Two-Pass decryption implementation and its shared dependencies. For encryption sources, simulation and Raspberry Pi tests, use [altera-basic](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/tree/46cf6f807110e810af06049d43c3e3ceb76c79d3). The prior Extended encryption artifacts remain accessible in the [historical Basys3 commit](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/tree/aa100275eaf79c1341068565ded2e8314ff31991) (where they were generated); no duplicate encryption configuration is maintained here.

## 1. Overview

The Quartus Settings File (QSF) contains device, pin, I/O and implementation assignments. The Synopsys Design Constraints (SDC) file defines the internal clock and initial timing exceptions. Together they replace the corresponding Xilinx XDC constraints for this port.

The decryption constraints reuse the Basic external interface and timing assumptions. The QSF/SDC assignment commands match Altera Basic (comments and formatting may differ). The Extended Quartus build completed successfully and all 26 fitted user-pin locations match the QSF. The pin assignments are not a certified wiring diagram.

## 2. Directory Structure

```text
constraints/
├── de10_lite_decrypt.qsf
├── de10_lite_decrypt.sdc
└── README.md
```

| File | Description |
|---|---|
| `de10_lite_decrypt.qsf` | Decryption device, pin, I/O and synchronizer settings (same assignments). |
| `de10_lite_decrypt.sdc` | Decryption clock and asynchronous-input timing exceptions (same constraints). |

The decryption build script sources the QSF template and adds its SDC and VHDL source files.

## 3. Target Hardware

| Parameter | Specification |
|---|---|
| Development board | Terasic DE10-Lite |
| Manufacturer / family | Altera MAX 10 |
| FPGA part | 10M50DAF484C7G |
| Target clock frequency | 50 MHz |
| Clock period | 20 ns |
| GPIO and CLK I/O standard | 3.3-V LVTTL |
| KEY0 reset I/O standard | 3.3 V SCHMITT TRIGGER |
| DATA_OUT drive strength assigned | 8 mA |
| External host | Raspberry Pi 5 |
| External interface | GPIO / JP1 (functionally tested) |

## 4. Clock Constraints

The clock assignment selects the onboard oscillator identified in the QSF as MAX10_CLK1_50:

```tcl
set_location_assignment PIN_P11 -to CLK
set_instance_assignment -name IO_STANDARD "3.3-V LVTTL" -to CLK
```

The SDC defines:

```tcl
create_clock -name CLK -period 20.000 [get_ports {CLK}]
derive_clock_uncertainty
```

| Parameter | Value |
|---|---|
| Clock name | CLK |
| Frequency | 50 MHz |
| Period | 20 ns |

The design uses its FPGA clock domain. The Raspberry Pi does not supply a clock. The target frequency is the constrained design requirement and must be assessed in the fitted timing netlist.

## 5. Reset Configuration

```tcl
set_location_assignment PIN_B8 -to RESET_N
set_instance_assignment -name IO_STANDARD "3.3 V SCHMITT TRIGGER" -to RESET_N
```

The DE10-Lite onboard pushbutton KEY0 is active-low (Terasic DE10-Lite User Manual, Table 3-3). Altera Basic uses `RESET_N` and an internal `RESET <= not RESET_N;` adapter. The Extended two-pass decryption wrapper now uses the same adapter. Pressing KEY0 asserts internal RESET; releasing KEY0 deasserts it. The original active-high core reset behavior is preserved. No reset wire from the Raspberry Pi or JP1 is required, and the former JP1 reset assignment (AA8) is superseded. The [Extended fitted pin report](../reports/decryption/20261221_151008/wrapper.pin) confirms RESET_N at B8 with 3.3 V Schmitt Trigger and CLK at P11.

Only the external reset polarity has been adapted here. No asynchronous-assertion/synchronous-deassertion reset synchronizer was added. Debouncing at the board does not synchronize release to CLK. Manual KEY0 reset operation was exercised during the successful Extended hardware tests. The timing report contains no recovery or removal paths to report; this is not proof of synchronized reset release or reset sign-off.

## 6. External Interface

| Signal | Width | Direction |
|---|---:|---|
| DATA_IN | 8 | Raspberry Pi → FPGA |
| DATA_OUT | 8 | FPGA → Raspberry Pi |
| ADDRESS | 6 | Raspberry Pi → FPGA |
| TO_READ | 1 | Raspberry Pi → FPGA |
| TO_WRITE | 1 | Raspberry Pi → FPGA |

The protocol uses 24 signals, excluding reset and ground. With the onboard KEY0 RESET_N and CLK inputs, the intended wrapper has 26 user I/O signals.

## 7. FPGA Pin Assignments

The following package-pin assignments are transcribed from the decryption QSF, reused from Basic. They describe the compiler configuration only. JP1 physical pin numbering, connector orientation, electrical compatibility and the actual reset operation require independent board-level verification before wiring. See [software](../software/README.md) for the inherited logical Raspberry Pi GPIO mapping.

### DATA_IN

| Signal | FPGA package pin | I/O standard |
|---|---|---|
| DATA_IN[0] | V10 | 3.3-V LVTTL |
| DATA_IN[1] | W10 | 3.3-V LVTTL |
| DATA_IN[2] | V9 | 3.3-V LVTTL |
| DATA_IN[3] | W9 | 3.3-V LVTTL |
| DATA_IN[4] | V8 | 3.3-V LVTTL |
| DATA_IN[5] | W8 | 3.3-V LVTTL |
| DATA_IN[6] | V7 | 3.3-V LVTTL |
| DATA_IN[7] | W7 | 3.3-V LVTTL |

### DATA_OUT

| Signal | FPGA package pin | I/O standard |
|---|---|---|
| DATA_OUT[0] | W6 | 3.3-V LVTTL |
| DATA_OUT[1] | V5 | 3.3-V LVTTL |
| DATA_OUT[2] | W5 | 3.3-V LVTTL |
| DATA_OUT[3] | AA15 | 3.3-V LVTTL |
| DATA_OUT[4] | AA14 | 3.3-V LVTTL |
| DATA_OUT[5] | W13 | 3.3-V LVTTL |
| DATA_OUT[6] | W12 | 3.3-V LVTTL |
| DATA_OUT[7] | AB13 | 3.3-V LVTTL |

### ADDRESS

| Signal | FPGA package pin | I/O standard |
|---|---|---|
| ADDRESS[0] | AB12 | 3.3-V LVTTL |
| ADDRESS[1] | Y11 | 3.3-V LVTTL |
| ADDRESS[2] | AB11 | 3.3-V LVTTL |
| ADDRESS[3] | W11 | 3.3-V LVTTL |
| ADDRESS[4] | AB10 | 3.3-V LVTTL |
| ADDRESS[5] | AA10 | 3.3-V LVTTL |

### Control and clock

| Signal | FPGA package pin | I/O standard |
|---|---|---|
| TO_WRITE | AA9 | 3.3-V LVTTL |
| TO_READ | Y8 | 3.3-V LVTTL |
| RESET_N (KEY0) | B8 | 3.3 V SCHMITT TRIGGER |
| CLK | P11 | 3.3-V LVTTL |

## 8. Electrical Configuration

The decryption QSF specifies 3.3-V LVTTL for the GPIO interface and clock, 3.3 V Schmitt Trigger for KEY0, 8 mA drive for DATA_OUT, and tri-stated unused inputs.

The Extended Fitter also reported warning 169177 concerning 18 pins and MAX 10 requirements for 3.3-/3.0-/2.5-V interfaces. This remains a hardware review item. Successful fitting is not evidence that direct Raspberry Pi wiring is electrically safe. Review Altera AN 447, the board circuit, I/O bank supplies, and voltage and current limits before connecting hardware.

## 9. Clock Domain Crossing and Synchronization

The GPIO strobes are asynchronous to the internal 50 MHz clock. The inherited decryption wrapper uses two-stage synchronizers (write_sync1/write_sync2 and read_sync1/read_sync2) followed by rising-edge detection. Quartus reports warning 10335 for the inherited Xilinx-specific ASYNC_REG attribute; the explicit Quartus assignments are retained. The decryption QSF applies the following Quartus assignment to each synchronizer register:

```tcl
set_instance_assignment -name SYNCHRONIZER_IDENTIFICATION "FORCED IF ASYNCHRONOUS" -to write_sync1
```

The same assignment is applied to write_sync2, read_sync1 and read_sync2.

The multi-bit ADDRESS and DATA_IN buses are not independently synchronized bit by bit. The bundled-data convention requires stable values around the synchronized strobes. The interface must be verified for data stability, readback timing, strobe widths and reset behavior. The presence of synchronizer assignments and a metastability report does not establish complete CDC safety.

## 10. Timing Constraint Scope

The SDC excludes only the two asynchronous strobe paths to their first-stage registers from ordinary timing analysis:

```tcl
set_false_path -from [get_ports {TO_WRITE}] -to [get_registers {write_sync1}]
set_false_path -from [get_ports {TO_READ}] -to [get_registers {read_sync1}]
```

The paths between first and second stages remain timed. No external input/output delay model or complete reset/interface constraint model is defined. Review unconstrained paths and the actual communication protocol; do not use arbitrary delays or broad false-path exceptions to silence reports.

## 11. Quartus Implementation Procedure

- Top-level entity: `wrapper`
- Wrapper source: `rtl/interfaces/wrapper_decrypt_two_pass_draft.vhd`
- Device: `10M50DAF484C7G`
- Constraints: `de10_lite_decrypt.qsf` and `de10_lite_decrypt.sdc`

The RESET_N adapter is implemented. Run the [automated build](../scripts/README.md). Encryption constraints are maintained in Altera Basic.

---

## 12. Timing and Implementation Verification

| Report | Purpose |
|---|---|
| `wrapper.map.rpt` | Synthesis and logic inference |
| `wrapper.fit.rpt`, `wrapper.pin` | Fitted resources, package assignments and implementation checks |
| `wrapper.sta.rpt`, `wrapper.sta.summary` | Multicorner setup, hold, pulse width and clock/Fmax checks |
| `impl_timing_paths.rpt` | Detailed limited setup path analysis |
| `impl_metastability.rpt` | Synchronizer identification and estimated settling / MTBF |
| `impl_cdc_write.rpt`, `impl_cdc_read.rpt` | Targeted first-to-second-stage setup path reports |
| `impl_check_timing.rpt` | Constraint coverage checks |
| `wrapper.pow.rpt` | Estimated power |

Accept internal timing only if the relevant constrained paths meet setup, hold and pulse-width requirements, and review timing coverage and CDC separately. Review every electrical warning and fitted pin assignment before hardware use.

## 13. Verification Status

Build [`20261221_151008`](../reports/decryption/20261221_151008) fitted successfully, with 26 user pins matching all QSF locations. The reported worst internal setup, hold and minimum pulse-width slacks are +7.170 ns, +0.148 ns and +9.325 ns; TNS is zero for all reported CLK checks. The worst reported Fmax is 77.94 MHz, above the 50 MHz target.

The targeted synchronizer first-to-second-stage setup paths have +18.669 ns write and +19.172 ns read slack (slow 85 C model). The metastability report identifies four user-specified **one-register** chains with RESET_N as the asynchronous source; its MTBF estimates must not be interpreted as a complete two-register strobe CDC or reset sign-off. The check_timing report lists missing input delays for 17 inputs and output delays for 8 outputs; the STA report lists 15 unconstrained input ports (the two strobe first-stage paths have false-path exceptions) and 8 unconstrained output ports. No recovery/removal paths are reported.

The physical GPIO protocol was exercised across all 4,290 applicable KAT tests at a 5 ms GPIO phase delay. Functional validation does not establish full external timing, CDC, electrical or reset-release sign-off. See [implementation reports and hardware results](../reports/README.md).

## 14. Related Documentation

- [Project Overview](../README.md)
- [RTL Architecture](../rtl/README.md)
- [Simulation and Functional Verification](../simulation/README.md)
- [Raspberry Pi Software](../software/README.md)
- [Implementation Reports](../reports/README.md)

### Manufacturer references for board-level reviews

- Terasic DE10-Lite User Manual and board schematic.
- Altera MAX 10 General Purpose I/O User Guide.
- Altera AN 447: Interfacing MAX 10 Devices with 3.3/3.0/2.5-V LVTTL/LVCMOS I/O Systems.
- Quartus Prime Standard Edition Timing Analyzer documentation.
