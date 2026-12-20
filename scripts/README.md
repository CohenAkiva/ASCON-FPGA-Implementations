# Quartus Build Automation — Performance (Altera MAX 10)

## Requirements

- Quartus Prime Lite 25.1std.0 Build 1129 with MAX 10 support.
- Git available in the command-line environment.
- Repository checked out on `altera-performance`.
- Write access to the repository's reports and bitstreams directories and its sibling `Altera_Projects` directory.

Both builds target `10M50DAF484C7G`, top entity `wrapper`, a 50 MHz board clock, and onboard KEY0 reset via the active-low `RESET_N` input. Each script creates a separate fresh project; an existing Quartus GUI project is not required.

## Scripts and inputs

| Script | Core | Wrapper | Constraints |
|---|---|---|---|
| `build_encrypt.tcl` | `rtl/encryption/ASCON_TOP_LEVEL.vhd` | `rtl/interfaces/wrapper_encrypt.vhd` | `constraints/de10_lite_encrypt.qsf`, `constraints/de10_lite_encrypt.sdc` |
| `build_decrypt.tcl` | `rtl/decryption/ASCON_DECRYPT_TOP_LEVEL.vhd` | `rtl/interfaces/wrapper_decrypt.vhd` | `constraints/de10_lite_decrypt.qsf`, `constraints/de10_lite_decrypt.sdc` |

Both scripts load the shared files `rtl/common/ascon_pack.vhd`, `ASCON_ROUND.vhd`, `ASCON_PERMUTATION.vhd`, and `rtl/common/ASCON_PERFORMANCE_MONITOR.vhd` before the core and wrapper. The performance monitor and all other RTL inputs are preserved from the Performance variant. Both wrappers declare the same entity name, so encryption and decryption require separate projects. Each QSF template does not contain absolute source paths or a project-specific SDC assignment; each build script supplies those assignments from its source snapshot.

## Running a build

In Windows Command Prompt:

```cmd
cd /d C:\FPGA_Projects\ASCON-FPGA-Implementations
git branch --show-current
git status --short
quartus_sh --version
git --version
quartus_sh -t scripts/build_encrypt.tcl

REM Commit or archive the intended encryption outputs first if a clean-source
REM decryption reference is required; verify git status --short is empty.
REM For the independent decryption build:
quartus_sh -t scripts/build_decrypt.tcl
```

Prefer committing the intended build inputs before generating a reference build. Each script checks the branch, source-file existence, target device and top entity. It records but does not reject a dirty working tree.

### Quartus or Git not found

If Quartus is installed in the project author's directory, add it to the current CMD session:

```cmd
set "PATH=C:\altera_lite\25.1std\quartus\bin64;%PATH%"
quartus_sh --version
```

If GitHub Desktop is installed but Git is not found, locate its Git executable:

```cmd
where /r "%LOCALAPPDATA%\GitHubDesktop" git.exe
```

For the author's installation, the matching directory was:

```cmd
set "PATH=%LOCALAPPDATA%\GitHubDesktop\app-4.0.0\resources\app\git\cmd;%PATH%"
git --version
```

Adjust version and paths to the actual installation. These commands affect only the current CMD session.

## Automated flow

1. Validate the branch and required input files.
2. Record the Git commit, working-tree status, Quartus version, device and target clock in `build_info.txt`.
3. Create timestamped output directories and copy the exact RTL and constraint inputs into a local `sources/` snapshot.
4. Create the Quartus project/revision `wrapper`, source the QSF template, add the VHDL and SDC, and export assignments.
5. Execute full compilation (Analysis & Synthesis, Fitter, Assembler and Timing Analyzer).
6. Execute Power Analyzer separately and save its console log.
7. Run the generated `extra_timing.tcl` against the fitted design to report the ten worst setup paths, metastability, timing coverage, and the write/read synchronizer paths.
8. Copy generated report, summary, suppressed-message, pin and error files and the SOF into the repository.
9. Verify the expected files exist and record command success/failure.

The standalone extra timing commands use the timing netlist's default corner; consult the native multicorner STA report for corner-specific sign-off. The script does not run functional simulation, program the board, generate a permanent flash image, make Git commits, push changes, or calculate file hashes.

## Output layout

```text
ASCON-FPGA-Implementations/
    reports/encryption/<YYYYMMDD_HHMMSS>/
        build_info.txt
        wrapper.map.rpt
        wrapper.fit.rpt
        wrapper.sta.rpt
        ...
    reports/decryption/<YYYYMMDD_HHMMSS>/
        (same report set)
    bitstreams/encryption/<YYYYMMDD_HHMMSS>/
        ascon_performance_encrypt.sof
    bitstreams/decryption/<YYYYMMDD_HHMMSS>/
        ascon_performance_decrypt.sof

Altera_Projects/automated_performance_encrypt/<YYYYMMDD_HHMMSS>/
    wrapper.qpf
    wrapper.qsf
    extra_timing.tcl
    sources/
    output_files/
    db/
    incremental_db/
Altera_Projects/automated_performance_decrypt/<YYYYMMDD_HHMMSS>/
    (same project and snapshot layout)
```

The reports, bitstream and local project directories share the same build ID (reports and bitstreams are within the ASCON repository; the Quartus working project is in its sibling directory). Retain selected reports and SOFs in Git and preserve local source snapshots and Quartus databases locally. No automatic Git commit is performed.

## Acceptance and troubleshooting

**Status: both automated reference builds completed successfully (2026-12-20).** Encryption: `20261220_162028`; decryption: `20261220_162618`. Both started with clean working trees and completed report and SOF generation. See the linked results for source commits, values and verification limits. Manual Quartus exercises were completed in independent projects outside the repository. Both reproduced the automatic build's post-fit LE/register counts, Fmax, CLK slack and total/core/I/O power estimates. Only the original automatic reference archives are retained; equality of summary metrics does not establish byte-identical SOFs.

Check the final message, `build_info.txt`, console logs and any `*.error.txt` files. Review Fitter pin assignments, timing summaries at all required corners, unconstrained paths, CDC findings, electrical warnings and power confidence. A file's existence or a successful command is not proof of timing, CDC or electrical sign-off.

If the script fails, retain its logs and generated project for diagnosis. Re-run with a fresh timestamp after correcting the cause. Do not overwrite reference artifacts. Retain obsolete artifacts in Git history or separate local archives rather than duplicating them in the active tree. The reported functional hardware regressions have passed on the automatic reference images; further electrical and CDC sign-off remains outside the completed scope.

See [reference results](../reports/README.md) and [bitstream documentation](../bitstreams/README.md).
