# ASCON RTL Architecture — Extended Decryption

**Altera port status:** The encryption wrapper now uses active-low KEY0 (`RESET_N`). The two-pass decryption wrapper is preserved unchanged and still requires the same reset adaptation. The shared cores and architectural/security descriptions below remain useful; board-specific statements and historical results refer to Basys3. See [current DE10-Lite constraints](../constraints/README.md).

## 1. Overview

This directory contains the synthesizable VHDL source files of the Extended Decryption implementation of ASCON-AEAD128.

The Extended Decryption variant builds upon the Basic reference architecture and introduces a Two-Pass authenticated-decryption mechanism at the external wrapper level.

The primary objective is to support multi-block ciphertext messages without requiring an internal plaintext buffer proportional to the total message length.

The implementation preserves the original cryptographic cores, shared permutation architecture, and encryption wrapper.

The target platform is the Digilent Basys3 FPGA development board, with external control through a Raspberry Pi 5 GPIO interface.

Encryption and authenticated decryption are implemented as independent FPGA configurations.

---

## 2. Directory Structure

```text
rtl/
├── README.md
├── common/
│   ├── ascon_pack.vhd
│   ├── ASCON_ROUND.vhd
│   └── ASCON_PERMUTATION.vhd
├── encryption/
│   └── ASCON_TOP_LEVEL.vhd
├── decryption/
│   └── ASCON_DECRYPT_TOP_LEVEL.vhd
└── interfaces/
    ├── wrapper_encrypt.vhd
    └── wrapper_decrypt_two_pass_draft.vhd
```

The RTL directory contains seven VHDL source files organized into shared cryptographic components, algorithm-specific cores, and external communication interfaces.

---

## 3. Hardware Hierarchy

### Encryption Configuration

```text
          Raspberry Pi 5
                |
            GPIO / PMOD
                |
       wrapper_encrypt.vhd
                |
        ASCON_TOP_LEVEL
                |
        ASCON_PERMUTATION
                |
           ASCON_ROUND
```

### Extended Decryption Configuration

```text
          Raspberry Pi 5
                |
            GPIO / PMOD
                |
 wrapper_decrypt_two_pass_draft.vhd
                |
       Two-Pass Control Logic
                |
    ASCON_DECRYPT_TOP_LEVEL
                |
        ASCON_PERMUTATION
                |
           ASCON_ROUND
```

Both configurations reuse the shared definitions and utility functions provided by `ascon_pack.vhd`.

The diagrams represent two alternative FPGA configurations rather than two cryptographic cores instantiated simultaneously.

The Extended Decryption configuration uses a single decryption core for both passes.

---

## 4. Shared RTL Components

| File | Responsibility |
|---|---|
| `ascon_pack.vhd` | Shared ASCON definitions and utility functions. |
| `ASCON_ROUND.vhd` | Combinational implementation of one ASCON permutation round. |
| `ASCON_PERMUTATION.vhd` | Sequential controller for the iterative permutation engine. |

### ASCON Round Function

The ASCON permutation operates on a 320-bit internal state consisting of five 64-bit words.

Each round applies three transformations:

- **pC:** Round constant addition.
- **pS:** Nonlinear substitution.
- **pL:** Linear diffusion.

The three transformations are implemented combinationally within `ASCON_ROUND`.

### ASCON Permutation Controller

The permutation controller repeatedly applies the round function across successive clock cycles.

The architecture supports:

- Ascon-p[12]: 12 permutation rounds.
- Ascon-p[8]: 8 permutation rounds.

A single combinational round module is reused instead of instantiating all rounds in parallel.

The shared cryptographic components are unchanged relative to the Basic reference implementation.

---

## 5. Encryption Core

**File:** `encryption/ASCON_TOP_LEVEL.vhd`

The encryption core implements the ASCON authenticated-encryption procedure:

1. Initialization.
2. Associated-data processing.
3. Domain separation.
4. Plaintext processing.
5. Finalization.
6. Authentication-tag generation.

### Principal Interface

| Signal | Direction | Description |
|---|---|---|
| `CLK` | Input | System clock |
| `RESET` | Input | Reset |
| `START` | Input | Core operation request |
| `KEY(127:0)` | Input | Secret key |
| `NONCE(127:0)` | Input | Nonce |
| `DATA_IN(127:0)` | Input | Associated-data or plaintext block |
| `DATA_BYTES(4:0)` | Input | Number of valid input bytes |
| `PROCESS_AD` | Input | Associated-data processing configuration |
| `IS_LAST` | Input | Final-block indication |
| `DATA_OUT(127:0)` | Output | Ciphertext block |
| `TAG(127:0)` | Output | Authentication tag |
| `READY` | Output | Core readiness indication |
| `DONE` | Output | Transaction completion indication |

