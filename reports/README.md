# Implementation and Hardware Reports — Basys3 Extended Decryption

## Encryption — reused Basic evidence

Refer to [Basic encryption implementation reports](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/tree/d49288115ff5f49844abe837b06cb3a687f7ba98/reports/encryption/20261124_163808) and [Basic hardware results](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/tree/d49288115ff5f49844abe837b06cb3a687f7ba98/reports/encryption/hardware). No duplicate encryption reports are archived in this branch. The 17 historical Extended encryption engineering reports match Basic apart from timestamp and output-path headers; all three saved encryption hardware logs match byte-for-byte. The historical Extended build and evidence can still be inspected at [the archived commit](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/tree/aa100275eaf79c1341068565ded2e8314ff31991/reports/encryption/20261201_195154).

## Extended decryption

[Vivado implementation reports — 20261201_201201](decryption/20261201_201201/)

| Metric | Result |
|---|---:|
| Slice LUTs | 2,158 |
| Slice registers | 2,446 |
| Occupied slices | 716 |
| Block RAM / DSP | 0 / 0 |
| Bonded I/O | 26 |
| Target clock | 100 MHz |
| Setup WNS / TNS | 2.595 ns / 0 ns |
| Hold WHS / THS | 0.026 ns / 0 ns |
| Estimated Fmax (from setup slack) | 135.04 MHz |
| Estimated on-chip power | 120 mW |

Timing applies only to constrained paths; estimated Fmax is not a separately validated clock and estimated power is not a physical measurement.

### Physical validation

[Full hardware report (4,290 tests)](decryption/hardware/extended_decryption_full_4290.txt), [smoke tests](decryption/hardware/extended_decryption_10_cases.txt), [boundary cases](decryption/hardware/extended_decryption_boundary.txt), [positive single-vector result](decryption/hardware/extended_decryption_positive.txt), [negative single-vector result](decryption/hardware/extended_decryption_negative.txt).

All 4,290 full-regression executions passed: 1,089 positive, 1,089 invalid-tag, 1,056 invalid-ciphertext, and 1,056 invalid-associated-data. All 3,201 negative tests suppressed plaintext; 528 positive tests exceeded 16 bytes. Trusted replay, external CDC/timing and side-channel limitations remain.

The original [complete implementation-report analysis](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/tree/aa100275eaf79c1341068565ded2e8314ff31991/reports/README.md) is retained for audit.
