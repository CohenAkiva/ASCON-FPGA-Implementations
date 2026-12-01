# Basys3 FPGA Constraints — Extended Decryption

## 1. Overview

This directory contains the Xilinx Design Constraints (XDC) files for the ASCON-AEAD128 Extended Decryption implementation targeting the Digilent Basys3 FPGA development board.

The Extended Decryption variant introduces a Two-Pass authenticated-decryption mechanism while preserving the physical interface of the Basic reference architecture.

No additional FPGA pins, external communication signals, or clock resources are required by the Two-Pass mechanism.

---

## 2. Directory Structure

```text
constraints/
├── README.md
├── basys3_encrypt.xdc
└── basys3_decrypt.xdc
```

| File | Intended configuration |
|---|---|
| `basys3_encrypt.xdc` | Encryption wrapper |
| `basys3_decrypt.xdc` | Extended Decryption wrapper |

Both XDC files are byte-for-byte identical.

They are also identical to the corresponding constraint files in the Basic and Performance implementations.

Separate files are retained to support independent and reproducible FPGA builds.

---

## 3. Target Hardware

| Parameter | Configuration |
|---|---|
| Development board | Digilent Basys3 |
| FPGA manufacturer | Xilinx |
| FPGA family | Artix-7 |
| FPGA part | `xc7a35tcpg236-1` |
| Target clock frequency | 100 MHz |
| Clock period | 10 ns |
| I/O standard | LVCMOS33 |
| Configuration voltage | 3.3 V |
| External controller | Raspberry Pi 5 |
| External interface | GPIO / PMOD |
| Top-level entity | `wrapper` |

---

## 4. Clock Constraint

The FPGA system clock is provided by the Basys3 onboard oscillator.

```tcl
create_clock -name CLK -period 10 -waveform {0 5} [get_ports CLK]

set_property -dict { PACKAGE_PIN W5 IOSTANDARD LVCMOS33 } [get_ports { CLK }]
```

| Clock parameter | Value |
|---|---|
| Clock name | CLK |
| FPGA package pin | W5 |
| Nominal frequency | 100 MHz |
| Period | 10 ns |
| Rising edge | 0 ns |
| Falling edge | 5 ns |
| Duty cycle | 50% |

The Raspberry Pi does not provide the FPGA system clock.

The clock constraint defines the target timing requirement rather than a measured maximum operating frequency.

Successful operation at 100 MHz must be established through implementation timing analysis and subsequent hardware verification.

---

## 5. Reset Configuration

The RESET input is connected to the Basys3 center pushbutton.

```tcl
set_property -dict { PACKAGE_PIN U18 IOSTANDARD LVCMOS33 } [get_ports { RESET }]
```

| Parameter | Value |
|---|---|
| Signal | RESET |
| FPGA package pin | U18 |
| Physical source | Center pushbutton |
| Active level | High |

No external reset GPIO connection from the Raspberry Pi is required.

Reset polarity and internal reset behavior are defined by the RTL.

---

## 6. External Communication Interface

The Raspberry Pi communicates with the FPGA through three PMOD connectors.

| PMOD | Function | Signals | Direction |
|---|---|---:|---|
| JA | Input data bus | 8 | Raspberry Pi to FPGA |
| JB | Output data bus | 8 | FPGA to Raspberry Pi |
| JC | Address and control | 8 | Raspberry Pi to FPGA |

The interface requires 24 external communication signals and a common ground.

| Signal | Width | Direction relative to FPGA |
|---|---:|---|
| DATA_IN | 8 | Input |
| DATA_OUT | 8 | Output |
| ADDRESS | 6 | Input |
| TO_READ | 1 | Input |
| TO_WRITE | 1 | Input |

---

## 7. Physical Pin Assignments

The following tables preserve the reference pin mapping used by the Basic and Performance implementations.

### PMOD JA — Input Data Bus

Direction: Raspberry Pi to FPGA.

