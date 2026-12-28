# Host software

- [Baseline encryption KAT driver](encryption/ascon_asic_kat.py): shared Raspberry Pi 5 runner for the original uninstrumented compact wrapper on Basys3 and DE10-Lite. [Programming files, commands and report destinations](encryption/README.md). Physical tests are pending.
- [Separate Performance host runner](encryption/ascon_asic_kat_performance.py): GPIO KAT/cycle reports for the instrumented variant only; see [ASIC Performance](../docs/ASIC_PERFORMANCE.md). It is not needed for baseline verification.

The official Tiny Tapeout [register map](../docs/SOURCE_PROVENANCE.md) is different from Akiva's reference Basic protocol. Both drivers retain the existing BCM wiring.
