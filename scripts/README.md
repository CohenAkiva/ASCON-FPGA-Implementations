# Vivado Build Automation — ASCON Performance

## 1. Overview

This directory contains Tcl scripts for automated synthesis, implementation, report generation, and bitstream generation of the ASCON Performance encryption and authenticated-decryption implementations.

The build methodology follows the Basic reference implementation to support consistent and reproducible engineering comparisons.

The Performance implementation additionally includes the `ASCON_PERFORMANCE_MONITOR` RTL module.

## 2. Directory Structure

```text
scripts/
├── README.md
├── build_encrypt.tcl
└── build_decrypt.tcl
```

| Script | Purpose |
|---|---|
| `build_encrypt.tcl` | Automated Performance encryption build |
| `build_decrypt.tcl` | Automated Performance authenticated-decryption build |

## 3. Build Configuration

| Parameter | Configuration |
|---|---|
| Git branch | `performance` |
| Reference implementation | `basys3-basic-v1.1` |
| Target board | Digilent Basys3 |
| FPGA family | Xilinx Artix-7 |
| FPGA part | `xc7a35tcpg236-1` |
| Reference Vivado version | 2024.1 |
| HDL | VHDL 2008 |
| Nominal clock frequency | 100 MHz |
| Clock period | 10 ns |
| Top-level entity | `wrapper` |
| Parallel build jobs | 4 |
| Performance Monitor | Included |

The configured clock frequency is a design target. Timing closure must be verified using the generated implementation reports.

## 4. RTL Source Configuration

### Common RTL Sources

Both builds include the following common files:

```text
rtl/common/
├── ascon_pack.vhd
├── ASCON_ROUND.vhd
├── ASCON_PERMUTATION.vhd
└── ASCON_PERFORMANCE_MONITOR.vhd
```

### Encryption Build

Additional RTL sources:

```text
rtl/encryption/ASCON_TOP_LEVEL.vhd
rtl/interfaces/wrapper_encrypt.vhd
```

Constraints:

```text
constraints/basys3_encrypt.xdc
```

### Decryption Build

Additional RTL sources:

```text
rtl/decryption/ASCON_DECRYPT_TOP_LEVEL.vhd
rtl/interfaces/wrapper_decrypt.vhd
```

Constraints:

```text
constraints/basys3_decrypt.xdc
```

Each build uses six VHDL source files and one XDC file.

**Important:** The encryption and decryption wrappers both define an entity named `wrapper`. They must be compiled in separate Vivado projects.

## 5. Prerequisites

Before executing the build scripts:

- Install Vivado with Artix-7 device support.
- Install Git or GitHub Desktop.
- Clone the repository.
- Check out the `performance` branch.
- Create a dedicated empty Vivado project for the selected operation.
- Select the FPGA part `xc7a35tcpg236-1`.
- Ensure that the required RTL and XDC files exist.
- Ensure sufficient disk space for implementation artifacts.

A physical Basys3 board or Raspberry Pi is not required for synthesis, implementation, report generation, or bitstream generation.

### Git Detection

The scripts first attempt to locate Git through the system PATH.

If Git is not found, they search the standard GitHub Desktop installation directory on Windows:

```text
%LOCALAPPDATA%\GitHubDesktop\app-*\resources\app\git\cmd\git.exe
```

If no compatible Git executable is found, the build stops before loading the RTL sources.

## 6. Recommended Project Organization

Keep Vivado projects outside the Git repository.

Example Windows directory structure:

```text
C:\FPGA_Projects\
├── ASCON-FPGA-Implementations\
└── ASCON_Vivado\
    ├── Basic\
    │   ├── ASCON_Basic_Encryption\
    │   └── ASCON_Basic_Decryption\
    └── Performance\
        ├── ASCON_Performance_Encryption\
        └── ASCON_Performance_Decryption\
```

This organization prevents Vivado-generated temporary files, caches, and intermediate implementation artifacts from unnecessarily increasing the repository size.

## 7. Vivado Project Creation

Create two independent RTL projects using the following settings:

| Setting | Encryption | Decryption |
|---|---|---|
| Project name | `ASCON_Performance_Encryption` | `ASCON_Performance_Decryption` |
| Project type | RTL Project | RTL Project |
| Target language | VHDL | VHDL |
| FPGA part | `xc7a35tcpg236-1` | `xc7a35tcpg236-1` |
| Initial sources | None | None |
| Initial constraints | None | None |

