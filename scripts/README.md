# ASCON Build Automation — Extended Decryption

## 1. Overview

This directory contains the Vivado Tcl build automation scripts for the Extended Decryption implementation of ASCON-AEAD128 on the Digilent Basys3 FPGA development board.

The build infrastructure is derived from the Performance branch, while the hardware implementation is based on the Basic branch with an extended Two-Pass authenticated-decryption wrapper.

The scripts automate source configuration, synthesis, implementation, report generation, checkpoint preservation, and bitstream generation.

The encryption and decryption implementations are built independently using separate Vivado projects.

## 2. Directory Structure

```text
scripts/
├── README.md
├── build_encrypt.tcl
└── build_decrypt.tcl
```

| File | Purpose |
|---|---|
| build_encrypt.tcl | Automated encryption implementation build |
| build_decrypt.tcl | Automated Two-Pass decryption implementation build |
| README.md | Build configuration, instructions, and reproducibility documentation |

## 3. Target Configuration

| Parameter | Value |
|---|---|
| Implementation | Extended Decryption |
| Algorithm | ASCON-AEAD128 |
| FPGA board | Digilent Basys3 |
| FPGA family | Xilinx Artix-7 |
| FPGA part | xc7a35tcpg236-1 |
| Target clock | 100 MHz |
| Clock period | 10 ns |
| HDL standard | VHDL-2008 |
| Top-level entity | wrapper |
| Build mode | Vivado Project Mode |
| Parallel jobs | 4 |
| Git branch | extended-decryption |
| Reference release | basys3-basic-v1.1 |
| Planned release | basys3-extended-decryption-v1.0 |

The build configuration preserves the target device and clock frequency used in the Basic and Performance implementations.

## 4. Build Requirements

The build environment requires:

- Xilinx Vivado with Artix-7 device support.
- Git or GitHub Desktop with its bundled Git executable.
- A local copy of the project repository.
- The extended-decryption branch checked out.
- A dedicated, empty Vivado RTL project for each implementation.

A physical FPGA board is not required for synthesis, implementation, report generation, or bitstream generation.

Physical hardware is required for subsequent functional verification.

## 5. Vivado Project Configuration

Two separate Vivado projects must be created.

| Operation | Required Project Name |
|---|---|
| Encryption | ASCON_Extended_Encryption |
| Decryption | ASCON_Extended_Decryption |

Both projects must target:

```text
xc7a35tcpg236-1
```

The projects must initially contain no RTL or constraint files.

The scripts automatically add the required sources and constraints.

The encryption and decryption wrappers use the same top-level entity name. Therefore, they must not be compiled together into the same Vivado source set.

It is recommended to store the Vivado projects outside the Git repository to avoid committing generated project files and temporary build artifacts.

## 6. Git Integration

Both scripts automatically locate the Git executable.

If Git is not available through the system PATH, the scripts attempt to locate the Git executable bundled with GitHub Desktop.

Before starting a build, the scripts verify:

- The current Git branch.
- The source commit identifier.
- The working-tree modification status.
- The required Vivado project name.
- The target FPGA part.
- The absence of existing RTL and constraint files.

The expected Git branch is:

```text
extended-decryption
```

The source commit and working-tree changes are recorded in the build metadata.

A modified working tree does not automatically prevent a build. However, a commit identifier alone does not fully identify uncommitted source changes.

## 7. Encryption Build Sources

The encryption build uses the following RTL files:

```text
rtl/common/ascon_pack.vhd
rtl/common/ASCON_ROUND.vhd
rtl/common/ASCON_PERMUTATION.vhd
rtl/encryption/ASCON_TOP_LEVEL.vhd
rtl/interfaces/wrapper_encrypt.vhd
```

The corresponding constraint file is:

```text
constraints/basys3_encrypt.xdc
```

The encryption RTL and constraints remain unchanged relative to the Basic implementation.

The generated bitstream filename is:

```text
ascon_extended_encrypt.bit
```

## 8. Decryption Build Sources

The decryption build uses the following RTL files:

```text
rtl/common/ascon_pack.vhd
rtl/common/ASCON_ROUND.vhd
rtl/common/ASCON_PERMUTATION.vhd
rtl/decryption/ASCON_DECRYPT_TOP_LEVEL.vhd
rtl/interfaces/wrapper_decrypt_two_pass_draft.vhd
```

