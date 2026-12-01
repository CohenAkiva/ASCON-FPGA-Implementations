# ASCON FPGA Implementations — Hardware Architecture

## 1. Introduction

This document describes the cryptographic and digital hardware architecture underlying the ASCON FPGA implementation variants.

The architecture is organized into several functional layers, ranging from combinational cryptographic transformations to FPGA transaction management and external hardware-software communication.

The Basic, Performance, and Extended Decryption implementations share the same fundamental cryptographic architecture while introducing different control and measurement capabilities.

---

## 2. Cryptographic Parameters

The implemented authenticated-encryption algorithm is Ascon-AEAD128, based on the NIST-standardized Ascon architecture.

| Parameter | Value |
|---|---:|
| Secret key | 128 bits |
| Nonce | 128 bits |
| Authentication tag | 128 bits |
| Internal state | 320 bits |
| Rate | 128 bits |
| Capacity | 192 bits |
| State words | 5 |
| Word width | 64 bits |
| Initialization permutation | 12 rounds |
| Intermediate permutation | 8 rounds |
| Finalization permutation | 12 rounds |

Authenticated Encryption with Associated Data (AEAD) provides confidentiality for the plaintext and authentication of both the encrypted message and the associated data.

Associated data is authenticated but is not encrypted.

The encryption operation receives a key, nonce, associated data, and plaintext, and produces ciphertext and an authentication tag.

The decryption operation receives a key, nonce, associated data, ciphertext, and authentication tag, and determines whether the authenticated transaction is valid.

The external release of decrypted plaintext depends on the authentication and transaction-control architecture.

---

## 3. System Architecture

The complete system consists of a software-controlled FPGA cryptographic accelerator.

    +----------------------------------------+
    |           Raspberry Pi 5               |
    |                                        |
    |  Python Application                    |
    |  KAT Parser                            |
    |  Transaction Controller                |
    |  Verification and Result Comparison    |
    +-------------------+--------------------+
                        |
                   GPIO / PMOD
                        |
    +-------------------v--------------------+
    |             Basys 3 FPGA               |
    |                                        |
    |  +----------------------------------+  |
    |  |          FPGA Wrapper            |  |
    |  | Registers, CDC, Transaction FSM  |  |
    |  +----------------+-----------------+  |
    |                   |                    |
    |  +----------------v-----------------+  |
    |  |    Encryption / Decryption Core  |  |
    |  |    AEAD Control and State        |  |
    |  +----------------+-----------------+  |
    |                   |                    |
    |  +----------------v-----------------+  |
    |  |       ASCON_PERMUTATION          |  |
    |  |       Iterative Round Engine     |  |
    |  +----------------+-----------------+  |
    |                   |                    |
    |  +----------------v-----------------+  |
    |  |          ASCON_ROUND             |  |
    |  |          pC -> pS -> pL          |  |
    |  +----------------------------------+  |
    +----------------------------------------+

The encryption and decryption cores shown in this diagram represent alternative FPGA builds.

They are not currently instantiated together as a unified encryption/decryption accelerator.

---

## 4. RTL Module Hierarchy

| Module | Architecture Type | Responsibility |
|---|---|---|
| `ascon_pack` | VHDL package | Data conversion, padding, and supporting functions |
| `ASCON_ROUND` | Combinational | Single permutation round |
| `ASCON_PERMUTATION` | Sequential and combinational | Iterative permutation execution |
| `ASCON_TOP_LEVEL` | Sequential control and datapath | Authenticated encryption |
| `ASCON_DECRYPT_TOP_LEVEL` | Sequential control and datapath | Authenticated decryption |
| `wrapper` | Sequential control and interface | FPGA communication and transaction management |
| `ASCON_PERFORMANCE_MONITOR` | Sequential | Performance measurement in the Performance variant |

The architecture separates reusable cryptographic logic from algorithm-level control and board-specific communication.

This separation supports verification, architectural comparison, and future FPGA portability.

---

## 5. Internal State Representation

The ASCON cryptographic state contains 320 bits organized into five 64-bit words:

    S = (S0, S1, S2, S3, S4)

