# Host software

- [Baseline encryption KAT driver](encryption/ascon_asic_kat.py): shared Raspberry Pi 5 runner for the original uninstrumented compact wrapper on Basys3 and DE10-Lite. [Programming files, commands and report destinations](encryption/README.md). [Basys3 physical KAT](../reports/encryption/basys3/20261227_104533/hardware/README.md) passed all 1,089 vectors; [DE10-Lite physical KAT](../reports/encryption/de10-lite/20261227_113222/hardware/README.md) also passed all 1,089 vectors.
- [Separate Performance host runner](encryption/ascon_asic_kat_performance.py): GPIO KAT/cycle reports for the instrumented variant only; see [ASIC Performance](../docs/ASIC_PERFORMANCE.md). It is not needed for baseline verification.

The official Tiny Tapeout [register map](../docs/SOURCE_PROVENANCE.md) is different from Akiva's reference Basic protocol. Both drivers retain the existing BCM wiring.
