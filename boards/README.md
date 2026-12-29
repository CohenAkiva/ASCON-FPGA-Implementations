# FPGA Hardware Platforms

## 1. Overview

The ASCON FPGA Implementations project investigates cryptographic hardware architectures across multiple FPGA platforms.

The Digilent Basys 3 is the current reference platform for development, verification, and comparative engineering analysis.

Additional FPGA platforms will be introduced during subsequent research stages.

## 2. Platform Status

| Platform | Manufacturer | Status |
|---|---|---|
| [Digilent Basys 3](basys3.md) | AMD/Xilinx FPGA | Current reference platform |
| Terasic DE10-Lite | Intel/Altera MAX 10 | Implemented and hardware verified |
| Additional FPGA platform | To be determined | Planned |

The two completed FPGA platforms are Basys3 and DE10-Lite; any further board is outside the current experiment.

## 3. Platform Documentation

Each platform document should include:

- FPGA device and available hardware resources.
- Development tools and configuration.
- Clock and reset configuration.
- External communication interface.
- Physical pin assignments.
- Implementation constraints.
- Hardware verification status.
- Platform-specific limitations.

## 4. Cross-Platform Research

Future implementations will investigate the portability of the common ASCON RTL architecture and compare resource utilization, timing, processing performance, and energy consumption across FPGA families.

Native FPGA resource counts must be interpreted according to the architecture of each device.

## 5. Current Reference Implementations

- [Basic](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/tree/basys3-basic-v1.1)
- [Performance](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/tree/basys3-performance-v1.0)
- [Extended Decryption](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/tree/basys3-extended-decryption-v1.0)

---

[Return to Project README](../README.md)