The corresponding constraint file is:

```text
constraints/basys3_decrypt.xdc
```

The decryption implementation retains the original ASCON cryptographic core and introduces the Two-Pass wrapper.

The generated bitstream filename is:

```text
ascon_extended_decrypt.bit
```

The Performance Monitor module is not included in either build.

## 9. Automated Build Flow

Both Tcl scripts implement the following build sequence:

1. Resolve the repository location.
2. Locate the Git executable.
3. Verify the Git branch and source revision.
4. Verify the Vivado project configuration.
5. Validate the required RTL and XDC files.
6. Create timestamped output directories.
7. Record build metadata.
8. Preserve a local snapshot of the source files.
9. Add the sources to Vivado.
10. Configure VHDL-2008 and the top-level entity.
11. Run synthesis.
12. Generate post-synthesis reports.
13. Run implementation through routing.
14. Generate post-implementation reports.
15. Preserve design checkpoints.
16. Generate the FPGA bitstream.
17. Record final build information.
18. Display the build completion summary.

The scripts check synthesis and implementation run status before proceeding to subsequent build stages.

## 10. Running the Encryption Build

Create and open a fresh Vivado project named:

```text
ASCON_Extended_Encryption
```

Select the FPGA part:

```text
xc7a35tcpg236-1
```

Do not manually add RTL or constraint files.

From the Vivado Tcl Console, execute:

```tcl
source {C:/FPGA_Projects/ASCON-FPGA-Implementations/scripts/build_encrypt.tcl}
```

The script automatically configures and builds the encryption implementation.

Adjust the repository path if the repository is stored in a different location.

## 11. Running the Decryption Build

Create and open a separate fresh Vivado project named:

```text
ASCON_Extended_Decryption
```

Select the same FPGA part.

From the Vivado Tcl Console, execute:

```tcl
source {C:/FPGA_Projects/ASCON-FPGA-Implementations/scripts/build_decrypt.tcl}
```

The script automatically configures and builds the Two-Pass decryption implementation.

## 12. Build Output Organization

Each build creates timestamped output directories using the following format:

```text
YYYYMMDD_HHMMSS
```

The generated repository artifacts are organized as follows:

```text
reports/
├── encryption/
│   └── <timestamp>/
│       ├── build_info.txt
│       ├── synth_*.rpt
│       └── impl_*.rpt
└── decryption/
    └── <timestamp>/
        ├── build_info.txt
        ├── synth_*.rpt
        └── impl_*.rpt

bitstreams/
├── encryption/
│   └── <timestamp>/
│       └── ascon_extended_encrypt.bit
└── decryption/
    └── <timestamp>/
        └── ascon_extended_decrypt.bit
```

The timestamp associates each bitstream with its corresponding implementation reports.

Existing output directories are protected against accidental reuse.

## 13. Synthesis Reports

The following reports are requested after synthesis:

| Report | Purpose |
|---|---|
| synth_utilization.rpt | Synthesized resource utilization |
| synth_hierarchical_utilization.rpt | Resource distribution by hierarchy |
| synth_timing_summary.rpt | Estimated timing performance |
| synth_timing_paths.rpt | Detailed timing paths |
| synth_control_sets.rpt | Register control-set analysis |

Synthesis results provide an initial estimate of hardware complexity.

Final physical resource utilization and timing performance must be evaluated after implementation.

## 14. Implementation Reports

The following reports are requested after placement and routing:

| Report | Purpose |
|---|---|
| impl_utilization.rpt | Implemented resource utilization |
| impl_hierarchical_utilization.rpt | Hierarchical resource utilization |
| impl_timing_summary.rpt | Post-route timing summary |
| impl_timing_paths.rpt | Detailed post-route timing paths |
| impl_drc.rpt | Design rule checks |
| impl_power.rpt | Estimated power consumption |
| impl_clock_utilization.rpt | Clock resource utilization |
| impl_control_sets.rpt | Register control-set analysis |
| impl_io.rpt | Physical I/O configuration |
| impl_cdc.rpt | Clock-domain crossing analysis |
| impl_methodology.rpt | Design methodology checks |
| impl_check_timing.rpt | Timing constraint coverage checks |

Optional report-generation failures are recorded in corresponding error text files.

These files must be reviewed before accepting a build.

## 15. Local Build Artifacts

