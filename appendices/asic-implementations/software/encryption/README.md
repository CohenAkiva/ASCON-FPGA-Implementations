# Encryption host software

The original uninstrumented wrapper uses its own host protocol; the separate Performance driver below is for the measurement variant. The official Verilog wrapper uses a different register protocol from the reference VHDL wrapper.

## Measurement-only runner

[ascon_asic_kat_performance.py](ascon_asic_kat_performance.py) is the GPIO KAT/cycle runner for the separate Performance bitstream only. Select `--board basys3` or `--board de10-lite`; see [commands and register map](../../docs/ASIC_PERFORMANCE.md). The uninstrumented wrapper is still separate.
