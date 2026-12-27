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
