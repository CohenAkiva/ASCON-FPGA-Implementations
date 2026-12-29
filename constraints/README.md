# Basys3 FPGA Constraints — Performance

## Overview

This directory contains the Xilinx Design Constraints (XDC) files for the ASCON-AEAD128 Performance encryption and authenticated-decryption implementations targeting the Digilent Basys3 FPGA board.

The Performance variant preserves the physical interface of the Basic reference implementation while adding internal performance-monitoring logic.

## Constraint Files

| File | Intended configuration |
|---|---|
| `basys3_encrypt.xdc` | Performance encryption wrapper |
| `basys3_decrypt.xdc` | Performance decryption wrapper |

Both XDC files are byte-for-byte identical.

They are also identical to the corresponding XDC files in the Basic implementation.

Separate files are retained to support independent and reproducible encryption and decryption builds.

## Target Platform

| Parameter | Configuration |
|---|---|
| FPGA board | Digilent Basys3 |
| FPGA family | Xilinx Artix-7 |
| FPGA part | `xc7a35tcpg236-1` |
| Target clock | 100 MHz |
| Clock period | 10 ns |
| I/O standard | LVCMOS33 |
| External controller | Raspberry Pi 5 |
| Top-level entity | `wrapper` |

## Clock Constraint

```tcl
create_clock -name CLK -period 10 -waveform {0 5} [get_ports CLK]

set_property -dict { PACKAGE_PIN W5 IOSTANDARD LVCMOS33 } [get_ports { CLK }]
```

The FPGA clock is provided by the Basys3 onboard oscillator.

- Package pin: `W5`.
- Nominal frequency: 100 MHz.
- Clock period: 10 ns.
- Rising edge: 0 ns.
- Falling edge: 5 ns.

The Raspberry Pi does not provide the FPGA system clock.

The clock constraint establishes the target timing requirement, not independently verified maximum operating frequency.

Post-route timing reports must be reviewed for each implementation.

## Reset

| Signal | Basys3 source | FPGA package pin | I/O standard |
|---|---|---|---|
| `RESET` | Center pushbutton | U18 | LVCMOS33 |

The XDC defines the physical reset pin. Reset polarity and internal reset behavior are defined by the RTL.

## External Interface

The Performance implementation uses the same external byte-oriented GPIO interface as Basic.

| Signal | Width | Direction relative to FPGA |
|---|---:|---|
| `DATA_IN` | 8 | Input |
| `DATA_OUT` | 8 | Output |
| `ADDRESS` | 6 | Input |
| `TO_READ` | 1 | Input |
| `TO_WRITE` | 1 | Input |

The external interface requires 24 GPIO signal connections and a common ground.

The FPGA clock and reset are provided locally by the Basys3 board.

## PMOD JA — Input Data Bus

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

## PMOD JB — Output Data Bus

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

## PMOD JC — Address and Control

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

All GPIO interface ports use `LVCMOS33`.

## Raspberry Pi GPIO Mapping

The planned Performance host software uses BCM numbering.

```python
ADDR_PINS = [17, 27, 22, 23, 24, 25]

DATA_IN_PINS = [5, 6, 13, 19, 26, 12, 16, 20]

DATA_OUT_PINS = [21, 4, 18, 14, 15, 7, 8, 9]

READ_PIN = 11
WRITE_PIN = 10
```

The address and data lists are ordered from least significant bit to most significant bit.

## Electrical and Wiring Requirements

- Connect a common ground between the Raspberry Pi and Basys3.
- Use 3.3 V GPIO logic levels.
- Do not connect 5 V signals to FPGA or Raspberry Pi GPIO pins.
- Power both boards through their intended power supplies.
- Do not connect the boards' 3.3 V power rails together.
- Power off both boards before modifying the wiring.
- Ensure that conflicting Raspberry Pi peripheral functions, including SPI and UART, do not occupy the selected GPIO pins.
- Verify physical PMOD header numbering before connecting the boards.

FPGA package pin names, PMOD header positions, Raspberry Pi BCM numbers, and Raspberry Pi physical pin numbers represent different numbering systems.

## Performance Register Accessibility

The additional Performance counters are accessed through the existing GPIO register interface.

| Address range | Register | Width |
|---|---|---:|
| 54–57 | `LAST_CYCLES` | 32 bits |
| 58–61 | `TOTAL_CYCLES` | 32 bits |

Both registers use little-endian byte ordering.

No additional physical GPIO connections are required.