The implemented VHDL representation uses the following mapping:

| State Word | VHDL Bit Range | Width |
|---|---|---:|
| S0 | 63 downto 0 | 64 bits |
| S1 | 127 downto 64 | 64 bits |
| S2 | 191 downto 128 | 64 bits |
| S3 | 255 downto 192 | 64 bits |
| S4 | 319 downto 256 | 64 bits |

The state is divided into a rate and a capacity.

    +--------+--------+--------+--------+--------+
    |   S0   |   S1   |   S2   |   S3   |   S4   |
    | 64 bit | 64 bit | 64 bit | 64 bit | 64 bit |
    +--------+--------+--------+--------+--------+
    |    Rate 128     |      Capacity 192       |
    +-----------------+--------------------------+

The rate is used for associated-data and message processing.

The capacity is not directly exposed as the external message output.

The complete 320-bit state is transformed during each permutation round.

---

## 6. ASCON Round Architecture

### 6.1 Overview

The `ASCON_ROUND` module implements a single combinational permutation round.

Each round consists of three consecutive transformations:

    Input State
         |
         v
    +---------+
    |   pC    |  Round Constant Addition
    +---------+
         |
         v
    +---------+
    |   pS    |  Nonlinear Substitution
    +---------+
         |
         v
    +---------+
    |   pL    |  Linear Diffusion
    +---------+
         |
         v
    Output State

The complete transformation is:

    Round(S) = pL(pS(pC(S)))

The round module does not contain a clock, internal state registers, or a finite-state machine.

Its outputs are determined by its current inputs and combinational propagation delays.

### 6.2 Module Interface

| Port | Direction | Width | Description |
|---|---|---:|---|
| `ROUND_CONST` | Input | 8 bits | Round constant |
| `S0_in` through `S4_in` | Input | 5 x 64 bits | Input state words |
| `S0_out` through `S4_out` | Output | 5 x 64 bits | Transformed state words |

### 6.3 Constant Addition — pC

The round constant is XORed into the eight least significant bits of S2.

    S2[7:0] = S2[7:0] XOR ROUND_CONST

The remaining state bits are unchanged during this transformation.

Round constants differentiate successive permutation rounds.

### 6.4 Nonlinear Substitution — pS

The substitution layer implements a nonlinear five-bit S-box.

For each bit position j, the S-box receives one bit from each of the five state words:

    S-box input = (S0[j], S1[j], S2[j], S3[j], S4[j])

The transformation is applied to all 64 bit positions.

    S0:  s0[63] ... s0[2] s0[1] s0[0]
    S1:  s1[63] ... s1[2] s1[1] s1[0]
    S2:  s2[63] ... s2[2] s2[1] s2[0]
    S3:  s3[63] ... s3[2] s3[1] s3[0]
    S4:  s4[63] ... s4[2] s4[1] s4[0]
           |           |     |     |
         S-box       S-box S-box S-box

The VHDL implementation uses bitwise operations on 64-bit vectors.

Consequently, the 64 S-box transformations are expressed as parallel combinational operations rather than sequentially evaluated S-box instances.

The implemented Boolean structure consists of:

1. Initial affine mixing.
2. Nonlinear terms using XOR, AND, and NOT operations.
3. Final affine mixing and inversion.

The nonlinear substitution layer provides the nonlinear transformation required by the cryptographic permutation.

### 6.5 Linear Diffusion — pL

The linear diffusion layer independently transforms each 64-bit state word using XOR and circular right rotations.

| State Word | Transformation |
|---|---|
| S0 | S0 XOR ROTR(S0, 19) XOR ROTR(S0, 28) |
| S1 | S1 XOR ROTR(S1, 61) XOR ROTR(S1, 39) |
| S2 | S2 XOR ROTR(S2, 1) XOR ROTR(S2, 6) |
| S3 | S3 XOR ROTR(S3, 10) XOR ROTR(S3, 17) |
| S4 | S4 XOR ROTR(S4, 7) XOR ROTR(S4, 41) |

