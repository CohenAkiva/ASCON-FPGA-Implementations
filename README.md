# ASCON FPGA Implementations — Altera Extended Decryption

**Branch:** `altera-extended-decryption`  
**Platform:** Terasic DE10-Lite / Altera MAX 10 (10M50DAF484C7G)  
**Clock:** 50 MHz  
**Host:** Raspberry Pi 5  

## Purpose

This branch ports the Extended Decryption variant from [Basys3](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/tree/extended-decryption) to the DE10-Lite, using the already-tested board interface and Quartus workflow of [Altera Basic](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/tree/altera-basic). The cryptographic cores remain unchanged. Encryption is the Basic architecture; extended decryption uses a distinct two-pass wrapper to verify authentication before releasing plaintext in a second pass, without a message-sized plaintext buffer. The trusted host must replay the same authenticated inputs in both passes; see the [RTL security assumptions](rtl/README.md).

## Encryption reuse

The encryption core, shared RTL, wrapper, wrapper testbench, Python script and KAT vectors are byte-for-byte identical to Altera Basic; the QSF/SDC assignments are identical (only their descriptive comments differ). This branch therefore reuses the validated [Basic encryption SOF](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/blob/46cf6f807110e810af06049d43c3e3ceb76c79d3/bitstreams/encryption/20261217_152102/ascon_basic_encrypt.sof), [implementation reports](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/tree/46cf6f807110e810af06049d43c3e3ceb76c79d3/reports/encryption/20261217_152102) and [hardware results](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/tree/46cf6f807110e810af06049d43c3e3ceb76c79d3/reports/encryption/hardware) (1,089 full-regression KAT cases passed). The encryption source and build tools are retained for reproducibility. No separate Extended encryption build or hardware regression is required or claimed; new build and verification work applies to two-pass decryption only.

## Port status

| Item | Status |
|---|---|
| Shared VHDL cores and KAT vectors | Inherited unchanged |
| Encryption implementation and validation | Reused from Altera Basic; no duplicate build/test |
| DE10-Lite QSF and SDC | Reused, same assignments |
| Clock and KEY0 reset | 50 MHz, active-low RESET_N intended |
| Extended two-pass decryption wrapper | Preserved; RESET_N adaptation pending |
| Extended decryption testbenches and host scripts | Preserved; board-specific review/adaptation pending |
| Quartus Tcl build scripts | Prepared; decryption guarded until RESET_N port is adapted |
| Extended decryption simulation, Quartus builds, timing and hardware tests | Pending |

No Altera Extended two-pass decryption release or hardware test results are claimed yet. The historical Basys3 results are retained in [the original validated commit](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/tree/aa100275eaf79c1341068565ded2e8314ff31991).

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
3. Compile two-pass decryption, review fitted pin assignments and timing, and archive the decryption SOF.
4. Validate two-pass decryption on the DE10-Lite with the existing Raspberry Pi interface; save and document results.

See the [original Extended Decryption branch](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/tree/extended-decryption) for the completed Basys3 implementation and its original documentation.
