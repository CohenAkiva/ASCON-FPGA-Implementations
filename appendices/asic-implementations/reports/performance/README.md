# Measurement-only reports

Use separate directories:
- `simulation/`: ModelSim/Questa TXT and CSV from the full lockstep KAT/counter run.
- `encryption/basys3/<build-ID>/`, `encryption/de10-lite/<build-ID>/`: instrumented implementation reports and provenance from the build scripts.
- `hardware/<board>/<build-ID>/`: operator-verified TXT/CSV test logs and bitstream identifier.

No HDL, vendor implementation or physical measurement results have been generated for this variant yet. Host mock tests are not hardware results. Retain the uninstrumented baseline for area/power comparisons. Follow [ASIC Performance](../../docs/ASIC_PERFORMANCE.md).
