# Scripts

- `generate_kat_vectors.py`: regenerate the SV KAT include from the unchanged reference KAT. The DO file uses the generated include and does not require Python.
- [build_basys3_encrypt.tcl](build_basys3_encrypt.tcl): fresh automated Basys3 Vivado project, verified exact official RTL/adapter/XDC, synthesis, route, 17 reports, bitstream and build metadata.

Close any open Vivado project first (save manual work), then use the Tcl Console:

```tcl
source C:/FPGA_Projects/ASCON-FPGA-Implementations/appendices/asic-implementations/scripts/build_basys3_encrypt.tcl
```

The script requires branch `main` and the reviewed source blob IDs, uses 4 jobs, creates a fresh project outside the repository under `C:/FPGA_Projects/Xilinx_Projects/automated_asic_encrypt/<build_id>/`, and preserves its source snapshot/checkpoints there. Local Git repository outputs share the same build ID:
- `reports/encryption/basys3/<build_id>/`: build_info.txt, 5 synthesis and 12 implementation reports.
- `bitstreams/encryption/basys3/<build_id>/ascon_asic_encrypt.bit`: bitstream, SHA-256 recorded in build_info.txt if available.

Electrical, timing and CDC sign-off, and hardware KAT verification, are separate. Review all reports and any *.error.txt files; the script does not commit or push. The [real Vivado run](../reports/encryption/basys3/README.md) completed and is archived. Tcl control flow was also mock-tested before the actual run.

## DE10-Lite automated build

In a Quartus Prime command prompt, from the repository root:

```cmd
quartus_sh -t appendices/asic-implementations/scripts/build_de10_lite_encrypt.tcl
```

The [script](build_de10_lite_encrypt.tcl) requires `main`, checks the exact official RTL/adapter/QSF/SDC blob IDs, and snapshots them into a fresh project outside the repository under `C:/FPGA_Projects/Altera_Projects/automated_asic_encrypt/<build_id>/`. It uses the same native 50 MHz clock and pin assignments as the manual project. Outputs:
- `reports/encryption/de10-lite/<build_id>/`: Quartus map/fit/sta/asm/flow/pin/power reports and summaries, additional timing paths, metastability, check_timing and write synchronizer timing report, console logs and build_info.txt.
- `bitstreams/encryption/de10-lite/<build_id>/ascon_asic_encrypt.sof`: SOF and its SHA-256 in build_info.txt.

TO_READ is unused; there is no read synchronizer timing report. Tcl control flow and artifact/hash handling were mock-tested before the [successful actual Quartus run](../reports/encryption/de10-lite/README.md). The initial upload omitted the two console logs because of .gitignore; the appendix now explicitly allows those two named build logs. Review reports and electrical/CDC constraints independently before hardware programming. No automatic Git commit or push.

## Measurement-only builds

Use [build_basys3_performance.tcl](build_basys3_performance.tcl) and [build_de10_lite_performance.tcl](build_de10_lite_performance.tcl) only after the Performance RTL simulation passes. These verify their own source manifests and write separate instrumented outputs. See [Performance workflow](../docs/ASIC_PERFORMANCE.md).
