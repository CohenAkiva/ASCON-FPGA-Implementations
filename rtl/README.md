# ASCON RTL Architecture — Extended Decryption

**Scope:** This branch contains only the Extended Two-Pass decryption implementation and its shared dependencies. For encryption sources, simulation and Raspberry Pi tests, use [altera-basic](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/tree/46cf6f807110e810af06049d43c3e3ceb76c79d3). The prior Extended encryption artifacts remain accessible in the [historical Basys3 commit](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/tree/aa100275eaf79c1341068565ded2e8314ff31991) (where they were generated); no duplicate encryption configuration is maintained here.

**Altera port status:** The two-pass wrapper now exposes active-low `RESET_N` for KEY0; the three wrapper testbenches preserve their active-high test stimulus and invert it at the external port. The underlying decryption core and host protocol are unchanged. Altera wrapper simulation, Quartus fitting, reported internal timing checks and physical KAT verification have been completed.

## 1. Overview

This directory contains the synthesizable VHDL source files of the Extended Decryption implementation of ASCON-AEAD128.

The Extended Decryption variant builds upon the Basic reference architecture and introduces a Two-Pass authenticated-decryption mechanism at the external wrapper level.

The primary objective is to support multi-block ciphertext messages without requiring an internal plaintext buffer proportional to the total message length.

The implementation preserves the original decryption core and shared permutation architecture. Encryption is maintained in Basic.

The target platform is the Terasic DE10-Lite FPGA development board, with external control through a Raspberry Pi 5 GPIO interface.

The Extended branch maintains the decryption FPGA configuration only.

---

## 2. Directory Structure

```text
rtl/
├── README.md
├── common/
│   ├── ascon_pack.vhd
│   ├── ASCON_ROUND.vhd
│   └── ASCON_PERMUTATION.vhd
├── decryption/
│   └── ASCON_DECRYPT_TOP_LEVEL.vhd
└── interfaces/
    └── wrapper_decrypt_two_pass_draft.vhd
```

The RTL directory contains five VHDL source files organized into shared cryptographic components, algorithm-specific cores, and external communication interfaces.

---

## 3. Hardware Hierarchy

### Extended Decryption Configuration

```text
          Raspberry Pi 5
                |
            GPIO / JP1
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

The decryption core and wrapper reuse the shared definitions and utility functions provided by `ascon_pack.vhd`.

The wrapper instantiates a single reusable authenticated-decryption core.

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

## 5. Authenticated-Decryption Core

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

## 6. External FPGA Interface

The decryption wrapper exposes the following byte-oriented interface:

| Signal | Direction | Width | Description |
|---|---|---:|---|
| `CLK` | Input | 1 | FPGA system clock |
| `RESET_N` | Input | 1 | Active-low KEY0; inverted to active-high internal RESET |
| `TO_READ` | Input | 1 | External read strobe |
| `TO_WRITE` | Input | 1 | External write strobe |
| `ADDRESS` | Input | 6 | Register address |
| `DATA_IN` | Input | 8 | Host-to-FPGA data |
| `DATA_OUT` | Output | 8 | FPGA-to-host data |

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

## 7. Two-Pass Authenticated-Decryption Architecture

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

## 8. Wrapper Control and Status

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

## 9. Trusted Replay Assumption and Security Limitations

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

## 10. Clock Domain Crossing

The Raspberry Pi GPIO interface is asynchronous to the FPGA system clock.

The decryption wrapper includes:

- Two-stage synchronizers for external read and write strobes.
- Rising-edge detection of synchronized control signals.
- `ASYNC_REG` attributes on the synchronizer registers.

The address and input-data buses use a bundled-data communication approach.

The external host must maintain stable address and data values around the corresponding control strobe.

The control-strobe synchronizers alone do not guarantee complete clock-domain-crossing safety for the multi-bit buses.

External timing assumptions and physical pin assignments must be preserved when implementing and testing the GPIO interface.

---

## 11. Architectural Comparison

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

## 12. Memory and Performance Considerations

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

## 13. Compilation Order

The project uses VHDL-2008.

### Extended Decryption Configuration

Compile the following files in order:

1. `rtl/common/ascon_pack.vhd`
2. `rtl/common/ASCON_ROUND.vhd`
3. `rtl/common/ASCON_PERMUTATION.vhd`
4. `rtl/decryption/ASCON_DECRYPT_TOP_LEVEL.vhd`
5. `rtl/interfaces/wrapper_decrypt_two_pass_draft.vhd`

## 14. Verification Status

The three Altera wrapper-level ModelSim regressions were reported successful on the adapted branch. The clean-source Quartus build, internal clock timing and physical KAT campaign were completed; see [reports](../reports/README.md) for evidence and limitations.

See [reports](../reports/README.md) for release evidence. Functional verification is not comprehensive security or external GPIO timing sign-off.

---

## 15. Design Objectives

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

## 16. Related Documentation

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
**Target FPGA:** Altera MAX 10 `10M50DAF484C7G`  
**Development board:** Terasic DE10-Lite  
**Target clock:** 50 MHz  
**Git branch:** `altera-extended-decryption`  
**Reference architecture:** `altera-basic`  
**Port status:** implementation and functional hardware validation completed; see reports for timing and security limitations
