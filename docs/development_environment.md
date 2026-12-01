# ASCON FPGA Implementations — Development Environment

## 1. Purpose

This document describes the hardware platforms, development tools, software dependencies, and engineering workflows used throughout the ASCON FPGA Implementations project.

Its purpose is to support reproducibility, maintainability, and future implementation on additional FPGA platforms.

---

## 2. Hardware Environment

| Component | Configuration |
|---|---|
| Development computer | Windows 64-bit |
| FPGA development board | Digilent Basys 3 |
| FPGA manufacturer | AMD/Xilinx |
| FPGA family | Artix-7 |
| FPGA device | XC7A35T |
| Vivado part identifier | xc7a35tcpg236-1 |
| FPGA clock frequency | 100 MHz |
| FPGA clock period | 10 ns |
| External controller | Raspberry Pi 5 |
| Communication interface | GPIO / PMOD |
| GPIO logic voltage | 3.3 V |

The Basys 3 platform is the current experimental reference platform.

Additional FPGA platforms will be documented when their implementation environments are established.

---

## 3. Development Tools

| Tool | Version / Configuration | Purpose |
|---|---|---|
| AMD Vivado | 2024.1 | FPGA synthesis, implementation, timing analysis, and bitstream generation |
| ModelSim | Intel FPGA Starter Edition 2020.1 | RTL simulation and functional verification |
| VHDL | VHDL-2008 | Hardware description |
| Python | Python 3 | Raspberry Pi communication and automated hardware verification |
| Git | Version control | Source revision management |
| GitHub | Remote repository | Source code, documentation, and experimental artifact preservation |
| GitHub Desktop | Graphical Git client | Repository and branch management |
| Notepad++ | Text editor | Source code and documentation editing |

Vivado and ModelSim are separate development tools with different version numbers.

Vivado 2024.1 is the implementation environment used for the current Basys 3 comparative results.

ModelSim 2020.1 is the previously verified simulation environment.

---

## 4. Python Environment

The Raspberry Pi software uses Python for:

- GPIO communication.
- Register access.
- Transaction sequencing.
- Known Answer Test parsing.
- Encryption and decryption verification.
- Performance data collection.
- Two-pass transaction replay.

The principal GPIO-related dependencies include:

- `gpiozero`
- `lgpio`

The exact software dependencies and execution commands are documented within the corresponding implementation branches.

The Raspberry Pi operating system release, Python interpreter version, and installed package versions should be recorded during the next physical verification stage.

---

## 5. Repository Organization

The repository separates project-level documentation from implementation-specific development files.

### Main Branch

The `main` branch contains:

- Project documentation.
- Common architecture descriptions.
- Comparative engineering analysis.
- Verification summaries.
- Platform documentation.
- Research planning.

### Implementation Branches

The implementation branches contain the corresponding:

- VHDL source files.
- Simulation testbenches.
- ModelSim scripts.
- FPGA constraints.
- Python software.
- Vivado build scripts.
- Implementation reports.
- Bitstreams.
- Reference test vectors.

| Branch | Purpose |
|---|---|
| `basic` | Functional reference architecture |
| `performance` | Performance measurement architecture |
| `extended-decryption` | Two-pass authenticated-decryption architecture |

Version tags preserve specific implementation configurations.

---

## 6. Simulation Workflow

The general RTL simulation workflow is:

1. Select the intended implementation branch or version tag.
2. Open ModelSim.
3. Select or create the appropriate simulation library.
4. Compile the shared ASCON RTL modules.
5. Compile the selected encryption or decryption core.
6. Compile the corresponding wrapper when required.
7. Compile the selected testbench.
8. Execute the corresponding ModelSim `.do` script.
9. Review the simulation results.
10. Preserve the verification transcript.

### Compilation Considerations

The encryption and decryption wrapper files declare the same VHDL entity name, `wrapper`.

They must not be compiled into the same simulation library as independent simultaneous implementations.

Separate simulation libraries or clean compilation environments should be used.

The implementation-specific simulation documentation provides the exact script names and working-directory requirements.

---

## 7. FPGA Implementation Workflow

