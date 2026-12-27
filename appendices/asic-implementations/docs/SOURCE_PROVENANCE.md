# Source manifest and functional acceptance

## Candidate upstream revision

- Author/repository: Shlomo Abrams — [ascon](https://github.com/ShlomoAbrams/ascon)
- Observed main commit: [0fa79acec434b78a56298d4d4f81ecf5bc80b1f7](https://github.com/ShlomoAbrams/ascon/commit/0fa79acec434b78a56298d4d4f81ecf5bc80b1f7)
- Final ASIC golden revision: **pending confirmation by Shlomo** (obtain exact RTL commits or source hashes for both PDK builds).
- The three original Verilog files were copied unchanged after Akiva confirmed collaborator permission to share them. The upstream root did not show an explicit license; this import does not grant a new license or replace any applicable third-party notices. Confirm the exact final ASIC build source independently.

| Source | Role |
|---|---|
| [rtl/ascon_round.v](https://github.com/ShlomoAbrams/ascon/blob/0fa79acec434b78a56298d4d4f81ecf5bc80b1f7/rtl/ascon_round.v) | Combinational full-state round |
| [rtl/ascon_encryption.v](https://github.com/ShlomoAbrams/ascon/blob/0fa79acec434b78a56298d4d4f81ecf5bc80b1f7/rtl/ascon_encryption.v) | AEAD FSM, 320-bit state, round counter, 128-bit key, shared rate XOR |
| [rtl/tt_um_ascon.v](https://github.com/ShlomoAbrams/ascon/blob/0fa79acec434b78a56298d4d4f81ecf5bc80b1f7/rtl/tt_um_ascon.v) | 128-bit shared host buffer, status and control |
| [cocotb/tb_tt_um_ascon.v](https://github.com/ShlomoAbrams/ascon/blob/0fa79acec434b78a56298d4d4f81ecf5bc80b1f7/cocotb/tb_tt_um_ascon.v) | Existing wrapper testbench; not an independent standard validation |
| [cocotb/ascon.py](https://github.com/ShlomoAbrams/ascon/blob/0fa79acec434b78a56298d4d4f81ecf5bc80b1f7/cocotb/ascon.py) | Software reference; cross-check against the project's fixed KAT dataset |
| [rpi/rpi_test.py](https://github.com/ShlomoAbrams/ascon/blob/0fa79acec434b78a56298d4d4f81ecf5bc80b1f7/rpi/rpi_test.py) | Host protocol example; adapt GPIO backend and pin map for Raspberry Pi 5 |
| [fpga/rtl/basys3_ascon_top.v](https://github.com/ShlomoAbrams/ascon/blob/0fa79acec434b78a56298d4d4f81ecf5bc80b1f7/fpga/rtl/basys3_ascon_top.v) | Existing Basys 3 proof-of-concept adapter; includes 12.5 MHz clock divider and LEDs |
| [fpga/constraints/basys3_ascon.xdc](https://github.com/ShlomoAbrams/ascon/blob/0fa79acec434b78a56298d4d4f81ecf5bc80b1f7/fpga/constraints/basys3_ascon.xdc) | Upstream board pin assignment; differs from the existing reference control pin mapping |
| [docs/mocast_2027_paper_plan.md](https://github.com/ShlomoAbrams/ascon/blob/0fa79acec434b78a56298d4d4f81ecf5bc80b1f7/docs/mocast_2027_paper_plan.md) | Upstream research plan |

The current RTL implements a 320-bit combinational round, with 64 parallel five-bit S-box positions logically evaluated per round, and reuses that round for p12 and p8. The upstream README also describes an earlier serial proposal; do not treat that proposal as the current RTL.

## Imported RTL provenance

| Local file | Original Git blob SHA |
|---|---|
| [rtl/common/ascon_round.v](../rtl/common/ascon_round.v) | `9f82c0172f209c93a162833f8e2c60de14a38889` |
| [rtl/encryption/ascon_encryption.v](../rtl/encryption/ascon_encryption.v) | `a621eae5d4fd8b8546d172b779b243b6fea7df97` |
| [rtl/interfaces/tt_um_ascon.v](../rtl/interfaces/tt_um_ascon.v) | `b8cbc4440efb2b6defed6ba1f2c1045f1cda269f` |

## Protocol derived from the current RTL

- `ui_in[7:0]`: host write data; `uo_out[7:0]`: host read data.
- `uio_in[3:0]`: byte address; bit 4: bank; bit 5: tag selection; bit 6: write strobe; bit 7: unused.
- Control/status at bank 1, byte 0, tag select 0 (address 0x10). Tag read with bit 5 asserted. No separate read enable in the candidate RTL.
- Control bits: bit 0 load; bit 1 last; bits 5:2 length (0–15 on last block); bit 6 AD empty. A full aligned message requires a non-last full block followed by an empty last/pad block.
- Actual upstream RTL takes priority over older README register tables.
- On FPGA use the already validated local GPIO pin assignment where possible. Do not assume the existing Python transaction protocol is interchangeable.

## Functional acceptance gate (preliminary)

Both implementations must implement the same [NIST SP 800-232](https://csrc.nist.gov/pubs/sp/800/232/final) Ascon-AEAD128 and pass the same fixed [reference KAT dataset](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/blob/d49288115ff5f49844abe837b06cb3a687f7ba98/verification/KAT/LWC_AEAD_KAT_128_128.txt).

Inspect external/internal byte conversion, partial-block padding (0x01 in the NIST byte-oriented representation), domain separation (S4 XOR 0x8000000000000000), and full-block handling. The candidate RTL directly loads MSB-ordered words, uses 0x80 padding and toggles state[0]; this requires review against the standard. The IV and full-round equations alone are not sufficient to establish interoperability.

Preliminary equation-level cross-check, not an RTL simulator or a hardware run:

| KAT | Expected tag (reference dataset) | Tag from equation model of current RTL conventions |
|---|---|---|
| 1 (empty AD and PT) | 4F9C278211BEC9316BF68F46EE8B2EC6 | 617F752958D909FC87700C16BE95B95C |
| 2 (one-byte AD, empty PT) | CCCB674FE18A09A285D6AB11B35675C0 | 034E98B8FE3125084410FE491D600CAD |

The original local ModelSim run confirmed the predicted first tag exactly, and the reported summary matched the model's mismatch counts. See [NIST correction](NIST_CORRECTION.md) for the observed and predicted results, the separate corrected RTL candidate and its passing full KAT simulation. Freeze the agreed corrected revision if necessary and rerun the relevant ASIC and FPGA builds. Do not modify the upstream source silently or claim new results before verification.

## Required dataset and test sequence

The full `tb_asic_wrapper_full.sv` and `run_asic_full.do` have now been prepared under [simulation/encryption](../simulation/encryption); the original simulation completed with 0/1,089 PASS (user-reported); the subsequent corrected candidate run reported 1,089/1,089 PASS, zero failures/mismatches/timeouts (full corrected transcript pending archive). All expected vector calls were cross-checked against the exact original KAT file and VHDL testbench.

- Run a known-answer vector with empty AD/PT, one-byte data, partial 15-byte blocks, 16-byte aligned blocks, 17-byte blocks, and multi-block 32-byte cases.
- Run all 1,089 encryption KATs, comparing both ciphertext and tag.
- Check repeated transactions without reset and the documented input/output handshake.
- Record simulation transcript, KAT file hash, source commit/hash, vector count, and failure details.
