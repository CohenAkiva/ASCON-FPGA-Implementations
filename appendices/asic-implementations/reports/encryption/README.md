# Encryption implementation reports

- [Basys3 — build 20261227_104533](basys3/README.md): full report archive and reviewed metrics.
- [DE10-Lite — build 20261227_113222](de10-lite/README.md): main report archive and verified SOF; baseline auxiliary console logs not archived.

Both baseline hardware KAT campaigns passed all 1,089 vectors. See the hardware subdirectories of each build.

[scripts/build_basys3_encrypt.tcl](../../scripts/build_basys3_encrypt.tcl) generates the Basys3 reports and `build_info.txt` under a new timestamped build ID. Check the build status and raw reports before comparing metrics.
