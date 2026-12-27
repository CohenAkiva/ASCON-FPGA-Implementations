# Host software

The Raspberry Pi 5 KAT driver will use the official Tiny Tapeout register map described in [source provenance](../docs/SOURCE_PROVENANCE.md). The existing Basic host protocol is not interchangeable. A driver for this appendix is pending.

The separate [Performance host runner](encryption/ascon_asic_kat_performance.py) uses the existing Pi wiring and compact control protocol, and saves TXT/CSV phase/cycle reports. See [ASIC Performance](../docs/ASIC_PERFORMANCE.md).
