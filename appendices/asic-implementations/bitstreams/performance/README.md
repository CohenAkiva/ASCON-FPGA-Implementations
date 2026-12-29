# Measurement-only programming files

- [Basys3 — build 20261228_151422](encryption/basys3/20261228_151422/ascon_asic_performance_encrypt.bit). Archived file SHA-256 `8bf7836a725793a2948c4ba1235a0bd6e53f5721878dc7af846a83375ccbc90c` independently matches [build metadata](../../reports/performance/encryption/basys3/20261228_151422/build_info.txt). [Physical KAT and counter reports](../../reports/performance/hardware/basys3/20261228_151422/README.md) passed all 1,089 cases; operator screenshot identifies the matching build; actual programmed-file SHA-256 remains unrecorded.
- DE10-Lite build 20261229_163458: local SOF `encryption/de10-lite/20261229_163458/ascon_asic_performance_encrypt.sof`; operator-reported SHA-256 `03330b1bf62c17ecac61e509dcc3e23b7e6c27939feb7745dd62b8a7b6c3e094`. [Physical KAT/counter archive](../../reports/performance/hardware/de10-lite/20261229_163458/README.md) covers all 1,089 distinct vectors across retries. The SOF and complete build report folder still require upload; exact loaded-file identity is not independently verified.

Use the uninstrumented files for baseline comparisons; see [workflow](../../docs/ASIC_PERFORMANCE.md).
