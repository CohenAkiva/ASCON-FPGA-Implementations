# ASCON FPGA Implementations — Altera Extended Decryption

**Branch:** `altera-extended-decryption`  
**Platform:** Terasic DE10-Lite / Altera MAX 10 (10M50DAF484C7G)  
**Clock:** 50 MHz  
**Host:** Raspberry Pi 5  

## Purpose

This branch ports the Extended Decryption variant from [Basys3](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/tree/extended-decryption) to the DE10-Lite, using the already-tested board interface and Quartus workflow of [Altera Basic](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/tree/altera-basic). The cryptographic cores remain unchanged. Encryption is the Basic architecture; extended decryption uses a distinct two-pass wrapper to verify authentication before releasing plaintext in a second pass, without a message-sized plaintext buffer. The trusted host must replay the same authenticated inputs in both passes; see the [RTL security assumptions](rtl/README.md).

## Port status

| Item | Status |
|---|---|
| Shared VHDL cores and KAT vectors | Inherited unchanged |
| Encryption wrapper, wrapper testbench and Raspberry Pi script | Adapted from Altera Basic |
| DE10-Lite QSF and SDC | Reused, same assignments |
| Clock and KEY0 reset | 50 MHz, active-low RESET_N intended |
| Extended two-pass decryption wrapper | Preserved; RESET_N adaptation pending |
| Extended decryption testbenches and host scripts | Preserved; board-specific review/adaptation pending |
| Quartus Tcl build scripts | Prepared; decryption guarded until RESET_N port is adapted |
| Altera simulation, Quartus builds, timing and hardware tests | Pending |

No Altera Extended release or hardware test results are claimed yet. Basys3 artifacts and results remain in the original branch.

## Repository structure

| Directory | Contents |
|---|---|
| [rtl](rtl/README.md) | Shared cryptographic cores and encryption / two-pass decryption wrappers |
| [simulation](simulation/README.md) | Testbenches and ModelSim scripts |
| [software](software/README.md) | Raspberry Pi scripts and two-pass protocol tests |
| [constraints](constraints/README.md) | DE10-Lite device, pin and timing assignments |
| [scripts](scripts/README.md) | Quartus build Tcl scripts |
| [verification/KAT](verification/KAT) | Known-answer test vectors |
| [reports](reports/README.md) | Build and hardware report archive (pending) |
| [bitstreams](bitstreams/README.md) | SOF archive (pending) |
| [docs](docs) | Changelog and historical comparison |

## Next steps

1. Adapt the extended decryption wrapper's external reset to KEY0 (active-low).
2. Adapt corresponding wrapper testbenches and Python prompts; run the two-pass regressions.
3. Compile encryption and decryption independently, review fitted pin assignments and timing, and archive the SOF files.
4. Validate on the DE10-Lite with the existing Raspberry Pi interface; save and document results.

See the [original Extended Decryption branch](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/tree/extended-decryption) for the completed Basys3 implementation and its original documentation.
