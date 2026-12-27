# Separate ASIC-origin Performance RTL

The new wrappers reuse the unchanged official `rtl/common/ascon_round.v` and `rtl/encryption/ascon_core.v`. The instrumented Tiny Tapeout interface and board adapters are separate from the official sources. Select only one board-specific module `wrapper` per build. Refer to [counter semantics, file selection and tests](../../docs/ASIC_PERFORMANCE.md).
