# Source provenance and acceptance

- Author and upstream: [Shlomo Abrams/ascon](https://github.com/ShlomoAbrams/ascon).
- Official imported snapshot: [1660c3c3c377fb716d26f594bf8e45191114b750](https://github.com/ShlomoAbrams/ascon/commit/1660c3c3c377fb716d26f594bf8e45191114b750). The three RTL blobs are identical to the earlier reviewed upstream commit [4abadbb23e8b62e92faf4b0d1ed0625562b28843](https://github.com/ShlomoAbrams/ascon/commit/4abadbb23e8b62e92faf4b0d1ed0625562b28843) ("change to little endian").
- Source-sharing permission confirmed by Akiva Cohen. Preserve attribution; this import does not grant a new license or replace any applicable upstream notices.
- Exact final ASIC build revision for each PDK: confirm with Shlomo.

See [RTL manifest](../rtl/README.md) for exact Git blob IDs. The official sources are imported without edits. Relative to the previous local correction, this revision places S0 in the low 64 bits of the 320-bit state, maps external byte address 0 to buffer[7:0], and uses the NIST 0x01 pad and S4 bit 63 (state[319]). The Round equations, IV, 12/8-round scheduling, FSM, control/status map, and external byte address sequence are preserved. The core module is now `ascon_core`.

## Functional gate

Use [NIST SP 800-232](https://csrc.nist.gov/pubs/sp/800/232/final) and the immutable Basic reference [KAT dataset](../verification/KAT/LWC_AEAD_KAT_128_128.txt), Git blob `59c21f0a13209f95567a06e3f9066a38ce223a16`.

An independent packed-state equation model of the official revision matched all 1,089 reference CT/tag pairs. The [archived ModelSim transcript](../reports/simulation/asic_wrapper_shlomo_full_20261227_102249.txt) records successful local execution of [run_asic_full.do](../simulation/encryption/run_asic_full.do) with this official revision:

```text
FINAL SUMMARY: 1089 PASS, 0 FAIL, 1089 EXECUTED; 1089 KAT vectors selected
CT mismatch cases=0; TAG mismatch cases=0; protocol failures=0; reset recoveries=0
ALL 1089 ASIC WRAPPER KAT CASES PASSED
```

The archived transcript names the official revision, shows compilation of the official RTL, and contains 1,089 individual passing cases. The [Basys3 build metadata](../reports/encryption/basys3/20261227_104533/build_info.txt) records the same upstream revision and exact source blob IDs, with a clean build-start working tree. This is RTL acceptance for these vectors and an archived FPGA implementation, not a physical FPGA result or exhaustive proof. Prior local-correction and original-run transcripts are preserved in [the preceding tree](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/tree/25e4670b8fda19f10fb5f92038da38dda1a43710/appendices/asic-implementations) and must not be presented as validation of the official snapshot.

## Host protocol

- `ui_in[7:0]`: host write data; `uo_out[7:0]`: host read data.
- `uio_in[3:0]`: byte address; bit 4: bank; bit 5: tag selection; bit 6: write strobe; bit 7: unused.
- Control/status at bank 1, byte 0, tag select 0 (address 0x10). Tag read with bit 5 asserted. No separate read enable.
- Control bits: bit 0 load; bit 1 last; bits 5:2 length (0–15 on last block); bit 6 AD empty. A full aligned nonempty AD or PT requires a non-last full block followed by an empty last/pad block.
- Byte address 0 is the first external byte, now held at LSB inside the official RTL. No byte reversal is required in the host.
- Keep the existing physical wiring through the separate FPGA board adapters where possible. Do not reuse the Basic register protocol without adaptation.

## Reproducibility

Record source commit and blob IDs, local build revision/dirty state, exact tool/device, clocks, reports, bitstream/SOF hash and raw KAT logs. Retain the matching official ASIC build sources for a fair comparison.