The core supports multi-block associated data and plaintext messages, including partial final blocks.

The encryption core and encryption wrapper are identical to those of the Basic implementation.

---

## 6. Authenticated-Decryption Core

**File:** `decryption/ASCON_DECRYPT_TOP_LEVEL.vhd`

The decryption core implements:

1. Initialization.
2. Associated-data processing.
3. Domain separation.
4. Ciphertext processing.
5. Finalization.
6. Authentication-tag verification.

The authentication-specific interface includes:

| Signal | Direction | Description |
|---|---|---|
| `TAG_IN(127:0)` | Input | Expected authentication tag |
| `TAG_VALID` | Output | Authentication verification result |
| `DATA_OUT(127:0)` | Output | Recovered plaintext block |

The standalone decryption core supports multi-block ciphertext processing.

However, intermediate plaintext may be generated before final authentication has been completed.

Consequently, the surrounding wrapper is responsible for controlling external plaintext accessibility.

The decryption core is unchanged relative to the Basic implementation.

---

## 7. External FPGA Interface

Both wrappers expose the following byte-oriented interface:

| Signal | Direction | Width | Description |
|---|---|---:|---|
| `CLK` | Input | 1 | FPGA system clock |
| `RESET` | Input | 1 | Reset |
| `TO_READ` | Input | 1 | External read strobe |
| `TO_WRITE` | Input | 1 | External write strobe |
| `ADDRESS` | Input | 6 | Register address |
| `DATA_IN` | Input | 8 | Host-to-FPGA data |
| `DATA_OUT` | Output | 8 | FPGA-to-host data |

### Encryption Wrapper

**File:** `interfaces/wrapper_encrypt.vhd`

The encryption wrapper provides:

- Byte-oriented GPIO communication.
- Key and nonce register management.
- Input and output data registers.
- Address decoding.
- Input-byte tracking.
- Cryptographic core operation control.
- Ciphertext and authentication-tag readback.
- External control-strobe synchronization.

### Extended Decryption Wrapper

**File:** `interfaces/wrapper_decrypt_two_pass_draft.vhd`

The Extended Decryption wrapper provides the external communication interface and implements the Two-Pass authenticated-decryption policy.

Its additional responsibilities include:

- Verification-pass control.
- Authentication-dependent authorization of the release pass.
- Reinitialization of the decryption core.
- Block-by-block plaintext release.
- Authentication and transaction status reporting.
- Suppression of plaintext readback during the verification pass.
- Defensive authentication checking at the end of the release pass.

---

## 8. Two-Pass Authenticated-Decryption Architecture

### Motivation

The Basic and Performance decryption wrappers intentionally restrict ciphertext transactions to a maximum of 16 bytes.

This restriction allows recovered plaintext to be retained internally until authentication has been completed.

For longer messages, retaining the entire plaintext would require additional storage proportional to the message length.

The Extended Decryption architecture addresses this limitation by processing the encrypted transaction twice using the same decryption core.

### Pass 1 — Verification

During the first pass:

1. The decryption core is initialized.
2. Associated data is processed.
3. All ciphertext blocks are processed.
4. The supplied authentication tag is verified.
5. External plaintext readback remains disabled.

If authentication succeeds, the wrapper records successful verification and permits a subsequent release pass.

If authentication fails, the release pass is not authorized.

### Pass 2 — Plaintext Release

Following successful verification:

1. The same decryption core is reinitialized.
2. The trusted host replays the original transaction.
3. Associated data and ciphertext are processed again.
4. Recovered plaintext becomes available block by block.
5. Authentication is checked again at the end of the transaction.

The host must retrieve each available plaintext block before submitting a subsequent block that replaces the current result.

### Conceptual Data Flow

```text
          PASS 1 — VERIFICATION

       Associated Data + Ciphertext
                    |
                    v
          ASCON Decryption Core
                    |
          Authentication Check
                    |
          +---------+---------+
          |                   |
        Valid               Invalid
          |                   |
    Authorize Pass 2     Reject release


          PASS 2 — RELEASE

          Trusted Replay of Input
                    |
                    v
          ASCON Decryption Core
                    |
                    v
          Block-by-Block Plaintext
                    |
                    v
             External Host
```

The same Two-Pass procedure is used for short and long ciphertext transactions.