The rotation amounts are fixed constants.

In the RTL, rotations are implemented using vector slicing and concatenation.

They therefore represent fixed signal rearrangements rather than general-purpose variable rotation circuits.

The XOR operations combine the original and rotated state words to distribute information across bit positions.

---

## 7. Iterative Permutation Architecture

### 7.1 Design Principle

The `ASCON_PERMUTATION` module executes multiple permutation rounds using a single reusable `ASCON_ROUND` instance.

    +-----------------------------+
    |                             |
    |     320-bit State Register  |
    |                             |
    +--------------+--------------+
                   |
                   v
    +-----------------------------+
    |        ASCON_ROUND          |<--- Round Constant
    |        Combinational        |
    +--------------+--------------+
                   |
                   +---- Feedback to State Register

The state register stores the intermediate result between consecutive rounds.

One round result is registered during each `PROCESS_ROUND` clock cycle.

This architecture avoids instantiating eight or twelve independent round modules.

The trade-off is that permutation execution requires multiple clock cycles.

### 7.2 Module Interface

| Port | Direction | Width | Description |
|---|---|---:|---|
| `CLK` | Input | 1 bit | System clock |
| `RESET` | Input | 1 bit | Active-high reset |
| `START` | Input | 1 bit | Permutation request |
| `ROUND_SEL` | Input | 1 bit | Selection of 8 or 12 rounds |
| `STATE_IN` | Input | 320 bits | Initial state |
| `STATE_OUT` | Output | 320 bits | Final state |
| `DONE` | Output | 1 bit | Completion indication |

### 7.3 Round Selection

| ROUND_SEL | Permutation | Initial Round Index | Final Round Index |
|---|---|---:|---:|
| 0 | Ascon-p[8] | 4 | 11 |
| 1 | Ascon-p[12] | 0 | 11 |

Both permutation lengths reuse the same round hardware and round constant lookup logic.

### 7.4 Round Constants

| Round Index | Hexadecimal Constant |
|---:|---|
| 0 | F0 |
| 1 | E1 |
| 2 | D2 |
| 3 | C3 |
| 4 | B4 |
| 5 | A5 |
| 6 | 96 |
| 7 | 87 |
| 8 | 78 |
| 9 | 69 |
| 10 | 5A |
| 11 | 4B |

The 8-round permutation uses the final eight constants of the 12-round sequence.

### 7.5 Permutation State Machine

The permutation controller contains three states.

| State | Operation |
|---|---|
| `IDLE` | Wait for START, load STATE_IN, and select the initial round index |
| `PROCESS_ROUND` | Register the current round result and advance the round counter |
| `FINISH` | Publish STATE_OUT, assert DONE, and return to IDLE |

    IDLE
      |
      | START = 1
      v
    PROCESS_ROUND <-----+
      |                 |
      | Round < 11     |
      +-----------------+
      |
      | Round = 11
      v
    FINISH
      |
      | Publish result and assert DONE
      v
    IDLE

### 7.6 Permutation Latency

| Permutation | Round Processing Cycles | Round Processing Time at 100 MHz |
|---|---:|---:|
| Ascon-p[8] | 8 | 80 ns |
| Ascon-p[12] | 12 | 120 ns |

These values represent the round-processing phase only.

The implemented permutation FSM additionally loads the input state and publishes the final result.

From the rising edge accepting START to the rising edge asserting DONE, the elapsed interval is nine clock periods for p[8] and thirteen clock periods for p[12].

Additional top-level and wrapper control cycles must be considered when calculating complete transaction latency.

---

## 8. Data Representation and Padding

The `ascon_pack` package provides shared functions for converting between the external byte representation and the internal Ascon little-endian integer representation.

### 8.1 Supporting Functions

| Function | Responsibility |
|---|---|
| `ext128_to_internal` | Convert an external 128-bit value to internal byte order |
| `internal128_to_ext` | Convert an internal 128-bit value to external byte order |
| `make_internal_block` | Construct a rate block with optional padding |
| `internal_to_ext_valid` | Extract valid output bytes and convert them to external order |