During project creation, select:

`Do not specify sources at this time`

The Tcl scripts automatically add the required source and constraint files.

The scripts verify the project name, FPGA part, and initial source configuration before starting the build.

## 8. Running the Build Scripts

### Encryption

Open the `ASCON_Performance_Encryption` project.

In the Vivado Tcl Console, execute:

```tcl
source "C:/FPGA_Projects/ASCON-FPGA-Implementations/scripts/build_encrypt.tcl"
```

### Decryption

Open the `ASCON_Performance_Decryption` project.

In the Vivado Tcl Console, execute:

```tcl
source "C:/FPGA_Projects/ASCON-FPGA-Implementations/scripts/build_decrypt.tcl"
```

Adjust the repository path if the repository is stored elsewhere.

Use a fresh empty project for each new execution. The scripts intentionally reject projects containing existing RTL or constraint sources to avoid accidental source mixing.

## 9. Automated Build Workflow

The scripts perform the following operations:

1. Resolve the repository root.
2. Locate the Git executable.
3. Verify the current Git branch.
4. Record the source commit and working-tree status.
5. Validate the Vivado project name and FPGA part.
6. Verify all required source files.
7. Create timestamped output directories.
8. Generate initial build metadata.
9. Preserve a local RTL and XDC source snapshot.
10. Add the snapshot sources to Vivado.
11. Configure VHDL 2008 and the top-level entity.
12. Update the compilation order.
13. Execute synthesis.
14. Generate post-synthesis reports.
15. Save a post-synthesis checkpoint.
16. Execute implementation through `route_design`.
17. Generate post-implementation reports.
18. Save a post-route checkpoint.
19. Generate the FPGA bitstream.
20. Record final build information.

### Build Flow

```text
Git Repository
      |
      v
Source Validation
      |
      v
Local Source Snapshot
      |
      v
Synthesis
      |
      +----> Synthesis Reports
      +----> post_synth.dcp
      |
      v
Implementation
      |
      +----> Implementation Reports
      +----> post_route.dcp
      |
      v
Bitstream Generation
      |
      v
Engineering Review
```

## 10. Source Snapshot Mechanism

Before loading the RTL and XDC files, the scripts copy them into a timestamped directory inside the corresponding Vivado project.

```text
build_artifacts/
└── YYYYMMDD_HHMMSS/
    ├── sources/
    │   ├── rtl/
    │   └── constraints/
    ├── post_synth.dcp
    └── post_route.dcp
```

Vivado uses these local source copies rather than directly referencing the files in the Git working directory.

This prevents subsequent Git branch changes from modifying the source files used by an existing Vivado project.

The local source snapshot should be preserved when exact build reconstruction is required.

## 11. Generated Reports

### Post-Synthesis Reports

| Report | Purpose |
|---|---|
| `synth_utilization.rpt` | Logical resource utilization |
| `synth_timing_summary.rpt` | Estimated synthesis timing |
| `synth_hierarchical_utilization.rpt` | Resource distribution by RTL hierarchy |
| `synth_timing_paths.rpt` | Estimated critical timing paths |
| `synth_control_sets.rpt` | Register control-set analysis |

### Post-Implementation Reports

| Report | Purpose |
|---|---|
| `impl_utilization.rpt` | Physical resource utilization |
| `impl_timing_summary.rpt` | Post-route timing analysis |
| `impl_drc.rpt` | Design rule checks |
| `impl_hierarchical_utilization.rpt` | Hierarchical resource utilization |
| `impl_timing_paths.rpt` | Detailed critical timing paths |
| `impl_power.rpt` | Estimated power consumption |
| `impl_clock_utilization.rpt` | Clock resource utilization |
| `impl_control_sets.rpt` | Implemented register control sets |
| `impl_io.rpt` | FPGA input/output configuration |
| `impl_cdc.rpt` | Clock-domain crossing analysis |
| `impl_methodology.rpt` | Design methodology checks |
| `impl_check_timing.rpt` | Timing constraint coverage checks |

### Build Metadata

Each build additionally generates:

```text
build_info.txt
```

The expected output is 18 report and metadata files per successful build, assuming all optional reports are generated successfully.

## 12. Report Output Locations

Reports are stored inside the Git repository:

