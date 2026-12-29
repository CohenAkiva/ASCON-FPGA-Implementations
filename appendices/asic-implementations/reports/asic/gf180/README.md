# GF180 ASIC comparison evidence

## Current corrected-source results

The corrected compact [GF180 run 52338807423](https://github.com/ShlomoAbrams/tt-ascon-gf/actions/runs/52338807423) (commit `5ec2ebb3b0f2f1e85cc05bd3f18ea7666a3235da`) and [Sky130 run 52338804588](https://github.com/ShlomoAbrams/tt-ascon-sky/actions/runs/52338804588) (commit `b50bce7ff351071dd8deb92bab7ba3db26acc8e3`) succeeded in GDS, precheck and the supplied five-case gate-level suite. All three RTL blob IDs are identical to the official corrected FPGA sources: core `42eb61d234c6c6420b6a9436ce266656dfa9f525`, round `04a43dda9dfd0ebfff16a680b05d508166f89149`, Tiny Tapeout wrapper `3f775ef6d7a89d5f2e1ed7634ed78b36d56c8533`. The supplied ASIC tests do not constitute the full 1,089-vector KAT.

The corrected layout has final slow-corner setup violations at the original target; final hold checks are clean. See the [current four-technology comparison](../../../docs/comparison/CROSS_TECHNOLOGY_COMPARISON.md) for consistent non-filler-area measurements and reference/compact metrics. The following earlier evidence is preserved as historical provenance, not the active compact benchmark.

## Historical comparison

The files in each subdirectory are the unmodified UTF-8 text outputs extracted from the corresponding public Tiny Tapeout `tt_submission` artifact. The artifact also contains GDS/OAS, netlist and SPEF; those large files remain upstream. The metric CSV and synthesis statistics are retained here for reproducibility before the original Actions artifacts expire.

| Design | Source commit | Run | Artifact | Gate-level/precheck |
|---|---|---|---|---|
| Akiva reference (VHDL adapted for GHDL/Tiny Tapeout) | `b58196f5c1264fe6df4d9f6933750617ae48020f` | [52086653255](https://github.com/ShlomoAbrams/tt-ascon-akiva-gf/actions/runs/52086653255) | [17968054118](https://github.com/ShlomoAbrams/tt-ascon-akiva-gf/actions/runs/52086653255/artifacts/17968054118) | Passed the supplied single golden-vector gate-level test and Precheck |
| Shlomo compact (historical November snapshot, **not the corrected FPGA RTL**) | `54279adb2a58f63d09980ed4f0db0c0bbf39cfd2` | [41437793127](https://github.com/ShlomoAbrams/tt-ascon-gf/actions/runs/41437793127) | [13140626741](https://github.com/ShlomoAbrams/tt-ascon-gf/actions/runs/41437793127/artifacts/13140626741) | Passed supplied five-case gate-level suite and Precheck |

The recorded PDK/flow files specify LibreLane 3.0.14, `gf180mcuD` and identical PDK revision `54435919abffb937387ec956209f9cf5fd2dfbee`. Both use a 40 ns clock period. The historical compact source uses different state/byte ordering and padding (0x80) from the corrected December RTL (0x01). These are preliminary architectural results, not a same-revision NIST KAT benchmark. Both have negative worst-corner setup slack at 25 MHz despite successful GDS runs. See the [combined comparison](../../../docs/comparison/CROSS_TECHNOLOGY_COMPARISON.md).

Sources: [reference GDS log](https://github.com/ShlomoAbrams/tt-ascon-akiva-gf/actions/runs/52086653255/job/161055553240), [compact GDS log](https://github.com/ShlomoAbrams/tt-ascon-gf/actions/runs/41437793127/job/125251842423).