| FPGA signal | PMOD pin | FPGA package pin | Raspberry Pi BCM | Pi physical pin |
|---|---|---|---:|---:|
| DATA_IN[0] | JA1 | J1 | 5 | 29 |
| DATA_IN[1] | JA2 | L2 | 6 | 31 |
| DATA_IN[2] | JA3 | J2 | 13 | 33 |
| DATA_IN[3] | JA4 | G2 | 19 | 35 |
| DATA_IN[4] | JA7 | H1 | 26 | 37 |
| DATA_IN[5] | JA8 | K2 | 12 | 32 |
| DATA_IN[6] | JA9 | H2 | 16 | 36 |
| DATA_IN[7] | JA10 | G3 | 20 | 38 |

### PMOD JB — Output Data Bus

Direction: FPGA to Raspberry Pi.

| FPGA signal | PMOD pin | FPGA package pin | Raspberry Pi BCM | Pi physical pin |
|---|---|---|---:|---:|
| DATA_OUT[0] | JB1 | A14 | 21 | 40 |
| DATA_OUT[1] | JB2 | A16 | 4 | 7 |
| DATA_OUT[2] | JB3 | B15 | 18 | 12 |
| DATA_OUT[3] | JB4 | B16 | 14 | 8 |
| DATA_OUT[4] | JB7 | A15 | 15 | 10 |
| DATA_OUT[5] | JB8 | A17 | 7 | 26 |
| DATA_OUT[6] | JB9 | C15 | 8 | 24 |
| DATA_OUT[7] | JB10 | C16 | 9 | 21 |

### PMOD JC — Address and Control

Direction: Raspberry Pi to FPGA.

| FPGA signal | PMOD pin | FPGA package pin | Raspberry Pi BCM | Pi physical pin |
|---|---|---|---:|---:|
| TO_READ | JC1 | K17 | 11 | 23 |
| TO_WRITE | JC2 | M18 | 10 | 19 |
| ADDRESS[0] | JC3 | N17 | 17 | 11 |
| ADDRESS[1] | JC4 | P18 | 27 | 13 |
| ADDRESS[2] | JC7 | L17 | 22 | 15 |
| ADDRESS[3] | JC8 | M19 | 23 | 16 |
| ADDRESS[4] | JC9 | P17 | 24 | 18 |
| ADDRESS[5] | JC10 | R18 | 25 | 22 |

All FPGA interface signals use the LVCMOS33 I/O standard.

---

## 8. Raspberry Pi GPIO Mapping

The reference host-side GPIO configuration uses BCM numbering.

```python
ADDR_PINS = [17, 27, 22, 23, 24, 25]

DATA_IN_PINS = [5, 6, 13, 19, 26, 12, 16, 20]

DATA_OUT_PINS = [21, 4, 18, 14, 15, 7, 8, 9]

READ_PIN = 11
WRITE_PIN = 10
```

The address and data lists are ordered from least significant bit to most significant bit.

The Extended Decryption host software must preserve this physical mapping while implementing the updated Two-Pass transaction protocol.

The host software and physical wiring must be verified together during system integration.

---

## 9. Two-Pass Interface Compatibility

The Two-Pass mechanism is implemented within the decryption wrapper.

The existing external interface is reused for both verification and release operations.

No additional GPIO signals are introduced.

The extended protocol uses the existing command and status registers to control:

- Verification-pass initialization.
- Associated-data and ciphertext submission.
- Authentication-result reporting.
- Release-pass authorization.
- Release-pass initialization.
- Block-by-block plaintext retrieval.

The physical interface remains compatible with the Basic and Performance configurations.

However, physical compatibility does not imply software protocol compatibility.

The Raspberry Pi software must implement the command sequence and register semantics of the selected FPGA configuration.

The host must also preserve the Trusted Replay assumption required by the Two-Pass architecture.

---

## 10. Electrical Configuration and Wiring Requirements

The XDC files contain the following device configuration properties:

