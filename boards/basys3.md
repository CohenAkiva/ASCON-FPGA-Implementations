# Digilent Basys 3 — Hardware Platform

## 1. Overview

The Digilent Basys 3 serves as the reference FPGA development platform for the ASCON FPGA Implementations project.

The platform is used for cryptographic hardware development, RTL implementation, resource analysis, timing evaluation, and physical verification using a Raspberry Pi 5.

---

## 2. FPGA Specifications

| Parameter | Configuration |
|---|---|
| Development board | Digilent Basys 3 |
| FPGA manufacturer | AMD/Xilinx |
| FPGA family | Artix-7 |
| FPGA device | XC7A35T |
| Vivado part identifier | xc7a35tcpg236-1 |
| Package | CPG236 |
| Speed grade | -1 |
| Slice LUTs | 20,800 |
| Slice registers | 41,600 |
| Block RAM tiles | 50 |
| DSP blocks | 90 |
| System clock | 100 MHz |
| Clock period | 10 ns |
| GPIO logic voltage | 3.3 V |

The discrepancy concerning available slice counts in the Vivado utilization reports is documented in the project implementation comparison.

---

## 3. System Configuration

The experimental system consists of three principal components:

    Development Computer
    Vivado / ModelSim / Git
             |
             | USB Programming
             v
    Digilent Basys 3
    ASCON FPGA Accelerator
             |
             | GPIO / PMOD
             v
    Raspberry Pi 5
    Python Transaction Controller

The development computer is responsible for RTL development, simulation, FPGA implementation, and bitstream programming.

The Raspberry Pi is responsible for external transaction control, test-vector execution, and result verification.

---

## 4. Clock and Reset

| Signal | FPGA Package Pin | Board Resource |
|---|---|---|
| CLK | W5 | Onboard 100 MHz oscillator |
| RESET | U18 | Center push button |

The system clock is defined in the XDC constraints as:

```tcl
create_clock -name CLK -period 10 -waveform {0 5} [get_ports CLK]
```

The reset signal is active high.

The FPGA uses its onboard clock independently of the Raspberry Pi.

---

## 5. PMOD Interface Organization

| PMOD Connector | Function | Signal Count |
|---|---|---:|
| JA | Input data bus | 8 |
| JB | Output data bus | 8 |
| JC | Address and control signals | 8 |
| JXADC | Not used by the current interface | 0 |

The external communication interface requires 24 GPIO signals and a common ground connection.

All signal directions in this document are defined relative to the FPGA unless otherwise specified.

---

## 6. Complete Raspberry Pi Wiring Map

The Raspberry Pi GPIO identifiers use BCM numbering.

Physical pin numbers refer to the Raspberry Pi 40-pin GPIO header.

FPGA package pin identifiers refer to the XC7A35T device.

### 6.1 PMOD JA — DATA_IN

Direction: Raspberry Pi to FPGA.

| Signal | PMOD Pin | FPGA Package Pin | Raspberry Pi BCM | Raspberry Pi Physical Pin |
|---|---|---|---:|---:|
| DATA_IN[0] | JA1 | J1 | 5 | 29 |
| DATA_IN[1] | JA2 | L2 | 6 | 31 |
| DATA_IN[2] | JA3 | J2 | 13 | 33 |
| DATA_IN[3] | JA4 | G2 | 19 | 35 |
| DATA_IN[4] | JA7 | H1 | 26 | 37 |
| DATA_IN[5] | JA8 | K2 | 12 | 32 |
| DATA_IN[6] | JA9 | H2 | 16 | 36 |
| DATA_IN[7] | JA10 | G3 | 20 | 38 |

### 6.2 PMOD JB — DATA_OUT

Direction: FPGA to Raspberry Pi.

| Signal | PMOD Pin | FPGA Package Pin | Raspberry Pi BCM | Raspberry Pi Physical Pin |
|---|---|---|---:|---:|
| DATA_OUT[0] | JB1 | A14 | 21 | 40 |
| DATA_OUT[1] | JB2 | A16 | 4 | 7 |
| DATA_OUT[2] | JB3 | B15 | 18 | 12 |
| DATA_OUT[3] | JB4 | B16 | 14 | 8 |
| DATA_OUT[4] | JB7 | A15 | 15 | 10 |
| DATA_OUT[5] | JB8 | A17 | 7 | 26 |
| DATA_OUT[6] | JB9 | C15 | 8 | 24 |
| DATA_OUT[7] | JB10 | C16 | 9 | 21 |

### 6.3 PMOD JC — Address and Control

Direction: Raspberry Pi to FPGA.