The general Vivado implementation workflow is:

1. Select the required implementation variant.
2. Select encryption or decryption.
3. Configure the target FPGA device.
4. Load the corresponding VHDL source files.
5. Load the matching XDC constraints.
6. Set `wrapper` as the FPGA top-level entity.
7. Run synthesis.
8. Run placement and routing.
9. Review timing and design rule checks.
10. Generate implementation reports.
11. Generate the FPGA bitstream.
12. Archive the build metadata and experimental artifacts.

Automated Tcl build scripts are maintained within the implementation branches.

These scripts provide the preferred starting point for reproducing the corresponding FPGA builds.

---

## 8. Implementation Reports

The implementation artifacts include reports covering:

| Report Category | Purpose |
|---|---|
| Resource utilization | LUTs, registers, slices, memory, and DSP utilization |
| Timing summary | Setup and hold timing analysis |
| Hierarchical utilization | Resource distribution between RTL modules |
| Power | Estimated static and dynamic power |
| Control sets | Register control and packing characteristics |
| Clock utilization | FPGA clock resource usage |
| I/O | External interface configuration |
| DRC | Design rule verification |
| Methodology | Implementation warnings and recommendations |
| Build metadata | Source revision and implementation configuration |

Original reports should be preserved without modification.

Interpretation, comparisons, and engineering conclusions should be maintained separately in documentation.

---

## 9. Physical Hardware Environment

The Raspberry Pi 5 communicates with the Basys 3 FPGA using a byte-oriented GPIO interface.

The interface includes:

| Signal | Width |
|---|---:|
| Input data bus | 8 bits |
| Output data bus | 8 bits |
| Address bus | 6 bits |
| Read control | 1 bit |
| Write control | 1 bit |

The interface uses 24 GPIO signals and a common ground connection.

### Electrical Considerations

- Use compatible 3.3 V GPIO logic levels.
- Connect a common ground between the devices.
- Power the Raspberry Pi and Basys 3 independently.
- Do not connect their power supply rails together.
- Verify GPIO directions before communication.
- Confirm the physical PMOD header positions and Raspberry Pi BCM pin assignments.
- Keep address and data signals stable according to the communication protocol.

The detailed wiring configuration is maintained in the platform documentation and implementation-specific constraints.

---

## 10. Hardware Verification Workflow

1. Select the intended implementation version.
2. Identify the corresponding bitstream and host software.
3. Verify the bitstream checksum.
4. Confirm the physical wiring configuration.
5. Program the FPGA.
6. Initialize or reset the hardware.
7. Execute the appropriate Python verification software.
8. Run the applicable positive and negative test cases.
9. Record the results and any communication errors.
10. Archive the verification logs.

The tested source revision, bitstream, and host software must be identified in every experimental record.

---

## 11. Reproducibility Requirements

Each experimental implementation should record:

- Git source revision.
- Implementation version tag.
- Vivado version.
- ModelSim version.
- FPGA device identifier.
- RTL source configuration.
- XDC constraints.
- Target clock frequency.
- Build script and implementation settings.
- Build date and identifier.
- Bitstream checksum.
- Verification software revision.
- Simulation and hardware verification results.

These records allow experimental results to be associated with specific implementation configurations.

---

## 12. Current Limitations

The following information or verification activities require further investigation:

- Exact Raspberry Pi operating system release.
- Exact Python interpreter and GPIO package versions.
- Complete implementation strategy equivalence across builds.
- External GPIO timing constraints.
- Physical validation of the current implementation variants.
- Workload-specific physical power measurements.
- Additional FPGA vendor development environments.

Meeting the currently specified FPGA timing constraints does not independently establish complete external-interface timing correctness.

---

## 13. Reference Implementations

- [Original Baseline](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/tree/basys3-original-baseline-v1.0)
- [Basic Implementation](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/tree/basys3-basic-v1.1)
- [Performance Implementation](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/tree/basys3-performance-v1.0)
- [Extended Decryption Implementation](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/tree/basys3-extended-decryption-v1.0)

---

[Return to Technical Documentation](README.md)

[Return to Project README](../README.md)
