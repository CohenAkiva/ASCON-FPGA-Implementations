# RTL Architecture — ASCON Basic

## 1. Overview

This directory contains the synthesizable VHDL source files of the ASCON Basic implementation.

The hardware architecture is divided into three main layers:

- External communication and transaction control.
- Authenticated encryption and decryption cores.
- Shared ASCON permutation and round logic.

The Basic implementation does not include dedicated hardware performance counters.

## 2. Directory Structure

```text
rtl/
├── common/
│   ├── ascon_pack.vhd
│   ├── ASCON_ROUND.vhd
│   └── ASCON_PERMUTATION.vhd
├── encryption/
│   └── ASCON_TOP_LEVEL.vhd
├── decryption/
│   └── ASCON_DECRYPT_TOP_LEVEL.vhd
├── interfaces/
│   ├── wrapper_encrypt.vhd
│   └── wrapper_decrypt.vhd
└── README.md
```

## 3. Hardware Hierarchy

### Encryption

```text
wrapper_encrypt.vhd
        │
        ▼
ASCON_TOP_LEVEL
        │
        ▼
ASCON_PERMUTATION
        │
        ▼
ASCON_ROUND
```

### Decryption

```text
wrapper_decrypt.vhd
        │
        ▼
ASCON_DECRYPT_TOP_LEVEL
        │
        ▼
ASCON_PERMUTATION
        │
        ▼
ASCON_ROUND
```

Both implementations reuse the common ASCON package, round logic, and permutation architecture.

## 4. Common Modules

### ascon_pack.vhd

Provides shared definitions and utility functions used by the ASCON hardware modules.

### ASCON_ROUND.vhd

Implements one combinational ASCON round, consisting of three transformations:

- Constant addition (pC).
- Nonlinear substitution (pS).
- Linear diffusion (pL).

The round operates on a 320-bit internal state consisting of five 64-bit words.

### ASCON_PERMUTATION.vhd

Implements the iterative ASCON permutation engine.

A single combinational round module is reused across multiple clock cycles, supporting:

- Ascon-p[12]: 12 rounds.
- Ascon-p[8]: 8 rounds.

The permutation is controlled by a finite state machine:

| State | Function |
|---|---|
| IDLE | Wait for a permutation request. |
| PROCESS_ROUND | Execute and register successive rounds. |
| FINISH | Publish the final state and signal completion. |

## 5. Encryption Core

**File:** `encryption/ASCON_TOP_LEVEL.vhd`

Implements the authenticated encryption procedure:

1. Initialization.
2. Associated data processing.
3. Domain separation.
4. Plaintext processing.
5. Finalization.
6. Authentication tag generation.

The core supports multi-block associated data and plaintext messages.

The data block size is 128 bits (16 bytes). Partial final blocks and the required padding are handled internally.

## 6. Decryption Core

**File:** `decryption/ASCON_DECRYPT_TOP_LEVEL.vhd`

Implements the authenticated decryption procedure:

1. Initialization.
2. Associated data processing.
3. Domain separation.
4. Ciphertext processing.
5. Finalization.
6. Authentication tag verification.

The core supports multi-block ciphertext processing.

However, the core alone does not guarantee that all intermediate plaintext remains inaccessible until final authentication. Secure plaintext release must therefore be managed by the surrounding interface architecture.

## 7. External Wrappers

### wrapper_encrypt.vhd

Provides the external communication interface for the encryption core.

Its responsibilities include:

- Byte-oriented GPIO communication.
- Key and nonce register management.
- Input and output data register management.
- Address decoding.
- Transaction and block control.
- Synchronization of external read and write control signals.
- Encryption result and authentication tag readback.

### wrapper_decrypt.vhd

Provides the external communication interface for the decryption core.

In addition to register management and transaction control, the wrapper implements authentication-dependent plaintext release.

The Basic decryption wrapper intentionally supports ciphertext messages of up to 16 bytes per transaction.

Plaintext is retained internally and released only after successful authentication.

Multi-block associated data is supported.

### DE10-Lite reset adaptation

Both wrappers expose `RESET_N` (active-low) for KEY0 at package pin B8 and retain an internal active-high signal:

```vhdl
signal RESET : std_logic;
-- In the architecture body:
RESET <= not RESET_N;
```

The existing reset conditions and reset port mappings to the cryptographic cores remain unchanged. No changes were made to the round, permutation or AEAD core logic, and no extra reset synchronizer was added. This adaptation preserves the original reset logic and GPIO protocol, but changes the external reset polarity; the adapted wrapper testbenches invert the earlier reset stimulus. The Basys3 branch retains its original active-high reset input.

## 8. Core and Wrapper Capabilities

| Feature | Encryption | Decryption |
|---|---|---|
| Internal state size | 320 bits | 320 bits |
| Key size | 128 bits | 128 bits |
| Nonce size | 128 bits | 128 bits |
| Authentication tag size | 128 bits | 128 bits |
| Data block size | 128 bits | 128 bits |
| Multi-block associated data | Supported | Supported |
| Multi-block messages at core level | Supported | Supported |
| Multi-block messages through wrapper | Supported | Not supported |
| Dedicated performance counters | Not included | Not included |

## 9. Compilation Order

The common modules must be compiled before the selected cryptographic core and its wrapper.

### Encryption

1. `common/ascon_pack.vhd`
2. `common/ASCON_ROUND.vhd`
3. `common/ASCON_PERMUTATION.vhd`
4. `encryption/ASCON_TOP_LEVEL.vhd`
5. `interfaces/wrapper_encrypt.vhd`

### Decryption

1. `common/ascon_pack.vhd`
2. `common/ASCON_ROUND.vhd`
3. `common/ASCON_PERMUTATION.vhd`
4. `decryption/ASCON_DECRYPT_TOP_LEVEL.vhd`
5. `interfaces/wrapper_decrypt.vhd`

Both wrapper files declare an entity named `wrapper`.

Encryption and decryption must therefore be compiled in separate simulation libraries or independent FPGA projects.

## 10. Design Objectives

The Basic architecture serves as the functional reference for the other ASCON implementations in this repository.

Its main objectives are:

- Functional correctness.
- Modular hardware architecture.
- Reuse of common cryptographic components.
- Separation of cryptographic processing and external communication.
- Reproducible FPGA implementation.
- Hardware resource comparison without dedicated performance-monitoring logic.

## 11. Verification Status

The historical Basic functional simulations were successfully completed using ModelSim 2020.1 before the KEY0 adaptation. The updated wrapper testbenches have not been rerun.

The existing Basic cryptographic RTL is reused on `altera-basic`. Quartus encryption and decryption synthesis, fitting and report generation completed after the minimal wrapper reset polarity change; the shared RTL and AEAD algorithm are unchanged. The Xilinx-specific `ASYNC_REG` attributes are not recognized by Quartus; both QSF files include Quartus synchronizer-identification assignments. Both Altera Basic wrappers passed functional hardware KAT regressions (1,089 encryption and 1,122 decryption executions). See [hardware verification](../reports/README.md#hardware-verification). Formal external interface electrical/timing, CDC and reset-release review remain pending.

See the repository root README for the overall verification status.