```text
reports/
├── encryption/
│   └── YYYYMMDD_HHMMSS/
│       ├── build_info.txt
│       ├── synth_utilization.rpt
│       ├── impl_utilization.rpt
│       └── ...
└── decryption/
    └── YYYYMMDD_HHMMSS/
        ├── build_info.txt
        ├── synth_utilization.rpt
        ├── impl_utilization.rpt
        └── ...
```

Timestamped directories prevent accidental replacement of previous build results.

## 13. Bitstream Generation

The scripts generate separate FPGA programming files for encryption and decryption.

```text
bitstreams/
├── encryption/
│   └── YYYYMMDD_HHMMSS/
│       └── ascon_performance_encrypt.bit
└── decryption/
    └── YYYYMMDD_HHMMSS/
        └── ascon_performance_decrypt.bit
```

Each bitstream must be used with its corresponding Raspberry Pi software utility.

Successful bitstream generation does not independently establish functional correctness, timing closure, or successful physical hardware verification.

## 14. Design Checkpoints

Each build generates two Vivado design checkpoints:

| Checkpoint | Description |
|---|---|
| `post_synth.dcp` | Synthesized logical design |
| `post_route.dcp` | Placed and routed physical design |

These checkpoints are stored in the local Vivado project rather than in the Git repository.

They can be used for subsequent design inspection, timing analysis, resource analysis, and debugging.

## 15. Build Metadata and Reproducibility

The `build_info.txt` file records:

- Implementation variant.
- Encryption or decryption operation.
- Build timestamp.
- Git branch and source commit.
- Working-tree changes at build start.
- Vivado version.
- Project name.
- FPGA part.
- Target clock frequency.
- Top-level entity.
- VHDL standard.
- Parallel job count.
- RTL source paths.
- XDC path.
- Synthesis and implementation status.
- Bitstream location and size.
- Local source snapshot location.

A Git commit identifier alone does not guarantee exact source reproducibility when uncommitted source changes exist.

For reference releases, preserve the exact source revision and verify that the RTL and XDC files correspond to the recorded commit.

## 16. Error Handling

The scripts stop when mandatory build requirements are not satisfied.

Examples include:

- Git executable not found.
- Incorrect Git branch.
- Incorrect Vivado project name.
- Incorrect FPGA part.
- Existing project sources.
- Missing RTL or XDC files.
- Existing timestamped output directories.
- Failed synthesis or implementation.
- Failed mandatory report or bitstream generation.

Optional report failures are recorded using files with the following suffix:

```text
.rpt.error.txt
```

These files must be reviewed before declaring the report set complete.

A partially generated output directory must not be interpreted as evidence of a completed build.

## 17. Timing and Implementation Sign-Off

After implementation, review at least the following metrics:

| Metric | Meaning |
|---|---|
| WNS | Worst Negative Slack |
| TNS | Total Negative Slack |
| WHS | Worst Hold Slack |
| THS | Total Hold Slack |
| WPWS | Worst Pulse Width Slack |
| Failing endpoints | Number of endpoints violating timing requirements |
| Unconstrained paths | Paths without complete timing constraints |
| DRC violations | Physical and logical design rule violations |
| Methodology violations | Design methodology and constraint issues |

For the nominal 100 MHz clock, the target period is 10 ns.

A first-order estimated maximum clock frequency may be calculated from the post-route setup slack:

```text
Estimated_Fmax [MHz] = 1000 / (10 - WNS)
```

This estimate applies when the reported WNS corresponds to the relevant single-cycle internal clock path.

It is not a verified maximum operating frequency. Operation at a higher frequency requires new timing constraints, implementation, and verification.

### External GPIO Timing

The Raspberry Pi GPIO interface is asynchronous to the FPGA system clock.

The current XDC files do not define complete external input and output timing constraints.

Therefore, successful internal timing closure does not establish complete external interface timing coverage.

CDC reports must also be interpreted according to their actual analysis scope.

## 18. Resource Utilization Analysis

The post-implementation utilization reports provide the primary resource measurements for comparison between Basic and Performance.

Relevant metrics include:

- LUTs.
- Flip-Flops.
- Occupied Slices.
- SLICEL and SLICEM resources.
- Control Sets.
- Carry-chain resources.
- DSP blocks.
- Block RAM.
- FPGA I/O resources.

