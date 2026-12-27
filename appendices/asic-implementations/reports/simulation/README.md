# Simulation transcripts

Run `simulation/encryption/run_asic_full.do` to create a timestamped `asic_wrapper_full_YYYYMMDD_HHMMSS.txt` transcript here. Review and retain the final summary, including failure details and timeout recovery counts.

For the corrected run, use `simulation/encryption/run_asic_nist_full.do`, which writes `asic_wrapper_nist_full_YYYYMMDD_HHMMSS.txt`. Keep both variants' logs distinct. The [full original failing transcript](asic_wrapper_full_20261227_090709.txt) is archived and its summary verified. The corrected run reported 1,089 PASS, 0 FAIL; archive its generated full transcript here when available. The observed results for both variants are documented in [NIST_CORRECTION.md](../../docs/NIST_CORRECTION.md).