| Signal | PMOD Pin | FPGA Package Pin | Raspberry Pi BCM | Raspberry Pi Physical Pin |
|---|---|---|---:|---:|
| TO_READ | JC1 | K17 | 11 | 23 |
| TO_WRITE | JC2 | M18 | 10 | 19 |
| ADDRESS[0] | JC3 | N17 | 17 | 11 |
| ADDRESS[1] | JC4 | P18 | 27 | 13 |
| ADDRESS[2] | JC7 | L17 | 22 | 15 |
| ADDRESS[3] | JC8 | M19 | 23 | 16 |
| ADDRESS[4] | JC9 | P17 | 24 | 18 |
| ADDRESS[5] | JC10 | R18 | 25 | 22 |

### 6.4 Ground and Power

Connect a Raspberry Pi GND pin to a Basys 3 PMOD GND pin.

For example:

| Raspberry Pi | Basys 3 |
|---|---|
| Physical pin 39 — GND | JA5 — GND |

The Raspberry Pi and Basys 3 should be powered independently.

Do not connect their 3.3 V power rails together.

Never connect a 5 V power signal to an FPGA GPIO signal.

Confirm the physical PMOD connector orientation and ground positions using the board documentation before connecting the devices.

---

## 7. Python GPIO Configuration

The corresponding BCM pin configuration is:

```python
ADDR_PINS = [17, 27, 22, 23, 24, 25]

DATA_IN_PINS = [5, 6, 13, 19, 26, 12, 16, 20]

DATA_OUT_PINS = [21, 4, 18, 14, 15, 7, 8, 9]

TO_WRITE_PIN = 10
TO_READ_PIN = 11
```

The arrays are ordered from the least significant bit to the most significant bit of each bus.

The Raspberry Pi configures DATA_IN, ADDRESS, TO_READ, and TO_WRITE as outputs.

DATA_OUT is configured as an input.

The active implementation's Python source and XDC files remain the authoritative references for wiring and GPIO configuration.

GPIO alternate functions, including UART and SPI, must not interfere with the assigned communication signals.

---

## 8. Communication Architecture

The FPGA wrapper exposes a byte-oriented register interface.

The Raspberry Pi uses:

- An 8-bit write-data bus.
- An 8-bit read-data bus.
- A 6-bit address bus.
- A read control strobe.
- A write control strobe.

The external interface provides 64 addressable locations.

The register map and transaction commands depend on the selected implementation variant.

The wrapper uses two-stage synchronization and rising-edge detection for the asynchronous read and write control signals.

The host must maintain stable address and data signals around the corresponding control events.

---

## 9. FPGA Programming Workflow

1. Select the intended implementation version.
2. Identify the corresponding encryption or decryption bitstream.
3. Verify the bitstream checksum.
4. Connect the Basys 3 to the development computer.
5. Open Vivado Hardware Manager.
6. Connect to the FPGA hardware target.
7. Program the FPGA using the selected bitstream.
8. Confirm successful programming.
9. Verify the Raspberry Pi wiring.
10. Reset the FPGA and execute the corresponding hardware verification software.

Encryption and decryption currently use independent FPGA bitstreams.

Programming the FPGA with a different bitstream replaces the currently configured design.

---

## 10. Hardware Verification Checklist

- [ ] Confirm the intended FPGA bitstream.
- [ ] Confirm common ground.
- [ ] Confirm compatible 3.3 V logic levels.
- [ ] Confirm PMOD connector orientation.
- [ ] Confirm all GPIO assignments.
- [ ] Confirm GPIO input and output directions.
- [ ] Verify reset behavior.
- [ ] Verify register read and write operations.
- [ ] Execute applicable cryptographic test vectors.
- [ ] Verify authentication rejection behavior where applicable.
- [ ] Preserve experimental results.

Detailed implementation-specific verification activities are maintained in the project verification summary.

---

## 11. Timing and Interface Limitations

All six current Basys 3 builds satisfy the reported user-specified 100 MHz timing constraints.

However, the current XDC files do not define complete external input and output timing delays.

The asynchronous GPIO interface relies on synchronized control strobes and stable bundled address and data signals.

Complete external-interface timing characterization and release-specific physical verification remain ongoing experimental activities.

---

## 12. References

### Official Hardware Documentation

- [Digilent Basys 3 Reference Manual](https://digilent.com/reference/programmable-logic/basys-3/reference-manual)
- [Digilent Basys 3 Master XDC](https://github.com/Digilent/digilent-xdc/blob/master/Basys-3-Master.xdc)
- [Raspberry Pi GPIO Documentation](https://www.raspberrypi.com/documentation/computers/raspberry-pi.html#gpio)

### Project Implementation Sources

- [Basic Constraints](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/tree/basys3-basic-v1.1/constraints)
- [Performance Constraints](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/tree/basys3-performance-v1.0/constraints)
- [Extended Decryption Constraints](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/tree/basys3-extended-decryption-v1.0/constraints)
- [Extended Implementation Software](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/tree/basys3-extended-decryption-v1.0/software)
- [Development Environment](../docs/development_environment.md)
- [Verification Summary](../docs/verification_summary.md)

---

[Return to FPGA Hardware Platforms](README.md)

[Return to Project README](../README.md)
