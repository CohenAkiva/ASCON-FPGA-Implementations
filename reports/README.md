# Implementation and Hardware Reports — Altera Extended Decryption

## Encryption — reused Basic evidence

Refer to [Basic encryption implementation reports](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/tree/46cf6f807110e810af06049d43c3e3ceb76c79d3/reports/encryption/20261217_152102) and [Basic hardware results](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/tree/46cf6f807110e810af06049d43c3e3ceb76c79d3/reports/encryption/hardware). No duplicate encryption reports are archived in this branch. No new independent Extended encryption build or tests were performed.

## Extended decryption

No Altera Extended decryption build or hardware results have been generated yet. The build creates `reports/decryption/<timestamp>/` with source metadata, synthesis, fitting, timing/CDC and power reports. Archive hardware KAT reports under `reports/decryption/hardware/` and associate them with the actual SOF and source commit. Review unconstrained paths and electrical/interface/reset requirements separately. Basys3 verification is historical only.