### 8.2 Byte Ordering

The external interface stores the first byte of a 128-bit value in bits 127 downto 120.

The internal representation places the first byte in bits 7 downto 0.

    External byte order:

    [B0][B1][B2] ... [B14][B15]
     MSB                  LSB

    Internal integer representation:

    [B15][B14] ... [B2][B1][B0]
     MSB                  LSB

The conversion reverses byte positions without reversing the individual bits within each byte.

### 8.3 Block Length

The processing block contains up to 16 valid bytes.

The `DATA_BYTES` field uses five bits to represent values from 0 through 16.

This supports:

- Empty blocks.
- Partial blocks.
- Complete 128-bit blocks.

Non-final data blocks are required to contain 16 bytes.

### 8.4 Padding

For a partial or empty block requiring padding, the package inserts hexadecimal `01` immediately after the final valid byte in internal byte order.

The remaining unused bytes are zero.

When a complete final block requires an additional padding block, the algorithm-level controller manages that operation separately.

Correct padding and byte ordering are essential for matching the reference cryptographic test vectors.

---

## 9. Authenticated Encryption Architecture

The `ASCON_TOP_LEVEL` module implements algorithm-level authenticated-encryption control.

It manages the cryptographic state, input processing, permutation requests, ciphertext generation, and authentication tag generation.

### 9.1 Processing Phases

    Initialization
          |
          v
    Associated Data Processing
          |
          v
    Domain Separation
          |
          v
    Plaintext Processing
          |
          v
    Finalization
          |
          v
    Authentication Tag

### 9.2 Initialization

The initial cryptographic state is constructed from the initialization vector, key, and nonce.

The initialization phase applies Ascon-p[12] and the required key injection.

### 9.3 Associated Data Processing

Associated data is absorbed into the 128-bit rate.

The controller applies the required padding and Ascon-p[8] operations.

Associated data contributes to authentication but does not produce ciphertext output.

### 9.4 Domain Separation

Domain separation distinguishes associated-data processing from message processing.

The corresponding state modification is performed before entering the plaintext-processing phase.

### 9.5 Plaintext Processing

Plaintext is processed in blocks of up to 128 bits.

Conceptually, the valid ciphertext bits are obtained by XORing the plaintext with the corresponding rate bits.

The cryptographic state is updated according to the authenticated-encryption algorithm.

Intermediate message processing uses Ascon-p[8].

The final message block is handled according to its valid length and padding requirements.

### 9.6 Finalization

The finalization phase performs the required key injection, Ascon-p[12], and authentication tag generation.

The authentication tag contains 128 bits.

---

## 10. Authenticated Decryption Architecture

The `ASCON_DECRYPT_TOP_LEVEL` module implements the corresponding authenticated-decryption algorithm.

The initialization and associated-data processing phases follow the same cryptographic structure as encryption.

### 10.1 Ciphertext Processing

For each valid ciphertext block, the corresponding plaintext is recovered by XORing the ciphertext with the current rate.

The cryptographic state is updated using the ciphertext and the required final-block padding rules.

The permutation engine continues to execute the required intermediate permutations.

### 10.2 Authentication

During finalization, the decryption core computes the expected authentication tag.

The calculated tag is compared with the externally supplied `TAG_IN`.

The `TAG_VALID` signal communicates the authentication result.

The `DONE` signal indicates transaction completion.

### 10.3 Core and Wrapper Responsibilities

Plaintext computation and external plaintext release are distinct operations.

The decryption core performs the cryptographic computation.

The wrapper is responsible for controlling whether the computed plaintext is made available through the external interface.

This distinction is particularly important for multi-block authenticated decryption.

---

## 11. Core Control Interface

The encryption and decryption cores use control signals to coordinate initialization, block processing, and transaction completion.

