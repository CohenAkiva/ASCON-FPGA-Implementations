# Encryption host software

## Baseline hardware KAT (no counters)

[ascon_asic_kat.py](ascon_asic_kat.py) is a standalone Raspberry Pi 5 GPIO runner for the official uninstrumented `tt_um_ascon` (upstream `1660c3c3c377fb716d26f594bf8e45191114b750`). It uses the existing Akiva BCM wiring with `gpiozero` and `lgpio` but implements Shlomo's shared-buffer register protocol. The original VHDL Basic driver is not interchangeable. No RTL, constraints, or FPGA rebuild is needed.

### Programming files

| Board | Archived baseline | Reset |
|---|---|---|
| Basys3 | [20261227_104533/ascon_asic_encrypt.bit](../../bitstreams/encryption/basys3/20261227_104533/ascon_asic_encrypt.bit) | BTNC |
| DE10-Lite | [20261227_113222/ascon_asic_encrypt.sof](../../bitstreams/encryption/de10-lite/20261227_113222/ascon_asic_encrypt.sof) | KEY0 |

Verify the exact file actually selected in the programmer against its [archived SHA-256](../../bitstreams/README.md), and retain a screenshot or programmer log of successful programming. Baselining is independent of the Performance measurement variant. The baseline has no readable identity register: checking reset status and reserved addresses helps detect a wrong configuration but cannot prove which file was loaded.

Copy these two files into one directory on the Raspberry Pi:

- `ascon_asic_kat.py`
- [`LWC_AEAD_KAT_128_128.txt`](../../verification/KAT/LWC_AEAD_KAT_128_128.txt)

Verify common GND, 3.3 V GPIO, correct pin directions, stable FPGA power and matching wiring. Power down both boards before changing wires. Reset the FPGA on the indicated button at the script prompt, then press Enter. Keep both devices powered throughout the run; prevent the Windows computer supplying the FPGA from sleeping. Run one, ten, then all vectors; stop and investigate any failure. Each invocation requires a fresh reset.

```bash
python3 -u ascon_asic_kat.py LWC_AEAD_KAT_128_128.txt --board basys3 --count 529 --output basys3_count529.csv
python3 -u ascon_asic_kat.py LWC_AEAD_KAT_128_128.txt --board basys3 --limit 10 --output basys3_10.csv
python3 -u ascon_asic_kat.py LWC_AEAD_KAT_128_128.txt --board basys3 --all --output basys3_full.csv
```

```bash
python3 -u ascon_asic_kat.py LWC_AEAD_KAT_128_128.txt --board de10-lite --count 529 --output de10_lite_count529.csv
python3 -u ascon_asic_kat.py LWC_AEAD_KAT_128_128.txt --board de10-lite --limit 10 --output de10_lite_10.csv
python3 -u ascon_asic_kat.py LWC_AEAD_KAT_128_128.txt --board de10-lite --all --output de10_lite_full.csv
```

Optional `--bitstream-sha256 <64-hex-digits>` records the operator-verified programming file hash; the script rejects a mismatched archived hash. Without it, the report distinguishes the expected build from an unverified actual programming file. Default GPIO hold is 5 ms; do not reduce it for the first verification. The script verifies the complete archived KAT dataset (LF-normalized SHA-256), sends the required nonce/key/AD/PT commands, compares ciphertext and tag, writes both TXT and CSV automatically, flushes each result and stops at the first failure. It refuses to overwrite existing reports; change output names for retries. Reports are functional KATs, not timing or power measurements.

Archive the TXT/CSV pairs, programming evidence and verified hash under:

- `reports/encryption/basys3/20261227_104533/hardware/`
- `reports/encryption/de10-lite/20261227_113222/hardware/`

A full hardware pass requires `FINAL SUMMARY: 1089 PASS, 0 FAIL, 1089 EXECUTED; 1089 KAT vectors selected` and `ALL 1089 KAT CASES PASSED`. [Basys3 baseline hardware reports](../../reports/encryption/basys3/20261227_104533/hardware/README.md) record full functional acceptance. [DE10-Lite baseline hardware reports](../../reports/encryption/de10-lite/20261227_113222/hardware/README.md) likewise record 1,089/1,089 pass, with independent actual CT/tag audit and exact loaded-file SHA-256 still unrecorded.

### Host-side regression

```bash
python -m unittest discover -s appendices/asic-implementations/software/tests -v
```

Five baseline host-level tests passed in the development environment: all 1,089 sequential KAT command schedules, reset/reserved-address checks, timeout, output persistence and mismatch handling. The mock supplies archived expected CT/tag, not a cryptographic calculation or FPGA measurement. See the separate Basys3 physical hardware archive above; the mock itself is not physical validation.

## Measurement-only runner (separate, not required for baseline)

[ascon_asic_kat_performance.py](ascon_asic_kat_performance.py) is the GPIO KAT/cycle runner for the separate Performance bitstream only. See [commands and register map](../../docs/ASIC_PERFORMANCE.md). Physical archives: [Basys3](../../reports/performance/hardware/basys3/20261228_151422/README.md) and [DE10-Lite](../../reports/performance/hardware/de10-lite/20261229_163458/README.md). For DE10-Lite retain all failed attempts and subsequent retries together, not merely the consolidated passing rows.
