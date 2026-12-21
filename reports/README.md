# Implementation and Hardware Reports — Altera Extended Decryption

## Encryption — reused Basic evidence

Refer to the [Basic Quartus build reports](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/tree/46cf6f807110e810af06049d43c3e3ceb76c79d3/reports/encryption/20261217_152102) and [Basic hardware verification logs](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/tree/46cf6f807110e810af06049d43c3e3ceb76c79d3/reports/encryption/hardware). The same sources, physical/timing assignments and KAT vectors are used here; all 1,089 full-regression encryption KAT cases passed on Altera Basic. No additional Extended encryption test run is asserted or required.

## Extended decryption — pending

No Altera Extended two-pass decryption build or hardware verification results have been generated yet. The automated decryption build creates `reports/decryption/<timestamp>/` with build metadata, Quartus reports, timing/CDC and power reports. Save hardware verification logs under `reports/decryption/hardware/`; associate each with the programmed SOF.

Historical Basys3 reports remain in [the original validated commit](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/tree/aa100275eaf79c1341068565ded2e8314ff31991/reports); they are not Altera results.