The architecture does not require a separate single-pass path for short messages.

---

## 9. Wrapper Control and Status

### Principal Control Signals

| Signal | Responsibility |
|---|---|
| `verified` | Records successful verification of the first pass. |
| `release_mode` | Indicates that the wrapper is operating in the release pass. |
| `block_valid` | Indicates that a plaintext result block is available. |
| `auth_valid` | Reports successful authentication. |
| `result_valid` | Indicates availability of a result. |
| `transaction_done` | Indicates transaction completion. |
| `error_flag` | Reports detected command or authentication errors. |

Plaintext readback from the result register is permitted only when:

```text
release_mode = 1
AND verified = 1
AND block_valid = 1
```

Otherwise, plaintext-address reads return zero.

### Command Register

The command register is located at address 48.

| Command | Value | Function |
|---|---|---|
| Verification initialization | `0x01` | Begin verification pass |
| Process block | `0x02` | Submit an associated-data or ciphertext block |
| Verification initialization | `0x03` | Alternative verification-pass initialization command |
| Release initialization | `0x04` | Begin authorized release pass |

The release initialization command requires successful previous verification.

### Status Register

The status register is located at address 49.

| Bit | Meaning |
|---:|---|
| 0 | Ready |
| 1 | Result valid |
| 2 | Transaction done |
| 3 | Error |
| 4 | Authentication valid |
| 5 | Tag bank selection |
| 6 | Verification completed successfully |
| 7 | Release mode |

The number of valid output bytes is available at address 53.

The detailed host transaction sequence is part of the external software interface documentation.

---

## 10. Trusted Replay Assumption and Security Limitations

The Two-Pass architecture relies on a Trusted Replay assumption.

The external host is assumed to provide the same authenticated transaction during both passes.

The following parameters must remain identical:

- Secret key.
- Nonce.
- Associated data.
- Ciphertext.
- Authentication tag.
- Message and associated-data lengths.
- Block ordering and final-block indications.

The wrapper authorizes the release pass based on the successful authentication result of the verification pass.

However, the wrapper does not store the complete first-pass transaction or independently establish byte-for-byte equality between the two passes.

The host and the replay mechanism are therefore part of the trusted system boundary.

### Security Implications

If the replayed transaction differs from the verified transaction, plaintext derived from modified input may become externally accessible before the second authentication check is completed.

Although the implementation performs a defensive authentication check at the end of the release pass, a failed final check cannot revoke plaintext that has already been released.

Therefore:

- Successful first-pass authentication alone does not establish the authenticity of arbitrary second-pass input.
- The second authentication check is not a substitute for trusted replay.
- The implementation must not be considered secure against an adversarial or compromised replay source.
- The host must preserve the verified transaction and prevent unauthorized modification between and during the two passes.

The architecture demonstrates memory-efficient authenticated plaintext release under the stated trust assumptions.

It does not constitute a general security proof, a complete system security assessment, or a demonstration of side-channel resistance.

---

## 11. Clock Domain Crossing

The Raspberry Pi GPIO interface is asynchronous to the FPGA system clock.

Both wrappers include:

- Two-stage synchronizers for external read and write strobes.
- Rising-edge detection of synchronized control signals.
- `ASYNC_REG` attributes on the synchronizer registers.

The address and input-data buses use a bundled-data communication approach.

The external host must maintain stable address and data values around the corresponding control strobe.

The control-strobe synchronizers alone do not guarantee complete clock-domain-crossing safety for the multi-bit buses.

External timing assumptions and physical pin assignments must be preserved when implementing and testing the GPIO interface.

---

## 12. Architectural Comparison

| Feature | Basic | Performance | Extended Decryption |
|---|---|---|---|
| ASCON encryption | Supported | Supported | Supported |
| ASCON decryption core | Supported | Supported | Supported |
| Multi-block associated data | Supported | Supported | Supported |
| Multi-block encryption | Supported | Supported | Supported |
| Multi-block decryption through wrapper | Not supported | Not supported | Supported |
| Maximum ciphertext length through wrapper | 16 bytes | 16 bytes | No fixed total-length limit imposed by the wrapper |
| Decryption processing passes | One | One | Two |
| Decryption core instances per configuration | One | One | One |
| Dedicated performance monitor | No | Yes | No |
| Trusted Replay requirement | No | No | Yes |

The Extended Decryption variant is derived from Basic rather than Performance.

Dedicated performance-monitoring logic is intentionally excluded from this variant.

---

## 13. Memory and Performance Considerations

The Extended Decryption wrapper retains block-sized data registers instead of buffering the complete plaintext message.

