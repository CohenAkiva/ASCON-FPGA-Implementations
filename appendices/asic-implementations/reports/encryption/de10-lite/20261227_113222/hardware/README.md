# DE10-Lite — official compact ASIC-origin baseline hardware KAT

Hardware test results provided 2026-12-29. Uninstrumented compact encryption on MAX 10 `10M50DAF484C7G`, 50 MHz nominal board oscillator, Raspberry Pi 5 GPIO hold 5 ms, upstream corrected RTL `1660c3c3c377fb716d26f594bf8e45191114b750`.

| Run | Selected / executed | Pass | Fail | Reports |
|---|---:|---:|---:|---|
| Count 529 (AD=0, PT=16) | 1 / 1 | 1 | 0 | [TXT](de10_lite_basic_count529.txt), [CSV](de10_lite_basic_count529.csv) |
| Ten-vector retry | 10 / 10 | 10 | 0 | [TXT](de10_lite_basic_10_retry.txt), [CSV](de10_lite_basic_10_retry.csv) |
| Full KAT suite | 1089 / 1089 | 1089 | 0 | [TXT](de10_lite_basic_full.txt), [CSV](de10_lite_basic_full.csv) |

All six files retained unmodified. All successful runs read reset STATUS=0x01, reserved addresses zero, no unfinished/not-started cases or interruption. The preceding ten-vector attempt reported reset STATUS=0x38 instead of 0x01 and stopped before executing any vector (0 executed; 10 not started); the subsequent retry completed after reset. Root cause is not established; original unsuccessful raw pair was not supplied. This is a reset/startup observation, not a ciphertext/tag mismatch.

## Independent audit

- Dataset LF-normalized SHA-256 `bbbc34692fe05e5fda0a3b025585622ab3e3747495e5e3655b29aae8c2a4bd33` matches the archived [KAT dataset](../../../../../verification/KAT/LWC_AEAD_KAT_128_128.txt).
- Checked all 1,089 full-suite ordered counts (1–1089), 33×33 AD/PT length pairs (0–32 bytes), all actual and expected CT/tag bytes against the original KAT records, all pass flags, and TXT/CSV count/length/summary agreement. The smoke tests were likewise verified. Zero mismatches.
- Full CSV is byte-for-byte identical to the independently audited [Basys3 baseline full CSV](../../../basys3/20261227_104533/hardware/asic_baseline_basys3_20261006_060555.csv). Full CSV SHA-256 `0bd435fc64772e627fe0c7d472f2bd77519fba744eae58ab73c7328aa6a7874f`; full TXT SHA-256 `d94a676b280eedb5cd5553fbab599c3cc1310a59d27ffd7bc85431f03d755d06`.

## Build association and limitations

Expected [automated build 20261227_113222](../build_info.txt), [archived SOF](../../../../../bitstreams/encryption/de10-lite/20261227_113222/ascon_asic_encrypt.sof) SHA-256 `2405be21f4aa0dfc20d649d53bf8bf3d1febdd4349866dcf3b4e6ff7aa707d21`. Operator screenshot shows USB-Blaster, 10M50DAF484, successful progress and a repository-relative file path with checksum 003D9A76, but the filename is truncated and the exact loaded-file SHA-256 is not recorded in the logs. The baseline does not include a readable build ID. Expected build association and functional acceptance are not proof of exact programmed binary identity. Preserve that distinction; full external timing/CDC, reset robustness and independent voltage validation remain outside this KAT result.

These are functional KATs, not performance, power or physical timing measurements. The measurement-only Performance variant remains separate.