```tcl
set_property CFGBVS VCCO [current_design]

set_property CONFIG_VOLTAGE 3.3 [current_design]
```

These properties define FPGA device configuration settings.

They do not establish a physical power connection between the FPGA and Raspberry Pi.

Electrical precautions:

- Use compatible 3.3 V logic levels.
- Connect a common ground between both boards.
- Do not connect the independent 3.3 V power rails together.
- Never apply 5 V to the communication signals.
- Power both boards through their intended power supplies.
- Disconnect power before modifying physical wiring.
- Verify PMOD connector orientation.
- Ensure that conflicting Raspberry Pi peripheral functions do not occupy the selected GPIO pins.

FPGA package pins, PMOD connector positions, Raspberry Pi BCM numbers, and Raspberry Pi physical header positions represent different numbering systems.

---

## 11. Clock Domain Crossing

The Raspberry Pi GPIO interface is asynchronous relative to the internal FPGA clock.

The encryption and decryption wrappers implement two-stage synchronization for:

- TO_READ.
- TO_WRITE.

Rising-edge detection generates internal read and write events.

The synchronizer registers are identified using ASYNC_REG attributes in the RTL.

This architecture reduces the probability of metastability propagation into the internal control logic.

The multi-bit ADDRESS and DATA_IN buses are not independently synchronized bit by bit.

Instead, the interface relies on a bundled-data communication approach.

The external host must establish stable address and data values before asserting the corresponding control strobe and maintain them for sufficient time during the operation.

The host must also allow sufficient time for output data to become valid before sampling DATA_OUT.

Strobe synchronization alone does not establish complete multi-bit clock-domain-crossing safety.

Reset release, bundled-data stability, and external communication timing require separate review.

---

## 12. Timing Constraint Coverage

The XDC files explicitly define:

- The internal FPGA system clock.
- FPGA package pin assignments.
- Electrical I/O standards.
- Device configuration properties.

The input-delay and output-delay sections remain empty.

The current XDC files do not explicitly define:

- External input delays.
- External output delays.
- Asynchronous input timing exceptions.
- A complete external GPIO timing budget.

The Raspberry Pi interface does not provide a shared interface clock.

Additional timing constraints or exceptions must be justified by the actual clock-domain-crossing architecture and external communication protocol.

Arbitrary timing exceptions must not be introduced merely to suppress implementation warnings or timing violations.

Successful internal timing closure alone does not establish complete external GPIO timing correctness.

---

## 13. Vivado Implementation Configuration

Encryption and Extended Decryption must be built independently.

### Encryption Build

| Parameter | Configuration |
|---|---|
| Top-level entity | `wrapper` |
| Wrapper source | `rtl/interfaces/wrapper_encrypt.vhd` |
| Constraint file | `constraints/basys3_encrypt.xdc` |

### Extended Decryption Build

| Parameter | Configuration |
|---|---|
| Top-level entity | `wrapper` |
| Wrapper source | `rtl/interfaces/wrapper_decrypt_two_pass_draft.vhd` |
| Constraint file | `constraints/basys3_decrypt.xdc` |

Both builds target:

```text
xc7a35tcpg236-1
```

Both wrapper source files declare an entity named `wrapper`.

Only the selected wrapper and its corresponding constraint file should be included in each active Vivado design.

---

## 14. Comparison Across Implementation Variants

| Feature | Basic | Performance | Extended Decryption |
|---|---|---|---|
| FPGA part | Identical | Identical | Identical |
| XDC files | Identical | Identical | Identical |
| Target clock | 100 MHz | 100 MHz | 100 MHz |
| I/O standard | LVCMOS33 | LVCMOS33 | LVCMOS33 |
| Address bus | 6 bits | 6 bits | 6 bits |
| Data buses | 8 bits | 8 bits | 8 bits |
| External communication signals | 24 | 24 | 24 |
| Dedicated performance registers | No | Yes | No |
| Two-Pass decryption protocol | No | No | Yes |
| Additional physical connections | None | None | None |

