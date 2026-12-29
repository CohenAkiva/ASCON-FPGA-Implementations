# Appendix — ASIC implementation on FPGA

Encryption-only cross-platform research with Shlomo Abrams. The uninstrumented baseline uses his official corrected RTL snapshot, imported unchanged from [upstream commit 1660c3c](https://github.com/ShlomoAbrams/ascon/commit/1660c3c3c377fb716d26f594bf8e45191114b750). The earlier original and locally corrected variants, their simulation results, and the earlier planning documents remain retrievable in [Git history](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/tree/25e4670b8fda19f10fb5f92038da38dda1a43710/appendices/asic-implementations); they are not active build inputs. No existing FPGA implementation branch is changed.

## Repository organization

| Path | Purpose |
|---|---|
| [rtl/common](rtl/common) | Official Ascon round |
| [rtl/encryption](rtl/encryption) | Official compact encryption core |
| [rtl/interfaces](rtl/interfaces) | Official Tiny Tapeout wrapper and separate Basys3 adapter |
| [simulation/encryption](simulation/encryption) | Full KAT testbenches and ModelSim/Questa runners |
| [verification/KAT](verification/KAT) | Same 1,089-vector KAT dataset as Basic |
| [constraints](constraints/README.md) | Board-specific constraints |
| [scripts](scripts/README.md) | Automation and reproducibility |
| [software](software/README.md) | Host software |
| [reports](reports/README.md) | Current-source simulation/build/hardware reports |
| [bitstreams](bitstreams/README.md) | Board programming files |
| [docs](docs/README.md) | Source provenance and comparison |

## 1. Verify official source in RTL simulation

In the ModelSim/Questa Transcript:

```tcl
quit -sim
cd C:/FPGA_Projects/ASCON-FPGA-Implementations
do appendices/asic-implementations/simulation/encryption/run_asic_full.do
```

The exact same 1,089 KAT inputs and expected CT/tag values are retained. The host byte addresses and transaction protocol are unchanged even though the upstream RTL now packs byte 0 at the LSB. The report goes to `reports/simulation/asic_wrapper_shlomo_full_YYYYMMDD_HHMMSS.txt`.

An equation-level model of this official RTL matched all 1,089 KATs. The archived [official-source ModelSim transcript](reports/simulation/asic_wrapper_shlomo_full_20261227_102249.txt) confirms **1,089/1,089** passing cases, with zero ciphertext/tag mismatches, protocol failures, or reset recoveries. See [acceptance summary](docs/SOURCE_PROVENANCE.md).

## 2. Xilinx Basys3

After official RTL acceptance, follow [manual Vivado instructions](constraints/basys3/README.md) or the [automated Tcl build](scripts/README.md) and build the same corrected core, round, official Tiny Tapeout wrapper and separate Basys3 adapter. Use the reference `xc7a35tcpg236-1` and 100 MHz clock. Collect separate core and full-system figures. The [archived automated build](reports/encryption/basys3/README.md) completed at 100 MHz with positive internal setup and hold slack, zero DRC violations, and a verified bitstream hash. [Physical Basys3 baseline KAT](reports/encryption/basys3/20261227_104533/hardware/README.md) passed all 1,089 vectors with no ciphertext/tag mismatches. The complete functional KAT scope is verified; independent loaded-file readback and formal external timing/CDC sign-off are not claimed.

## 3. Altera DE10-Lite

The [MAX 10 manual build](constraints/de10-lite/README.md) and [automated build](reports/encryption/de10-lite/README.md) both completed successfully and agree on the reviewed metrics. All main reports and the verified SOF are archived; the two auxiliary console logs are not in the baseline archive and are not required for the completed functional result. [DE10-Lite physical baseline KAT](reports/encryption/de10-lite/20261227_113222/hardware/README.md) passed all 1,089 vectors using the [baseline GPIO KAT driver](software/encryption/README.md) with `--board de10-lite`; exact loaded-file SHA-256 remains unrecorded. The existing reference designs and artifacts are separate from this appendix.

See [source provenance](docs/SOURCE_PROVENANCE.md), [comparison methodology](docs/comparison/README.md) and [completed FPGA results and ASIC research questions](docs/comparison/PRELIMINARY_FPGA_RESULTS.md). The [four-technology comparison](docs/comparison/CROSS_TECHNOLOGY_COMPARISON.md) records both ASIC PDK pairs. Reference VHDL is identical between GF180 and Sky130. Both corrected compact ASIC runs use the same three official RTL blobs as the FPGA baseline and passed their supplied gate-level tests. Full shared ASIC KAT coverage and slow-corner timing closure remain separate ASIC tasks.

## 4. Baseline hardware verification

Follow the [shared Raspberry Pi 5 runner guide](software/encryption/README.md) for one-, ten- and full 1,089-vector KATs. Use the existing archived baseline bitstreams; no rebuilding or measurement counters are required. Store TXT/CSV and programming evidence under each archived build's `hardware/` directory. Five host-side mock tests pass. Both Basys3 and DE10-Lite physical baseline KATs passed 1,089/1,089; both full CSVs are byte-identical and independently validated against the KAT dataset.

## 5. Measurement-only Performance variant

A separate [ASIC-origin Performance variant](docs/ASIC_PERFORMANCE.md) adds command/core cycle counters based on Akiva's Performance design. The official round, core, uninstrumented wrapper, baseline builds and previous reports remain unchanged. Use the new measurement-only wrapper, testbench and scripts; store all measured results separately under the Performance paths. [HDL simulation](reports/performance/simulation/asic_performance_20261227_151944.txt) passed 1,089/1,089 KAT and counter tests; the [Basys3 instrumented build and full physical KAT/counter tests](reports/performance/hardware/basys3/20261228_151422/README.md) passed all 1,089 cases with exact simulation cycle agreement. The operator's Vivado screenshot identifies the programmed Basys3 Performance project build; exact programmed-file hash is not recorded. The [DE10-Lite instrumented physical KAT/counter archive](reports/performance/hardware/de10-lite/20261229_163458/README.md) covers all 1,089 distinct vectors successfully across segmented runs/retries (three initial CT mismatches subsequently passed); all reported phase/total counts agree exactly with Basys3 and RTL simulation. The [Quartus build artifacts](reports/performance/encryption/de10-lite/20261229_163458/build_info.txt) and [SOF](bitstreams/performance/encryption/de10-lite/20261229_163458/ascon_asic_performance_encrypt.sof) are archived; SOF SHA-256 independently matches build metadata. The completed KAT coverage and counter agreement establish the tested functional result; no independent programmed-file readback is claimed.