The internal core-level metrics are not mapped to external GPIO registers.

## Compatibility with Basic

| Interface feature | Basic | Performance |
|---|---|---|
| FPGA package pin assignments | Identical | Identical |
| Raspberry Pi GPIO mapping | Identical | Identical |
| Clock constraint | 100 MHz | 100 MHz |
| I/O voltage standard | LVCMOS33 | LVCMOS33 |
| Address bus | 6 bits | 6 bits |
| Data buses | 8 bits | 8 bits |
| Performance counter readback | Not supported | Supported |

The same physical wiring can be reused when switching between the Basic and Performance bitstreams.

The host software must match the selected FPGA configuration and register map.

## Device Configuration Properties

Both XDC files contain:

```tcl
set_property CFGBVS VCCO [current_design]

set_property CONFIG_VOLTAGE 3.3 [current_design]
```

These properties configure FPGA device settings.

They do not establish a physical power connection between the FPGA and Raspberry Pi.

## Clock Domain Crossing

The Raspberry Pi GPIO interface is asynchronous to the FPGA system clock.

The wrappers use two-stage synchronizers and rising-edge detection for the external read and write strobes.

Synchronizer registers are identified using `ASYNC_REG` attributes in the RTL.

The address and data buses use a bundled-data transfer approach.

The external host must maintain stable address and data values around the corresponding control strobe.

Strobe synchronization alone does not guarantee complete multi-bit interface CDC safety.

Reset release, bundled-data stability, and external transfer timing require separate review.

## Timing Constraint Coverage

The XDC files define the internal FPGA clock but leave the input-delay and output-delay sections empty.

No complete external GPIO timing budget is specified.

The files do not contain asynchronous clock-group or false-path exceptions.

Successful internal timing closure must not be interpreted as proof of complete external interface timing verification.

Additional timing constraints or exceptions must be justified by the actual interface architecture and timing assumptions.

Arbitrary delay values or timing exceptions must not be introduced merely to suppress warnings.

## Implementation Verification

For each encryption and decryption build, review:

| Report or metric | Verification objective |
|---|---|
| WNS | Setup timing |
| TNS | Accumulated setup violations |
| WHS | Hold timing |
| THS | Accumulated hold violations |
| WPWS | Pulse-width timing |
| Timing coverage | Missing constraints and unconstrained paths |
| DRC | Design-rule violations |
| Methodology report | Implementation and timing methodology warnings |
| CDC report | Reported clock-domain-crossing structures and limitations |
| I/O report | Physical pin assignments and I/O standards |
| Clock utilization | Clock distribution and clock resources |

Nonnegative setup and hold slack and zero corresponding total negative slack are expected for the constrained paths.

Timing coverage and methodology warnings must also be reviewed before declaring the implementation fully verified.

## Reproducibility

The Basic and Performance implementations retain identical XDC files to support controlled hardware comparisons.

For each Performance reference build:

1. Select the intended encryption or decryption wrapper.
2. Select the matching XDC file.
3. Record the source Git commit.
4. Record the Vivado version and implementation settings.
5. Run synthesis and implementation.
6. Preserve utilization, timing, power, DRC, CDC, and methodology reports.
7. Generate and preserve the corresponding bitstream.
8. Verify the physical pinout before connecting the Raspberry Pi.
9. Perform functional hardware verification when the boards are available.

## Current Verification Status

| Item | Status |
|---|---|
| Encryption XDC reviewed | Complete |
| Decryption XDC reviewed | Complete |
| Comparison against Basic XDC | Identical |
| External pin mapping | Unchanged |
| Additional GPIO requirements | None |
| Performance counter register mapping | Defined |
| New Performance implementation reports | Completed |
| Current-build physical verification | Passed — full applicable KATs |

The XDC files remain unchanged during the Performance release preparation.

Physical operation and complete external timing verification are not established by this source-level comparison.

## Related Documentation

- [Project overview](../README.md)
- [RTL architecture](../rtl/README.md)
- [Simulation and verification](../simulation/README.md)
- [Raspberry Pi software](../software/README.md)
- [Build automation](../scripts/README.md)
- [Implementation reports](../reports/README.md)

---

**Platform:** Digilent Basys3  
**FPGA:** Xilinx Artix-7 `xc7a35tcpg236-1`  
**Implementation variant:** Performance  
**Target clock:** 100 MHz  
**External controller:** Raspberry Pi 5  
**Git branch:** `performance`  
**Basic reference:** `basys3-basic-v1.1`