Preserving identical XDC files supports controlled architectural comparisons.

Resource utilization, timing, power, and processing latency differences can therefore be evaluated without introducing differences in physical pin assignments or target clock constraints.

For meaningful comparisons, the Vivado version, synthesis settings, implementation strategies, and reporting procedures should also remain consistent.

---

## 15. Implementation Verification

The following reports should be generated and reviewed for each independent FPGA build.

| Report or metric | Verification objective |
|---|---|
| Utilization | FPGA resource consumption |
| Timing Summary | Setup, hold, and pulse-width timing |
| Timing Paths | Critical path analysis |
| Clock Utilization | Clock distribution and clock resources |
| CDC | Clock-domain-crossing analysis |
| Control Sets | Register control signal distribution |
| I/O | Physical pin assignments and I/O standards |
| DRC | Design-rule verification |
| Methodology | Design and timing methodology review |
| Power | Estimated FPGA power consumption |

### Timing Acceptance Criteria

| Metric | Target |
|---|---|
| WNS — Worst Negative Slack | Greater than or equal to 0 ns |
| TNS — Total Negative Slack | 0 ns |
| WHS — Worst Hold Slack | Greater than or equal to 0 ns |
| THS — Total Hold Slack | 0 ns |
| Pulse-width violations | None |
| Setup timing violations | None |
| Hold timing violations | None |
| Blocking DRC violations | None |
| Unconstrained paths | Identified and reviewed |
| CDC findings | Reviewed and justified |
| Bitstream generation | Successful |

Timing results must be interpreted together with timing-constraint coverage.

Successful bitstream generation does not necessarily imply that all timing requirements have been satisfied.

---

## 16. Reproducibility

For each Extended Decryption reference build:

1. Select the intended encryption or decryption configuration.
2. Select the corresponding XDC file.
3. Record the source Git commit.
4. Record the Vivado version and build settings.
5. Run synthesis and implementation.
6. Preserve the implementation reports.
7. Generate and preserve the corresponding bitstream.
8. Review the physical pin assignments.
9. Verify the host-side GPIO mapping.
10. Perform physical hardware verification when the development board becomes available.

---

## 17. Current Verification Status

| Verification activity | Status |
|---|---|
| Encryption XDC comparison | Completed |
| Decryption XDC comparison | Completed |
| Comparison against Basic | Identical |
| Comparison against Performance | Identical |
| FPGA package pin mapping | Unchanged |
| Internal clock constraint | Unchanged |
| Additional GPIO requirements | None |
| Extended Decryption host integration | Pending verification |
| Release-specific synthesis | Pending |
| Release-specific implementation | Pending |
| Post-route timing analysis | Pending |
| CDC and timing coverage review | Pending |
| Release-specific bitstream generation | Pending |
| Physical FPGA verification | Pending |

The XDC files remain unchanged during Extended Decryption release preparation.

Source-level constraint comparison does not establish physical operation or complete external interface timing verification.

---

## 18. Related Documentation

- [Project Overview](../README.md)
- [RTL Architecture](../rtl/README.md)
- [Simulation and Verification](../simulation/README.md)
- [Raspberry Pi Software](../software/)
- [Project Documentation](../docs/)

### External References

- [Digilent Basys3 Reference Manual](https://digilent.com/reference/basys3/refmanual)
- AMD Xilinx Vivado Design Suite User Guide: Using Constraints (UG903).
- AMD Xilinx Vivado Design Suite User Guide: Design Analysis and Closure Techniques (UG906).

---

**Implementation variant:** Extended Decryption  
**Platform:** Digilent Basys3  
**FPGA:** Xilinx Artix-7 `xc7a35tcpg236-1`  
**Target clock:** 100 MHz  
**External controller:** Raspberry Pi 5  
**Git branch:** `extended-decryption`  
**Basic reference:** `basys3-basic-v1.1`  
**Planned release:** `basys3-extended-decryption-v1.0`