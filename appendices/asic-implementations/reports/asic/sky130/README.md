# Sky130 ASIC comparison evidence

## Current corrected-source results

The corrected compact [GF180 run 52338807423](https://github.com/ShlomoAbrams/tt-ascon-gf/actions/runs/52338807423) (commit `5ec2ebb3b0f2f1e85cc05bd3f18ea7666a3235da`) and [Sky130 run 52338804588](https://github.com/ShlomoAbrams/tt-ascon-sky/actions/runs/52338804588) (commit `b50bce7ff351071dd8deb92bab7ba3db26acc8e3`) succeeded in GDS, precheck and the supplied five-case gate-level suite. All three RTL blob IDs are identical to the official corrected FPGA sources: core `42eb61d234c6c6420b6a9436ce266656dfa9f525`, round `04a43dda9dfd0ebfff16a680b05d508166f89149`, Tiny Tapeout wrapper `3f775ef6d7a89d5f2e1ed7634ed78b36d56c8533`. The supplied ASIC tests do not constitute the full 1,089-vector KAT.

The corrected layout has final slow-corner setup violations at the original target; final hold checks are clean. See the [current four-technology comparison](../../../docs/comparison/CROSS_TECHNOLOGY_COMPARISON.md) for consistent non-filler-area measurements and reference/compact metrics. The following earlier evidence is preserved as historical provenance, not the active compact benchmark.

## Historical comparison

Reviewed on 2026-12-28. Original full GDS, gate-level and precheck artifacts remain in Shlomo Abrams' public repositories; the values below are extracted from the linked GDS job logs (not an independent new build).

| Design | Source commit | GDS run / job | Gate-level test / precheck | Submission artifact |
|---|---|---|---|---|
| Akiva reference | `04a2cca33c4f60f194abfd94b6e4326fa8ea737e` | [52105008721](https://github.com/ShlomoAbrams/tt-ascon-akiva-sky/actions/runs/52105008721) / [161114622960](https://github.com/ShlomoAbrams/tt-ascon-akiva-sky/actions/runs/52105008721/job/161114622960) | [One official-vector test passed](https://github.com/ShlomoAbrams/tt-ascon-akiva-sky/actions/runs/52105008721/job/161151302109); precheck success | [17978698376](https://github.com/ShlomoAbrams/tt-ascon-akiva-sky/actions/runs/52105008721/artifacts/17978698376) |
| Historical Shlomo compact | `9b236ccdb6a8a64eb4300ea9a4af23ab1a005220` | [41329480381](https://github.com/ShlomoAbrams/tt-ascon-sky/actions/runs/41329480381) / [124916353074](https://github.com/ShlomoAbrams/tt-ascon-sky/actions/runs/41329480381/job/124916353074) | [Five historical cases passed](https://github.com/ShlomoAbrams/tt-ascon-sky/actions/runs/41329480381/job/124932778750); precheck success | [13094403480](https://github.com/ShlomoAbrams/tt-ascon-sky/actions/runs/41329480381/artifacts/13094403480) |

## Provenance and conditions

Both use sky130A, sky130_fd_sc_hd, PDK revision `8afc8346a57fe1ab7934ba5a6056ea8b43078e71`, LibreLane 3.0.14, 20 ns target period (50 MHz), 60% target placement density. The reference's bundled `src/project.vhdl` Git blob `4df296082f2833f3368b378ed5e1aab89f6181df` is identical in the GF180 and Sky130 commits. The historical compact files are likewise identical between those PDKs: `ascon_encryption.v` = `a621eae5d4fd8b8546d172b779b243b6fea7df97`, `ascon_round.v` = `9f82c0172f209c93a162833f8e2c60de14a38889`, `tt_um_ascon.v` = `b8cbc4440efb2b6defed6ba1f2c1045f1cda269f`. They differ from the corrected December compact FPGA RTL (including old 0x80 padding vs corrected 0x01 and byte/word ordering). Supplied gate-level tests are not the shared 1,089-vector KAT. This is historical architecture evidence, not matched-revision final functional signoff.

## Post-routing cell type report, after fill insertion

Reference GDS job timestamp 2026-12-27 13:26:28 UTC; compact 2026-11-01 18:05:35 UTC. Transcribed from final OpenROAD Cell type report; areas in µm².

| Cell class | Reference count | Reference area | Historical compact count | Historical compact area |
|---|---:|---:|---:|---:|
| Fill | 32701 | 108718.02 | 9535 | 30304.06 |
| Tap | 4399 | 5504.03 | 1577 | 1973.14 |
| Antenna | 522 | 1306.25 | 187 | 467.95 |
| Clock buffer | 345 | 4215.29 | 87 | 1229.93 |
| Timing repair buffer | 4613 | 43380.36 | 1376 | 11840.11 |
| Inverter | 116 | 435.42 | 102 | 382.87 |
| Clock inverter | 24 | 245.24 | 9 | 45.04 |
| Sequential | 2422 | 59985.03 | 601 | 15791.40 |
| Multi-input combinational | 7528 | 78630.41 | 4261 | 48839.34 |
| Total | 52670 | 302420.04 | 17735 | 110873.84 |
| Total less filler (derived) | 19969 | 193702.02 | 8200 | 80569.78 |

The derived non-filler area keeps physical support cells; this is the same exclusion convention as the archived GF180 stdcell area (not an isolated logic-core area). Rounding may affect the last decimal. Synthesis mapped cell area reported by Yosys: 136275.6992 vs 63392.0480 µm². Floorplan macro dimensions 1378.16 × 225.76 vs 508.76 × 225.76 µm; allocations 8×2 vs 3×2 TT tiles. Reference floorplan increased from 6×2 to 8×2 in the final commit to relieve routing congestion. The tile allocation is not a minimum-area sweep.

## Timing, checks and power

GDS, viewer, precheck and supplied gate-level jobs succeeded. Routing DRC, Magic DRC and LVS checks clear in both GDS logs; KLayout DRC count not reported. Both have final **setup violations** at max/min/nom_ss_100C_1v60, hold checks clean; maximum slew warnings also present. Neither layout is timing-closed at 50 MHz. Exact worst slack/Fmax not extracted here. The nominal IR report (`nom_tt_025C_1v80`) estimates 8.91 vs 2.91 mW; it is not an activity-matched measured power result.

See the [combined comparison](../../../docs/comparison/CROSS_TECHNOLOGY_COMPARISON.md).
