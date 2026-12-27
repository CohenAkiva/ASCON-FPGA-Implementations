# Stage 3: Two-pass integration checkpoint

This package contains a revised policy controller and the previously patched decrypt core. It is **not yet** an integrated wrapper and has not been compiled/simulated.

## Critical observations from the uploaded wrapper_decrypt(9).vhd

- `WAIT_BLOCK_HIGH` sets `transaction_done` only when the core's `DONE` is observed; the decrypt core only asserts `DONE` for the final ciphertext block.
- The existing wrapper explicitly documents one-CT-block support, and does not retain non-final plaintext blocks.
- In the decrypt core, `DATA_OUT` updates at acceptance of a ciphertext block, before authentication. Never expose this output in pass 1.
- For intermediate blocks, capture core DATA_OUT only after the corresponding block operation is accepted and stable, and before starting the next block.
- The existing `wrapper` uses two-stage synchronizers for `TO_READ`/`TO_WRITE`, but does not instantiate `GPIO_HANDSHAKE`.

## Required wrapper integration (not yet implemented)

1. Add separate core reset for pass-2 reinitialization, without clearing the trusted host's key, nonce, and tag registers.
2. Add pass controller event pulses: BEGIN_TX, INIT_COMPLETE, FINAL_COMPLETE, BEGIN_REPLAY, ABORT_TX.
3. Distinguish intermediate-block completion (`READY` returns high, `DONE` low) from final completion (`DONE` high).
4. Mask every plaintext read unless pass 2 is active and the particular result block is valid.
5. Do not overwrite a result block before the host acknowledges reading it; implement per-block consumption or output ACK.
6. On authentication failure, reset, abort or illegal command, invalidate the pending output and clear authorization.
7. Lock KEY/NONCE/TAG/AD and block framing across passes under the trusted-host assumption.
8. Run KAT and negative tests before claiming functional correctness.

## Timing contract

`FINAL_COMPLETE` and `TAG_VALID` must be aligned on the same sampling edge. The revised controller samples TAG_VALID directly when FINAL_COMPLETE is high, avoiding the earlier extra-cycle VERIFY_TAG state.
