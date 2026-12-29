# Reports

- `simulation/`: official-source ModelSim/Questa full KAT logs.
- `encryption/basys3/` and `encryption/de10-lite/`: board-specific build and hardware verification archives; [Basys3 build summary](encryption/basys3/README.md), [DE10-Lite build summary](encryption/de10-lite/README.md).
- [Reference baseline](../docs/comparison/baseline.csv): existing reference architecture measurements.

[Official-source RTL simulation](simulation/asic_wrapper_shlomo_full_20261227_102249.txt) records 1,089/1,089 PASS. Both FPGA automated builds and their principal reports are archived. [Basys3 baseline physical KAT](encryption/basys3/20261227_104533/hardware/README.md) passed 1,089/1,089; independent programmed-file readback is not recorded. [DE10-Lite baseline physical KAT](encryption/de10-lite/20261227_113222/hardware/README.md) passed 1,089/1,089, independently audited against the KAT dataset; exact loaded-file SHA-256 remains unrecorded. The baseline's two auxiliary console logs are not archived; the required implementation reports and hardware KAT results are present. Archive baseline hardware TXT/CSV pairs and programming evidence in `encryption/basys3/20261227_104533/hardware/` and `encryption/de10-lite/20261227_113222/hardware/` using the [baseline KAT runner](../software/encryption/README.md). Earlier variant results remain in Git history, not in current benchmark folders.

The separate [Performance reports](performance/README.md) archive measurement-only simulation/build/hardware results. Do not mix these with official uninstrumented area/power reports.
