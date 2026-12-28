# Measurement-only reports

- [Full RTL simulation](simulation/asic_performance_20261227_151944.txt) and [cycle CSV](simulation/asic_performance_20261227_151944.csv): 1,089/1,089 KAT and counter cases PASS.
- [Basys3 instrumented build 20261228_151422](encryption/basys3/20261228_151422/build_info.txt): complete, archived bitstream SHA-256 independently verified.
- [Basys3 physical hardware KAT and counter archive](hardware/basys3/20261228_151422/README.md): 1,089/1,089 PASS; all hardware phase and total counts agree exactly with RTL simulation. Operator screenshot confirms programming from the matching project build; actual programmed-file hash not recorded.
- DE10-Lite instrumented build and physical verification pending.

Keep the measurement-only reports under these paths, separate from the uninstrumented baseline for area/power comparisons. Host mock tests are not hardware results. Follow [ASIC Performance](../../docs/ASIC_PERFORMANCE.md).