The hierarchical utilization reports support investigation of resource distribution between the wrapper, ASCON core, permutation engine, and performance monitor.

Some internal performance-monitor signals are not externally observable in the current implementation. Their associated logic may be removed during synthesis optimization.

The physical resource overhead must therefore be determined from actual implementation results.

## 19. Power Analysis

The `impl_power.rpt` file provides estimated FPGA power consumption.

Relevant categories include:

- Total on-chip power.
- Static power.
- Dynamic power.
- Clock power.
- Signal power.
- Logic power.
- I/O power.

Unless representative switching activity is explicitly supplied, the generated power report is an estimation based on Vivado's activity assumptions.

It must not be presented as measured physical board power.

## 20. Comparison with Basic

The Performance build scripts retain the principal build configuration used for the Basic reference implementation.

| Parameter | Basic | Performance |
|---|---|---|
| FPGA device | Same | Same |
| Nominal clock | 100 MHz | 100 MHz |
| Top-level entity | `wrapper` | `wrapper` |
| VHDL standard | VHDL 2008 | VHDL 2008 |
| Performance Monitor | Not included | Included |
| External GPIO mapping | Same | Same |
| Report categories | Same | Same |
| Separate encryption/decryption builds | Yes | Yes |

The relative resource overhead is calculated as:

```text
Resource_Overhead [%] =
    100 × (Performance_Resource - Basic_Resource)
    / Basic_Resource
```

The comparison should use equivalent tool versions, implementation settings, clock constraints, and report stages.

Differences may result from both RTL changes and synthesis or physical implementation optimizations.

## 21. Expected Build Artifacts

After both successful builds:

| Artifact | Encryption | Decryption | Total |
|---|---:|---:|---:|
| RTL source files per build | 6 | 6 | 12 |
| XDC files per build | 1 | 1 | 2 |
| Synthesis reports | 5 | 5 | 10 |
| Implementation reports | 12 | 12 | 24 |
| Build metadata files | 1 | 1 | 2 |
| Bitstreams | 1 | 1 | 2 |
| Local checkpoints | 2 | 2 | 4 |
| Local source snapshots | 1 | 1 | 2 |

The RTL source count includes the four common files used independently by both builds.

The expected total number of report and metadata files is 36, subject to successful generation of all optional reports.

## 22. Version Control Policy

Preserve the following artifacts in the repository:

- RTL source files.
- XDC constraints.
- Tcl build scripts.
- Python hardware verification utilities.
- Simulation testbenches and scripts.
- Reference KAT vectors.
- Selected build reports.
- Reference bitstreams.
- Project documentation.

Keep large intermediate Vivado artifacts outside the repository unless specifically required for archival purposes.

Examples include:

```text
*.dcp
*.jou
*.log
*.cache/
*.runs/
*.sim/
*.gen/
.Xil/
```

## 23. Current Build Verification Status

| Item | Status |
|---|---|
| Encryption Tcl script | Prepared |
| Decryption Tcl script | Prepared |
| RTL and XDC source paths | Verified |
| Performance Monitor source inclusion | Configured |
| Vivado project creation | Completed — archived reports |
| Encryption synthesis | Completed — archived reports |
| Encryption implementation | Completed — archived reports |
| Decryption synthesis | Completed — archived reports |
| Decryption implementation | Completed — archived reports |
| Report generation | Completed — archived reports |
| Bitstream generation | Completed — archived reports |
| Timing and DRC review | Completed — archived reports |
| Physical hardware verification | Passed — full applicable KATs |
| Basic versus Performance comparison | Completed — archived reports |

The current scripts must be executed successfully before the Performance build automation can be considered validated.

## 24. Related Documentation

- [Project Overview](../README.md)
- [RTL Architecture](../rtl/README.md)
- [Simulation and Verification](../simulation/README.md)
- [FPGA Constraints](../constraints/README.md)
- [Raspberry Pi Software](../software/README.md)
- [Implementation Reports](../reports/README.md)

---

**Project:** ASCON FPGA Implementations  
**Implementation:** Performance  
**Branch:** `performance`  
**Target board:** Digilent Basys3  
**Reference Vivado version:** 2024.1  
**Nominal clock:** 100 MHz  
**Basic reference:** `basys3-basic-v1.1`  
**Basys3 reference release:** `basys3-performance-v1.0`