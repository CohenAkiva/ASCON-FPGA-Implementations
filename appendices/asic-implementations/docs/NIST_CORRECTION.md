# NIST SP 800-232 correction — ASIC-origin encryption

## Source and scope

The original imported RTL is preserved at [../rtl/encryption/ascon_encryption.v](../rtl/encryption/ascon_encryption.v), Git blob `a621eae5d4fd8b8546d172b779b243b6fea7df97`, from [Shlomo Abrams' upstream commit 0fa79ace](https://github.com/ShlomoAbrams/ascon/commit/0fa79acec434b78a56298d4d4f81ecf5bc80b1f7). The corrected candidate is [rtl/encryption/nist/ascon_encryption.v](../rtl/encryption/nist/ascon_encryption.v). It is a derived version prepared for Akiva's comparison, not a claim that the upstream ASIC or its two PDK implementations contain these corrections.

The same `ascon_round.v`, `tt_um_ascon.v`, SystemVerilog bench and reference vector file are used for both variants. Both cores intentionally have the same module name and ports. Compile exactly one core at a time. The original and corrected DO scripts use separate work libraries and distinct transcript names.

## Original observed simulation

Original ModelSim summary excerpt, verified against the [archived full original transcript](../reports/simulation/asic_wrapper_full_20261227_090709.txt):

```text
FINAL SUMMARY: 0 PASS, 1089 FAIL, 1089 EXECUTED; 1089 KAT vectors selected
CT mismatch cases=1056; TAG mismatch cases=1089; protocol failures=0; reset recoveries=0
ASIC WRAPPER FULL KAT SUITE FAILED
Count=1 AD=0 PT=0 FAIL CT_OK=1 TAG_OK=0
  TAG first_bad_byte=0 expected=4F9C278211BEC9316BF68F46EE8B2EC6 actual=617f752958d909fc87700c16be95b95c
```

The independently evaluated equations of the original RTL predicted the same first tag and the same aggregate CT/tag mismatch counts. CT_OK on empty plaintext is vacuous (no ciphertext bytes). Protocol success alone does not establish cryptographic correctness.

## Minimal corrections

Per [NIST SP 800-232, Appendix A](https://csrc.nist.gov/pubs/sp/800/232/final):

1. Fixed byte wiring within each 64-bit word, preserving the order of words S0 through S4. The wrapper remains in MSB-first external byte order. Convert nonce, key, padded AD/PT into internal word order; convert ciphertext and tag back. E.g. external key `000102030405060708090A0B0C0D0E0F` becomes internal concatenated words `07060504030201000F0E0D0C0B0A0908`. The conversion is an involution and involves no extra clock cycles or sequential state.
2. Change the partial/empty block padding byte from 0x80 to 0x01 *in external byte order before conversion*. Full blocks remain unpadded at this interface; the bench sends a separate empty final pad block for an aligned length.
3. Toggle S4 bit 63 (flattened state[63]) rather than state[0], for both empty AD and non-empty final AD.

The IV, round equations/constants, number of permutation rounds, FSM states/transitions, shared rate XOR, state/key registers, reset and wrapper protocol are preserved. No intended extra registers or cycles; implementation-level resource and timing effects must be measured, not assumed.

## Status

An independent equation-level calculation using these three corrections matched all 1,089 existing KAT cases. Akiva then reported the following actual local ModelSim result for the corrected candidate:

```text
FINAL SUMMARY: 1089 PASS, 0 FAIL, 1089 EXECUTED; 1089 KAT vectors selected
CT mismatch cases=0; TAG mismatch cases=0; protocol failures=0; reset recoveries=0
ALL 1089 ASIC WRAPPER KAT CASES PASSED
```

The corrected candidate was introduced in [commit 8512360a](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/commit/8512360a699b8a279876b793389d3fb2773bb903), core blob `914fb81a952eb8f63ce903ebb473d9b1a342e543` (verified present in the repository). The summary above is the user-reported simulation result; the complete corrected transcript and exact local run provenance still need archiving. The functional acceptance check passes for this suite, not an exhaustive proof or a physical FPGA result. Confirm the exact source used in each ASIC PDK and rerun both if necessary for a fair comparison; do not attribute the corrected results to the original upstream ASIC.

Run the corrected candidate:

```tcl
quit -sim
cd C:/FPGA_Projects/ASCON-FPGA-Implementations
do appendices/asic-implementations/simulation/encryption/run_asic_nist_full.do
```

Save the resulting timestamped `reports/simulation/asic_wrapper_nist_full_YYYYMMDD_HHMMSS.txt` and verify 1,089 PASS, zero FAIL, zero protocol failures and reset recoveries. This verifies only the tested encryption vectors. Physical FPGA and ASIC builds are separate later steps.