| Signal | Responsibility |
|---|---|
| `CLK` | System clock |
| `RESET` | Reset the cryptographic controller |
| `START` | Request initialization or block processing |
| `KEY` | 128-bit secret key |
| `NONCE` | 128-bit nonce |
| `DATA_IN` | 128-bit input block |
| `DATA_BYTES` | Number of valid input bytes |
| `PROCESS_AD` | Associated-data presence during initialization |
| `IS_LAST` | Final block indication |
| `DATA_OUT` | Processed output block |
| `READY` | Core readiness indication |
| `DONE` | Transaction completion |
| `TAG` | Generated encryption authentication tag |
| `TAG_IN` | Expected decryption authentication tag |
| `TAG_VALID` | Decryption authentication result |

The authentication tag signals differ between encryption and decryption.

The meaning of a START request depends on the current algorithm-level state.

READY can indicate readiness for an intermediate block and does not necessarily indicate that the complete authenticated transaction has finished.

DONE identifies transaction completion.

---

## 12. FPGA Wrapper Architecture

### 12.1 Purpose

The wrapper connects the cryptographic core to the external Raspberry Pi controller.

Its responsibilities include:

- Byte-oriented register access.
- Assembly of 128-bit input values.
- Storage of output blocks.
- Input completeness tracking.
- Command decoding.
- Transaction sequencing.
- Core control.
- Status reporting.
- Synchronization of asynchronous control strobes.

Additional responsibilities depend on the implementation variant.

### 12.2 External Interface

| Port | Direction Relative to FPGA | Width |
|---|---|---:|
| `CLK` | Input | 1 bit |
| `RESET` | Input | 1 bit |
| `TO_READ` | Input | 1 bit |
| `TO_WRITE` | Input | 1 bit |
| `ADDRESS` | Input | 6 bits |
| `DATA_IN` | Input | 8 bits |
| `DATA_OUT` | Output | 8 bits |

The six-bit address bus provides 64 addressable locations.

Read and write operations may assign different meanings to the same address.

### 12.3 Register Organization

The wrapper assembles external bytes into internal 128-bit registers.

Typical registers include:

| Register | Width | Purpose |
|---|---:|---|
| Key register | 128 bits | Secret key |
| Nonce register | 128 bits | Nonce |
| Input register | 128 bits | Current data block |
| Output register | 128 bits | Processed data block |
| Tag register | 128 bits | Authentication tag |

Byte-written masks track which input positions have been populated.

These masks allow the controller to check input completeness before accepting a processing command.

### 12.4 Transaction Management

The wrapper translates external register commands into internal cryptographic core operations.

A typical transaction consists of:

1. Writing the key and nonce.
2. Configuring transaction parameters.
3. Writing an authentication tag when required.
4. Issuing an initialization command.
5. Waiting for the core to become ready.
6. Writing and processing successive data blocks.
7. Reading status and valid output bytes.
8. Checking transaction completion and authentication status.

Exact command encodings and register maps are implementation-specific.

The corresponding implementation branch documentation is the authoritative reference for host software development.

---

## 13. Clock Domain Crossing

The Raspberry Pi GPIO interface is asynchronous relative to the FPGA system clock.

Directly sampling asynchronous control signals can violate flip-flop setup and hold requirements and may result in metastability.

### 13.1 Two-Stage Synchronization

The wrapper uses two-stage synchronizers for the external read and write control strobes.

    TO_WRITE
        |
        v
    +---------+     +---------+
    | Sync FF1|---->| Sync FF2|
    +---------+     +---------+
         ^               ^
         |               |
         +----- CLK -----+

The first flip-flop samples the asynchronous signal.

The second flip-flop samples the output of the first stage on a subsequent rising clock edge.

This provides additional settling time and reduces the probability that metastability propagates into the downstream control logic.

It does not eliminate metastability risk completely.

The synchronizer registers are marked with the Vivado `ASYNC_REG` attribute.

### 13.2 Edge Detection

A delayed copy of the synchronized signal is used to detect a rising edge.

    Write Event = write_sync2 AND NOT write_prev

    Read Event = read_sync2 AND NOT read_prev

This allows a control strobe that remains high across multiple clock cycles to generate a single detected event.

### 13.3 Multi-Bit Interface Considerations

The address and data buses are not independently synchronized bit by bit.

The communication protocol relies on the external controller maintaining stable address and data values around the synchronized control event.