In addition to the repository reports and bitstreams, the scripts preserve local build artifacts inside the Vivado project directory.

```text
build_artifacts/
└── <timestamp>/
    ├── sources/
    ├── post_synth.dcp
    └── post_route.dcp
```

The source snapshot contains the RTL and XDC files used for the build.

The design checkpoints preserve the synthesized and routed design states.

These artifacts support debugging, design inspection, and reproducibility without requiring all generated Vivado files to be stored in Git.

## 16. Build Metadata

The build_info.txt file records information including:

- Implementation name.
- Operation type.
- Build timestamp.
- Git branch.
- Source commit.
- Working-tree changes.
- Vivado version.
- Vivado project name.
- Target FPGA part.
- Target clock frequency.
- VHDL standard.
- Parallel job configuration.
- RTL source list.
- Constraint file.
- Synthesis status.
- Implementation status.
- Bitstream location and size.
- Local source snapshot location.

This information establishes traceability between the source configuration and generated artifacts.

For release-level reproducibility, the exact build scripts, source files, constraints, and relevant Vivado settings must also be preserved.

## 17. Timing and Implementation Sign-Off

Successful bitstream generation does not establish timing closure or complete design correctness.

The following parameters must be reviewed:

| Parameter | Expected Condition |
|---|---|
| WNS | Greater than or equal to 0 ns |
| TNS | 0 ns |
| WHS | Greater than or equal to 0 ns |
| THS | 0 ns |
| DRC | No unresolved errors |
| CDC | Reviewed and documented |
| Timing constraints | Coverage reviewed |
| Optional report errors | Reviewed and resolved where necessary |

The external GPIO interface is asynchronous relative to the FPGA system clock.

The existing XDC files do not define external input/output delays or explicit asynchronous timing exceptions.

Therefore, meeting the internal 100 MHz clock constraint does not independently validate the complete external communication interface.

Physical communication timing must be verified separately.

## 18. Comparison Across Implementation Variants

| Feature | Basic | Performance | Extended Decryption |
|---|---|---|---|
| Build mode | Project Mode | Project Mode | Project Mode |
| FPGA target | Basys3 | Basys3 | Basys3 |
| Clock frequency | 100 MHz | 100 MHz | 100 MHz |
| Automated synthesis | Yes | Yes | Yes |
| Automated implementation | Yes | Yes | Yes |
| Timestamped reports | Yes | Yes | Yes |
| Timestamped bitstreams | Yes | Yes | Yes |
| Detailed build metadata | Basic | Extended | Extended |
| Performance Monitor | No | Yes | No |
| Two-Pass decryption wrapper | No | No | Yes |

The Extended Decryption scripts reuse the improved automation infrastructure of the Performance branch without incorporating its hardware performance-monitoring logic.

The shared target configuration and report structure support comparative analysis across the three implementation variants.

Actual Vivado versions, synthesis strategies, implementation strategies, and other relevant build settings must be checked before interpreting differences between implementation results.

## 19. Security Considerations

The Two-Pass decryption implementation depends on the Trusted Replay assumption.

The build process does not verify this assumption or establish cryptographic security.

Successful synthesis, implementation, and bitstream generation only demonstrate that the hardware design can be processed by the FPGA development tools.

Functional simulation, protocol verification, security analysis, and physical hardware testing remain separate verification activities.

## 20. Current Verification Status

| Verification Activity | Status |
|---|---|
| Build infrastructure adaptation | Completed |
| Git branch configuration | Checked |
| Vivado project names | Checked |
| RTL source lists | Checked |
| Bitstream filenames | Checked |
| Removal of Performance Monitor references | Checked |
| Vivado encryption build | Passed |
| Vivado decryption build | Passed |
| Post-route timing analysis | Completed |
| Resource utilization analysis | Completed |
| Bitstream generation | Completed |
| Physical hardware verification | Pending |

The build scripts have been adapted and their principal configuration fields have been reviewed.

Execution in Vivado is required to validate the complete build flow.

## 21. Related Documentation

- [Project Overview](../README.md)
- [RTL Architecture](../rtl/README.md)
- [Simulation and Verification](../simulation/README.md)
- [FPGA Constraints](../constraints/README.md)
- [Host Software](../software/README.md)

---

ASCON FPGA Implementations — Extended Decryption

Vivado Build Automation Documentation
