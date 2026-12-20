# ASCON FPGA — Altera Performance Results

This archive is reserved for the DE10-Lite/MAX 10 Performance implementation.

**Status: pending.** No Quartus compilation, timing, power, or hardware KAT results have been produced for this variant on Altera yet. The validated Basys3 Performance results remain on the [performance branch](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/tree/performance/reports) and are not evidence for MAX 10.

Planned structure (directories will be created by the build and verification workflow):

```text
reports/
├── encryption/
│   ├── <build_timestamp>/
│   └── hardware/
└── decryption/
    ├── <build_timestamp>/
    └── hardware/
```

Archive the Quartus reports and build provenance with the matching SOF; save the hardware TXT/CSV results separately, including cycle counts and the actual FPGA clock frequency of 50 MHz. Review results before declaring hardware validation complete.