This is a bundled-data communication approach.

The two-stage control synchronizers alone do not establish the correctness of the complete multi-bit clock-domain crossing.

External signal timing, strobe duration, data stability, and read-response timing must be respected by the host protocol.

Complete external timing constraints and physical interface characterization remain future verification tasks.

---

## 14. Basic Implementation Architecture

The Basic implementation provides the reference architecture without dedicated performance measurement instrumentation.

    Raspberry Pi
         |
    Basic Wrapper
         |
    Encryption or Decryption Core
         |
    Permutation Engine
         |
    Round Logic

Its principal characteristics are:

- Multi-block encryption.
- Multi-block associated-data processing.
- Authenticated decryption of ciphertext transactions up to 16 bytes.
- Independent encryption and decryption FPGA builds.
- No dedicated performance counters.

The 16-byte ciphertext limitation belongs to the Basic decryption transaction and plaintext-release architecture.

It is not a fundamental message-length limitation of the ASCON algorithm.

---

## 15. Performance Implementation Architecture

The Performance implementation extends the reference architecture with cycle-counting instrumentation.

    +----------------------+       +----------------------+
    |       Wrapper        |------>| Command Measurement  |
    +----------+-----------+       +----------------------+
               |
    +----------v-----------+       +----------------------+
    |   Cryptographic Core |------>| Core Measurement     |
    +----------+-----------+       +----------------------+
               |
    +----------v-----------+
    |  Permutation Engine  |
    +----------------------+

### 15.1 Wrapper-Level Measurement

The wrapper-level measurement architecture provides:

| Metric | Description |
|---|---|
| `LAST_CYCLES` | Processing cycles of the most recently completed command |
| `TOTAL_CYCLES` | Accumulated command processing cycles within the current transaction |

These metrics are accessible through the external register interface.

| Address Range | Register |
|---|---|
| 54–57 | LAST_CYCLES |
| 58–61 | TOTAL_CYCLES |

The counters are 32-bit unsigned values represented in little-endian byte order at these addresses.

### 15.2 Core-Level Measurement

The dedicated performance monitor supports internal measurements including:

- `CORE_LAST_LATENCY`
- `CORE_LAST_ACTIVE`
- `CORE_TOTAL_ACTIVE`

These metrics distinguish elapsed service intervals from active core processing intervals.

The current core-level metrics are observed through simulation and are not mapped to the external GPIO register interface.

Unused internal instrumentation may be removed during synthesis.

Its physical preservation must therefore be established through synthesized-netlist inspection rather than assumed from RTL declarations.

### 15.3 Measurement Boundaries

The counters measure defined FPGA processing intervals.

They do not automatically include:

- Raspberry Pi software execution time.
- GPIO communication time.
- Host polling overhead.
- Idle intervals between processing commands.

Consequently, processing latency and complete system transaction latency must be evaluated separately.

---

## 16. Extended Decryption Architecture

### 16.1 Architectural Motivation

Authenticated decryption should not expose unauthenticated plaintext.

One conventional solution is to store the complete decrypted message until authentication succeeds.

However, full-message buffering introduces storage requirements that increase with ciphertext length.

The Extended Decryption implementation investigates a two-pass alternative under a Trusted Replay assumption.

### 16.2 Hardware Organization

    +---------------------------------+
    |       Raspberry Pi Controller   |
    |                                 |
    |  Transaction Storage and Replay |
    +----------------+----------------+
                     |
    +----------------v----------------+
    |      Two-Pass FPGA Wrapper      |
    |                                 |
    |  Verification Control           |
    |  Authentication Status          |
    |  Release Control                |
    |  Block Registers                |
    +----------------+----------------+
                     |
    +----------------v----------------+
    |     ASCON_DECRYPT_TOP_LEVEL     |
    +----------------+----------------+
                     |
    +----------------v----------------+
    |       Permutation Engine        |
    +---------------------------------+

Both passes reuse the same decryption core.

The FPGA does not instantiate two independent decryption engines.

The external controller is responsible for replaying the transaction.

