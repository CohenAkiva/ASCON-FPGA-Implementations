# ASCON stage 3/4 — RTL development snapshot

**Status: uncompiled, unsimulated prototypes. NOT approved for synthesis/hardware.**

Files:
- `ASCON_TWO_PASS_CONTROLLER.vhd` — revised pass policy; output authorization persists through COMPLETE.
- `wrapper_decrypt_two_pass.vhd` — block-by-block decrypt wrapper with GPIO handshake, replay, ACK_RESULT.
- `ASCON_UNIFIED_WRAPPER.vhd` — structural mode selector only. It does **not** yet share KEY/NONCE registers or provide a unified command protocol.

## Placement
- `rtl/common/ASCON_TWO_PASS_CONTROLLER.vhd`
- `rtl/interfaces/wrapper_decrypt_two_pass.vhd`
- `rtl/interfaces/ASCON_UNIFIED_WRAPPER.vhd`

## Required existing dependencies
- `ascon_pack.vhd`
- `ASCON_ROUND.vhd`
- `ASCON_PERMUTATION.vhd`
- `ASCON_DECRYPT_TOP_LEVEL.vhd` (patched version from prior stage)
- `ASCON_TOP_LEVEL.vhd`
- `GPIO_HANDSHAKE.vhd`
- `ASCON_PERFORMANCE_MONITOR.vhd` (needed by encryption wrapper)
- `wrapper_encrypt_handshake.vhd`

## Commands in decrypt wrapper (address decimal 48)
- `01` start PASS 1, requires complete KEY/NONCE/TAG
- `02` process next AD or CT block
- `03` start PASS 2 when replay required
- `04` abort/reset core and policy
- `05` ACK_RESULT, releases current result register

## Other addresses
- 0..15: KEY write, plaintext read
- 16..31: NONCE write
- 32..47: input block or expected TAG write, selected by TAG_BANK
- 49 STATUS bits: 0 idle/core ready; 1 result valid; 2 transaction complete;
  3 replay required; 4 pass2 active; 5 auth failed; 6 error; 7 core processing
- 50 DATA_BYTES (0..16)
- 51 flags bit0 IS_AD bit1 IS_LAST
- 52 HAS_AD (bit0)
- 53 RESULT_BYTES read
- 62 TAG_BANK (0 input, 1 TAG)

## Host contract
- Hold GPIO address and data stable from before request assertion until ACK.
- Deassert request and wait for ACK low before next request.
- Write TAG before PASS 1; never modify KEY/NONCE/TAG until transaction ends.
- Replay the same AD and ciphertext blocks in the same order and with the same lengths.
- In PASS 2 read each result before ACK_RESULT and submitting another block.
- Read only RESULT_BYTES valid bytes.
- Mode selection for structural unified prototype requires RESET.

## Known gaps / cautions
1. The unified wrapper currently selects two independent wrappers and does not yet have
   common key/nonce storage. It is a scaffold, not the promised final unified architecture.
2. The decryption core exposes tentative plaintext internally; the wrapper masks reads in PASS 1.
3. The host is trusted to replay identical input. Malicious replay is outside the threat model.
4. The wrapper does not yet enforce full input byte masks for each block. It relies on DATA_BYTES
   and the trusted host writing every valid byte.
5. The controller does not independently compare pass-2 TAG to pass-1 TAG; pass-2 core checks
   the same expected tag. The host is trusted and must not change inputs.
6. There is no compiled or KAT-tested evidence yet. Before use, run compilation, functional
   simulation, negative cases, and GPIO backpressure tests.
7. The pass-2 final result is available while the core is finalizing. With a trusted host,
   this follows the accepted threat model; a stricter policy would buffer it until pass-2 TAG.
8. Abort during busy work resets the core and policy. Concurrent command/write races
   must be stress-tested in simulation.