The required plaintext storage does not increase proportionally with the total ciphertext length.

This enables multi-block authenticated-decryption transactions without a fixed message-length restriction imposed by a full-message plaintext buffer.

Practical transaction lengths remain subject to host resources, protocol correctness, and system-level constraints.

The Two-Pass architecture introduces additional processing and communication overhead:

- Repeated cryptographic initialization.
- Repeated associated-data processing.
- Repeated ciphertext processing.
- Repeated authentication processing.
- Additional host-to-FPGA communication.

The total end-to-end latency is not necessarily exactly twice that of a single-pass implementation.

Actual processing latency, throughput, resource utilization, timing, and estimated power must be established through appropriate measurements and FPGA implementation reports.

---

## 14. Compilation Order

The project uses VHDL-2008.

### Encryption Configuration

Compile the following files in order:

1. `rtl/common/ascon_pack.vhd`
2. `rtl/common/ASCON_ROUND.vhd`
3. `rtl/common/ASCON_PERMUTATION.vhd`
4. `rtl/encryption/ASCON_TOP_LEVEL.vhd`
5. `rtl/interfaces/wrapper_encrypt.vhd`

### Extended Decryption Configuration

Compile the following files in order:

1. `rtl/common/ascon_pack.vhd`
2. `rtl/common/ASCON_ROUND.vhd`
3. `rtl/common/ASCON_PERMUTATION.vhd`
4. `rtl/decryption/ASCON_DECRYPT_TOP_LEVEL.vhd`
5. `rtl/interfaces/wrapper_decrypt_two_pass_draft.vhd`

### Build Warning — Duplicate Entity Names

Both wrapper source files declare an entity named `wrapper`.

They represent alternative top-level implementations.

Encryption and decryption must therefore be compiled in separate simulation libraries or independent Vivado projects.

Only the selected wrapper should be included in each FPGA build.

---

## 15. Verification Status

The Two-Pass development and functional simulation activities have been completed by the project author.

The corresponding simulation files, reproducible execution scripts, and recorded results are being organized as part of the Extended Decryption release.

The verification scope should distinguish between:

- Cryptographic core correctness.
- Wrapper-level functional correctness.
- Multi-block ciphertext processing.
- Successful and failed authentication.
- Verification-pass plaintext suppression.
- Authorized release-pass operation.
- Trusted Replay assumptions.
- Physical FPGA and GPIO operation.

### Current Release Status

| Verification Activity | Status |
|---|---|
| Two-Pass RTL development | Completed |
| Functional simulations | Completed by project author |
| Simulation artifact organization | In progress |
| Release-specific synthesis | Passed |
| Release-specific implementation | Passed |
| Timing analysis | Completed — specified 100 MHz constraints met |
| Resource utilization analysis | Completed |
| Physical FPGA verification | Pending |
| Raspberry Pi GPIO integration testing | Pending |

Physical hardware verification will be performed when the development board becomes available.

Simulation results must not be interpreted as evidence of completed physical hardware verification or comprehensive security validation.

---

## 16. Design Objectives

The Extended Decryption implementation serves as the third architectural reference variant in this repository.

Its principal objectives are:

- Support multi-block authenticated-decryption transactions.
- Avoid plaintext storage proportional to message length.
- Reuse a single cryptographic decryption core.
- Preserve the Basic cryptographic architecture.
- Isolate the Two-Pass extension within the decryption wrapper.
- Document the Trusted Replay security assumptions.
- Enable reproducible FPGA implementation.
- Evaluate the hardware overhead of extended decryption.
- Compare architectural trade-offs across the three implementation variants.

---

## 17. Related Documentation

| Document | Purpose |
|---|---|
| [../README.md](../README.md) | Project overview and release status |
| [../simulation/](../simulation/) | Simulation workflows and verification artifacts |
| [../constraints/](../constraints/) | FPGA constraints and pin assignments |
| [../software/](../software/) | Raspberry Pi host communication software |
| [../docs/](../docs/) | Additional architecture and project documentation |
| [../verification/](../verification/) | Verification-related resources |

---

**Implementation variant:** Extended Decryption  
**Hardware description language:** VHDL-2008  
**Target FPGA:** Xilinx Artix-7 `xc7a35tcpg236-1`  
**Development board:** Digilent Basys3  
**Target clock:** 100 MHz  
**Git branch:** `extended-decryption`  
**Reference architecture:** `basys3-basic-v1.1`  
**Planned release:** `basys3-extended-decryption-v1.0`