### 16.3 Verification Pass

The first pass processes the complete transaction.

During this pass:

- The cryptographic state is initialized.
- Associated data is processed.
- Ciphertext blocks are decrypted internally.
- Plaintext is not released through the external interface.
- The final authentication tag is checked.
- The verification result is recorded.

An unsuccessful authentication prevents the release pass from being authorized.

### 16.4 Release Pass

After successful verification, the external controller starts a second processing pass.

The same key, nonce, associated data, ciphertext, tag, and transaction metadata must be supplied again.

During this pass:

- The cryptographic state is reinitialized.
- Associated data is replayed.
- Ciphertext blocks are processed again.
- Plaintext blocks become externally accessible.
- The final authentication result is checked again.

The architecture uses fixed-size block registers instead of a full-message plaintext buffer.

### 16.5 Plaintext Release Conditions

The Extended Decryption wrapper uses three principal control flags:

| Signal | Responsibility |
|---|---|
| `verified` | Successful authentication of the verification pass |
| `release_mode` | Release pass is active |
| `block_valid` | A processed output block is available |

The external plaintext read condition is:

    release_mode = 1
    AND verified = 1
    AND block_valid = 1

If the condition is not satisfied, a read from the plaintext address range returns zero.

### 16.6 Wrapper State Machine

| State | Responsibility |
|---|---|
| `IDLE` | Accept register writes and valid processing commands |
| `START_INIT` | Issue the core initialization request |
| `WAIT_INIT_LOW` | Wait for READY to become low |
| `WAIT_INIT_HIGH` | Wait for initialization completion and READY to return high |
| `START_BLOCK` | Issue a block-processing request |
| `WAIT_BLOCK_LOW` | Wait for the core to accept the block |
| `WAIT_BLOCK_HIGH` | Wait for block completion and update transaction status |

The wrapper uses the same initialization and block-processing state sequences for both passes.

The release and verification flags determine how output data and authentication results are handled.

### 16.7 Extended Decryption Register Map

The following map applies specifically to the Extended Decryption wrapper.

| Address | Write Operation | Read Operation |
|---|---|---|
| 0–15 | Key bytes | Plaintext bytes |
| 16–31 | Nonce bytes | Tag bytes |
| 32–47 | Input block or tag bytes | Reserved |
| 48 | Command register | Reserved |
| 49 | Reserved | Status register |
| 50 | Block length | Reserved |
| 51 | Block flags | Reserved |
| 52 | Associated-data presence | Reserved |
| 53 | Reserved | Valid output length |
| 54–61 | Reserved | Reserved |
| 62 | Tag bank selection | Tag bank status |
| 63 | Reserved | Reserved |

The input block and tag share the same external write address range through bank selection.

### 16.8 Command Register

| Command Value | Operation |
|---|---|
| 0x01 | Begin verification pass |
| 0x03 | Begin verification pass, alternative accepted encoding |
| 0x02 | Process the configured block |
| 0x04 | Begin release pass after successful verification |

The wrapper checks transaction conditions, input completeness, core readiness, and release authorization before accepting the corresponding commands.

### 16.9 Status Register

| Bit | Description |
|---:|---|
| 0 | Wrapper idle and core ready |
| 1 | Result valid |
| 2 | Transaction completed |
| 3 | Error flag |
| 4 | Authentication valid |
| 5 | Tag bank selection |
| 6 | Verification pass authenticated |
| 7 | Release mode active |

### 16.10 Security Assumption

The current implementation relies on Trusted Replay.

The FPGA does not independently establish that the second transaction is identical to the first transaction.

A malicious or incorrectly implemented external controller could change the replayed inputs.

Although the release pass performs a final authentication check, that check cannot retract plaintext blocks already released during the pass.

Therefore:

- The architecture must not be described as secure against adversarial replay.
- Its authentication-before-release property depends on replay identity.
- The host controller is part of the trusted system boundary.
- Hardware-enforced replay integrity remains an open research objective.

### 16.11 Architectural Trade-Off

| Property | Full-Message Buffering | Two-Pass Trusted Replay |
|---|---|---|
| Internal plaintext storage | Increases with message length | Fixed-size block storage |
| Cryptographic processing passes | One | Two |
| External transaction replay | Not required | Required |
| Plaintext release | After authentication | During verified replay |
| Replay identity assumption | Not required for release | Required |
| Processing overhead | Lower for equivalent core operations | Additional cryptographic processing |

The two-pass architecture exchanges additional processing and communication for reduced internal message storage.

It removes the fixed 16-byte ciphertext transaction limitation of the Basic wrapper, subject to the host protocol and documented security assumptions.

This does not imply physically unlimited message length.

---

## 17. Hardware Resource Implications

The architecture primarily uses:

- LUTs for Boolean transformations, multiplexing, comparisons, and control logic.
- Flip-flops for cryptographic state, data registers, counters, and finite-state machines.
- FPGA routing resources for state distribution and control signals.

All six evaluated Basys 3 builds report zero Block RAM and zero DSP utilization.

The current implementations therefore use general-purpose FPGA logic and registers for their cryptographic datapaths and transaction control.

The Performance variant introduces measurement-related resource overhead.

The Extended Decryption variant introduces additional transaction-control and plaintext-release logic without requiring a full-message memory.

Detailed numerical results are provided in the implementation comparison documentation.

---

## 18. Future Architectural Investigations

### 18.1 Unified Encryption and Decryption Engine

A future unified architecture may reuse common cryptographic hardware for both encryption and decryption.

Potentially shared resources include:

- The permutation engine.
- The round transformation logic.
- Cryptographic state registers.
- Key and nonce registers.
- Associated-data processing logic.

The potential resource savings must be evaluated against additional multiplexing and control complexity.

### 18.2 Combined Separate-Engine Architecture

An alternative future architecture may instantiate independent encryption and decryption engines within the same FPGA design.

This architecture may provide concurrent processing capability at the cost of additional hardware resources.

The shared-engine and separate-engine alternatives have not yet been implemented or experimentally compared.

### 18.3 Alternative Permutation Architectures

Future investigations may consider:

- Multiple rounds per clock cycle.
- Fully unrolled permutation structures.
- Pipelined processing.
- Alternative state-register organization.
- Reduced combinational critical paths.

Each alternative must be evaluated in terms of resource utilization, latency, throughput, timing, and implementation complexity.

### 18.4 Platform Portability

The reusable cryptographic architecture provides a foundation for implementation on additional FPGA families.

Board-specific constraints, communication interfaces, clocking resources, and implementation scripts will require adaptation.

Equivalent RTL does not guarantee equivalent physical implementation characteristics across FPGA vendors.

---

## 19. Architecture Summary

The project uses a hierarchical hardware architecture that separates:

1. Combinational cryptographic transformations.
2. Iterative permutation execution.
3. Authenticated-encryption and decryption control.
4. FPGA transaction management.
5. External hardware-software communication.
6. Optional performance measurement.
7. Extended authenticated-decryption release control.

The Basic implementation establishes the reference architecture.

The Performance implementation investigates measurement instrumentation.

The Extended Decryption implementation investigates multi-block authenticated decryption under a Trusted Replay assumption.

Together, these implementations establish a common experimental foundation for future cryptographic hardware research.

---

## 20. Source References

- [NIST SP 800-232 — Ascon-Based Lightweight Cryptography Standards](https://doi.org/10.6028/NIST.SP.800-232)
- [Common Cryptographic RTL](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/tree/basys3-extended-decryption-v1.0/rtl/common)
- [Encryption RTL](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/tree/basys3-extended-decryption-v1.0/rtl/encryption)
- [Decryption RTL](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/tree/basys3-extended-decryption-v1.0/rtl/decryption)
- [Basic Implementation](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/tree/basys3-basic-v1.1)
- [Performance Implementation](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/tree/basys3-performance-v1.0)
- [Extended Decryption Implementation](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/tree/basys3-extended-decryption-v1.0)

---

[Return to Technical Documentation](README.md)

[Return to Project README](../README.md)
