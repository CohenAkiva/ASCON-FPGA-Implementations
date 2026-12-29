# ASCON RTL Architecture — Performance

## Overview

This directory contains the synthesizable VHDL for the project's ASCON-AEAD128 encryption and authenticated-decryption implementations, byte-oriented FPGA interface wrappers, and dedicated hardware performance-monitoring logic.

The Performance variant extends the Basic reference architecture with synchronous cycle-counting instrumentation for evaluating command processing latency and cryptographic core activity.

This branch targets the Terasic DE10-Lite MAX 10 board at 50 MHz with a Raspberry Pi 5 GPIO interface and active-low KEY0 (`RESET_N`, inverted to internal active-high reset). Both automatic builds completed; see [reference reports](../reports/README.md). Architectural material inherited from Basys3 below is retained for comparison; use the DE10-Lite constraints for the actual board.

Encryption and authenticated decryption are implemented as independent FPGA configurations.

Verification instructions and recorded simulation results are documented in [../simulation/README.md](../simulation/README.md).

---

## Directory Layout

```text
rtl/
├── README.md
├── common/
│   ├── ascon_pack.vhd
│   ├── ASCON_ROUND.vhd
│   ├── ASCON_PERMUTATION.vhd
│   └── ASCON_PERFORMANCE_MONITOR.vhd
├── encryption/
│   └── ASCON_TOP_LEVEL.vhd
├── decryption/
│   └── ASCON_DECRYPT_TOP_LEVEL.vhd
└── interfaces/
    ├── wrapper_encrypt.vhd
    └── wrapper_decrypt.vhd
```

The RTL consists of eight VHDL source files organized into shared components, algorithm-specific cores, and board-level interfaces.

---

## Architectural Hierarchy

### Encryption Configuration

```text
              Raspberry Pi 5
                    |
                GPIO / JP1
                    |
           wrapper_encrypt.vhd
                    |
          +---------+----------+
          |                    |
    ASCON_TOP_LEVEL    ASCON_PERFORMANCE_MONITOR
          |                    |
  ASCON_PERMUTATION       Cycle counters
          |
     ASCON_ROUND
          |
      ascon_pack
```

### Authenticated-Decryption Configuration

```text
              Raspberry Pi 5
                    |
                GPIO / JP1
                    |
           wrapper_decrypt.vhd
                    |
          +---------+----------+
          |                    |
ASCON_DECRYPT_TOP_LEVEL  ASCON_PERFORMANCE_MONITOR
          |                    |
  ASCON_PERMUTATION       Cycle counters
          |
     ASCON_ROUND
          |
      ascon_pack
```

The diagrams represent two alternative build configurations, not two wrappers instantiated together.

The common package, round function, permutation controller, and performance-monitor source files are reused by both implementations.

Each FPGA configuration contains its own instantiated cryptographic core and performance monitor.

---

## Shared RTL Components (`common/`)

| File | Responsibility |
|---|---|
| `ascon_pack.vhd` | Shared ASCON-related functions and definitions used by the RTL. |
| `ASCON_ROUND.vhd` | Combinational implementation of one permutation round. |
| `ASCON_PERMUTATION.vhd` | Sequential controller for the iterative permutation datapath. |
| `ASCON_PERFORMANCE_MONITOR.vhd` | Independent synchronous module for command-level and core-level performance measurements. |

### ASCON Round Function

The ASCON permutation operates on a 320-bit internal state consisting of five 64-bit words.

Each round applies three transformations:

- **pC:** Addition of the round constant.
- **pS:** Nonlinear substitution layer.
- **pL:** Linear diffusion layer.

`ASCON_ROUND` implements these transformations combinationally.

### ASCON Permutation Controller

`ASCON_PERMUTATION` repeatedly applies the round function to the internal state.

| Signal | Direction | Description |
|---|---|---|
| `CLK` | Input | System clock |
| `RESET` | Input | Reset |
| `START` | Input | Initiates a permutation operation |
| `STATE_IN(319:0)` | Input | Initial permutation state |
| `ROUND_SEL` | Input | Selects the permutation round count |
| `STATE_OUT(319:0)` | Output | Resulting permutation state |
| `DONE` | Output | Permutation completion indication |

The `ROUND_SEL` input selects:

| ROUND_SEL | Permutation |
|---|---|
| `0` | 8 rounds |
| `1` | 12 rounds |

A single combinational round datapath is reused across successive clock cycles rather than instantiating all permutation rounds in parallel.

This iterative architecture provides a foundation for evaluating hardware resource utilization and processing latency.

---

## Encryption Core (`encryption/`)

`ASCON_TOP_LEVEL.vhd` implements the AEAD encryption sequence using the shared permutation engine.

### Principal Interface

| Signal | Direction | Meaning |
|---|---|---|
| `CLK` | Input | System clock |
| `RESET` | Input | Active-high reset |
| `START` | Input | Transaction or block control |
| `KEY(127:0)` | Input | 128-bit secret key |
| `NONCE(127:0)` | Input | 128-bit nonce |
| `DATA_IN(127:0)` | Input | Associated data or plaintext block |
| `DATA_BYTES(4:0)` | Input | Number of valid input bytes, 0–16 |
| `PROCESS_AD` | Input | Associated-data block indication |
| `IS_LAST` | Input | Final-block indication |
| `DATA_OUT(127:0)` | Output | Ciphertext block |
| `TAG(127:0)` | Output | Authentication tag |
| `READY` | Output | Core readiness indication |
| `DONE` | Output | Transaction completion indication |

The encryption core implements initialization, associated-data processing, plaintext processing, finalization, and authentication-tag generation.

The encryption wrapper supports multi-block plaintext transactions.

The precise block-transfer protocol is defined by the core state machine and corresponding simulation testbenches.

---

## Authenticated-Decryption Core (`decryption/`)

`ASCON_DECRYPT_TOP_LEVEL.vhd` uses the shared permutation engine to process associated data and ciphertext, recover plaintext, and verify the supplied authentication tag.

Its principal interface is analogous to the encryption core, with the following authentication-specific signals:

| Signal | Direction | Meaning |
|---|---|---|
| `TAG_IN(127:0)` | Input | Expected authentication tag |
| `TAG_VALID` | Output | Authentication verification result |
| `DATA_OUT(127:0)` | Output | Recovered plaintext block |

A decryption result must not be treated as authenticated until `TAG_VALID` indicates successful verification.

The standalone decryption core supports broader ciphertext-processing scenarios than the current external wrapper.

The wrapper restricts ciphertext transactions to a maximum of 16 bytes to implement controlled plaintext release.

---

## FPGA Interface Wrappers (`interfaces/`)

Both wrappers expose the same external byte-oriented interface.

| Signal | Direction | Width | Description |
|---|---|---:|---|
| `CLK` | Input | 1 | FPGA system clock |
| `RESET` | Input | 1 | Reset |
| `TO_READ` | Input | 1 | External read strobe |
| `TO_WRITE` | Input | 1 | External write strobe |
| `ADDRESS` | Input | 6 | Register address |
| `DATA_IN` | Input | 8 | Host-to-FPGA data |
| `DATA_OUT` | Output | 8 | FPGA-to-host data |

### Wrapper Responsibilities

- Assemble 128-bit keys, nonces, and data blocks from individual bytes.
- Manage command, status, and configuration registers.
- Track written input bytes.
- Initiate and coordinate cryptographic core operations.
- Capture ciphertext, plaintext, and authentication results.
- Control authenticated plaintext release.
- Generate performance-monitoring control signals.
- Expose wrapper-level cycle measurements through the external register interface.

### Clock Domain Crossing

The Raspberry Pi GPIO interface is asynchronous to the FPGA system clock.

Both wrappers include:

- Two-stage synchronizers for `TO_READ` and `TO_WRITE`.
- Rising-edge detection for synchronized control strobes.
- `ASYNC_REG` attributes on synchronizer registers.

The address and input-data buses use a bundled-data transfer approach. The external host must maintain stable address and data values around the corresponding control strobe.

The strobe synchronizers alone do not establish complete CDC safety for the multi-bit interface.

External timing assumptions and pin assignments are documented in [../constraints/README.md](../constraints/README.md).

---

## Performance Monitoring Architecture

### Dedicated Monitoring Module

`ASCON_PERFORMANCE_MONITOR.vhd` implements an independent synchronous performance-measurement module.

The monitor is instantiated inside both the encryption and decryption wrappers.

It receives synchronous control and activity signals and maintains 32-bit unsigned counters.

The module separates performance-measurement logic from the cryptographic algorithm implementation.

Two measurement levels are supported:

1. Wrapper-level command processing.
2. Cryptographic core service intervals and active processing.

### Conceptual Architecture

```text
           Wrapper command control
                     |
       CMD_START / CMD_ACTIVE / CMD_STOP
                     |
                     v
          ASCON_PERFORMANCE_MONITOR
                     |
          +----------+----------+
          |                     |
    Command counters       Core counters
          |                     |
    LAST_CYCLES          CORE_LAST_LATENCY
    TOTAL_CYCLES         CORE_LAST_ACTIVE
                         CORE_TOTAL_ACTIVE
          |                     |
    GPIO readback        Internal observation
                         through simulation
```

The monitor does not perform cryptographic transformations.

Its purpose is to measure the processing intervals defined by its control inputs.

---

## Performance Monitor Interface

### General Control Signals

| Signal | Direction | Description |
|---|---|---|
| `CLK` | Input | System clock |
| `RESET` | Input | Resets command-level and core-level measurement state |

### Wrapper-Level Control Signals

| Signal | Direction | Description |
|---|---|---|
| `CMD_START` | Input | Clears the active command counter for a new measurement |
| `CMD_ACTIVE` | Input | Enables command-cycle accumulation |
| `CMD_STOP` | Input | Captures the completed command count and updates the accumulated count |
| `TRANSACTION_RESET` | Input | Clears the accumulated command-cycle counter |

### Wrapper-Level Output Signals

| Signal | Width | Description |
|---|---:|---|
| `LAST_CYCLES` | 32 | Counted processing cycles of the most recently completed command |
| `TOTAL_CYCLES` | 32 | Accumulated processing cycles within the current transaction |

### Core-Level Control Signals

| Signal | Direction | Description |
|---|---|---|
| `CORE_START` | Input | Starts a new core service-interval measurement |
| `CORE_BUSY` | Input | Indicates active core processing |
| `CORE_STOP` | Input | Ends the core measurement interval |
| `CORE_RESET` | Input | Clears core measurement state and accumulated values |

### Core-Level Output Signals

| Signal | Width | Description |
|---|---:|---|
| `CORE_LAST_LATENCY` | 32 | Counted elapsed cycles within the most recent core service interval |
| `CORE_LAST_ACTIVE` | 32 | Counted active processing cycles within the most recent core service interval |
| `CORE_TOTAL_ACTIVE` | 32 | Accumulated active core processing cycles |

All monitor control signals are synchronous to `CLK`.

---

## Wrapper-Level Measurement Operation

The command-level measurement logic maintains three principal internal counters:

| Internal signal | Responsibility |
|---|---|
| `active_count` | Accumulates cycles for the current command |
| `last_count` | Stores the most recently completed command measurement |
| `total_count` | Accumulates completed command measurements |

### Measurement Sequence

1. `CMD_START` clears `active_count`.
2. Subsequent rising clock edges with `CMD_ACTIVE = '1'` increment the counter, provided `CMD_START` is not asserted.
3. `CMD_STOP` captures the pre-edge value of `active_count` into `last_count`.
4. The captured count is also added to `total_count`, unless `TRANSACTION_RESET` is asserted.
5. The completed values remain available through the wrapper register interface.

### Accumulated Measurement

The accumulated measurement represents the sum of the completed command-processing intervals within a transaction.

Conceptually:

```text
TOTAL_CYCLES =
    Initialization cycles
  + Associated-data processing cycles
  + Message processing and finalization cycles
```

The exact inclusion of processing and control cycles is determined by the wrapper-generated measurement signals.

The measurement excludes host GPIO transfer time and idle intervals between commands.

---

## Core-Level Measurement Operation

Core-level measurements use the cryptographic core handshake and activity signals rather than relying exclusively on wrapper FSM states.

The wrappers generate measurement events associated with core operation acceptance and completion.

### Measurement Sequence

1. `CORE_START` sets the measurement-running state and clears the current elapsed and active counters.
2. During the running interval, elapsed cycles are accumulated.
3. Active cycles are accumulated only when `CORE_BUSY = '1'`.
4. `CORE_STOP` captures the pre-edge elapsed and active counter values.
5. The captured active count is added to the accumulated core activity.
6. The measurement-running state is cleared.

### Elapsed Versus Active Cycles

| Metric | Measurement scope |
|---|---|
| Core latency | Counted elapsed cycles within the defined service interval |
| Core active cycles | Counted cycles during which `CORE_BUSY` is asserted |
| Core total active cycles | Sum of completed active-cycle measurements |

Elapsed and active measurements are not necessarily identical.

If the core remains active throughout the measured interval, the two measurements can have the same value.

The dedicated monitor testbench verifies the distinction between elapsed and active processing.

### Measurement Edge Semantics

The counters operate synchronously using registered VHDL signals.

At a stop event, the monitor captures the counter values that exist immediately before the corresponding rising clock edge.

For core-level measurements, the start event clears the current counters, and the stop event captures them without incrementing them on that edge.

`CORE_START` takes priority over `CORE_STOP` when both are asserted simultaneously. The caller must avoid overlapping these control events.

For command-level measurements, start, active, stop, and transaction-reset behavior follows the priority and assignment structure implemented in the RTL.

The measurement definitions must be preserved when comparing simulation results or modifying the monitoring architecture.

---

## Measurement Accessibility and Synthesis

| Metric | RTL simulation | GPIO readback |
|---|---|---|
| `LAST_CYCLES` | Available | Available |
| `TOTAL_CYCLES` | Available | Available |
| `CORE_LAST_LATENCY` | Available | Not mapped |
| `CORE_LAST_ACTIVE` | Available | Not mapped |
| `CORE_TOTAL_ACTIVE` | Available | Not mapped |

The wrapper-level measurements are mapped to the external address space and can be retrieved by Raspberry Pi software.

The core-level measurements are observed in simulation through internal hierarchical signals.

Because the core-level outputs are not mapped to external registers, synthesis may remove measurement logic that does not influence observable outputs.

Consequently:

- Simulation availability does not guarantee physical implementation.
- Synthesized and implemented netlists must be examined before attributing hardware resources to the internal core-level counters.
- Physical readback of core-level metrics would require additional interface mapping or another explicitly implemented observation mechanism.

### Counter Width and Overflow

All performance counters use 32-bit unsigned arithmetic.

The maximum representable value is 4,294,967,295 cycles.

At a 100 MHz clock frequency, this corresponds to approximately 42.95 seconds of counted processing.

The counters wrap on overflow. The current monitor does not expose a dedicated overflow-status flag.

---

## External Register Map

### Common Address Conventions

| Decimal address | Write operation | Read operation |
|---|---|---|
| 0–15 | Key bytes | Result bytes |
| 16–31 | Nonce bytes | Authentication-tag bytes in encryption |
| 32–47 | Data-block bytes or expected-tag bytes, depending on configuration | — |
| 48 | Command register | — |
| 49 | — | Status register |
| 50 | Valid input byte count | — |
| 51 | Block flags | — |
| 52 | AD-presence indication for initialization | — |
| 53 | — | Result byte count |
| 54–57 | — | `LAST_CYCLES` |
| 58–61 | — | `TOTAL_CYCLES` |
| 62 | Decryption write-bank selection | — |

A dash indicates that no corresponding operation is defined in this documented register map.

### Command Register — Address 48

| Value | Operation |
|---|---|
| 1 | Initialize transaction |
| 2 | Process configured data block |

### Block Flags — Address 51

| Bit | Meaning |
|---|---|
| 0 | Associated-data block |
| 1 | Final block |

### Status Register — Address 49

| Bit | Meaning |
|---|---|
| 0 | Ready |
| 1 | Result valid |
| 2 | Transaction done |
| 3 | Error |
| 4 | Authentication valid — decryption only |
| 5 | Tag-bank selection status — decryption only |

Host software must interpret the status register according to the selected wrapper configuration.

### Decryption Write-Bank Selection — Address 62

The decryption wrapper uses address 62 to select the purpose of writes to addresses 32–47.

| Value | Selected write bank |
|---|---|
| 0 | Associated-data or ciphertext block |
| 1 | Expected authentication tag |

The tag bank allows the expected 128-bit authentication tag to be loaded without requiring a separate 16-byte address range.

---

## Performance Counter Register Mapping

Both wrapper-level counters are exposed as four consecutive bytes in little-endian order.

### LAST_CYCLES

| Address | Counter bits |
|---:|---|
| 54 | 7:0 |
| 55 | 15:8 |
| 56 | 23:16 |
| 57 | 31:24 |

### TOTAL_CYCLES

| Address | Counter bits |
|---:|---|
| 58 | 7:0 |
| 59 | 15:8 |
| 60 | 23:16 |
| 61 | 31:24 |

The host reconstructs each 32-bit unsigned counter as:

```text
Counter = Byte0
        + Byte1 × 256
        + Byte2 × 65536
        + Byte3 × 16777216
```

For example, a counter value of 83 cycles is represented as:

```text
Byte0 = 0x53
Byte1 = 0x00
Byte2 = 0x00
Byte3 = 0x00
```

The host should read completed measurements while the corresponding counter values remain stable.

Reading a multi-byte counter while it is being updated may produce an inconsistent value because the external interface transfers one byte at a time.

---

## Conversion of Cycle Counts to Processing Time

The target FPGA clock frequency is 100 MHz.

```text
Clock period = 1 / Clock frequency
             = 10 ns
```

The measured processing time is calculated as:

```text
Processing time = Measured cycles × Clock period
```

Examples:

| Measured cycles | Processing time at 100 MHz |
|---:|---:|
| 17 | 170 ns |
| 35 | 350 ns |
| 47 | 470 ns |
| 83 | 830 ns |
| 95 | 950 ns |

Effective processing throughput for a nonzero measured interval can be calculated as:

```text
Throughput (bit/s) =
    Payload bits × Clock frequency / Measured cycles
```

The selected counter, message length, associated-data length, and inclusion of initialization and authentication overhead must be stated when reporting throughput.

These calculations describe the selected FPGA processing interval and do not include Raspberry Pi GPIO communication overhead.

---

## Authentication and Controlled Plaintext Release

The decryption wrapper checks `TAG_VALID` before copying recovered plaintext into its externally readable result register.

### Successful Authentication

When authentication succeeds, the wrapper permits the recovered plaintext to be stored in the readable result register and reports successful authentication.

### Failed Authentication

When authentication fails, the wrapper clears the readable result register instead of copying unauthenticated plaintext into it.

This behavior is exercised by the wrapper integration testbench.

The standalone decryption core's authentication behavior is also exercised by the negative KAT tests.

### Current Transaction-Length Limitation

The current Performance decryption wrapper supports:

- Multi-block associated data.
- Ciphertext transactions containing 0–16 bytes.
- Authentication-tag verification before plaintext release.

Nonfinal ciphertext blocks are not accepted by this wrapper.

Longer authenticated ciphertext transactions are investigated separately in the Extended Decryption implementation.

The output-release policy is not a general proof of cryptographic security or side-channel resistance.

---

## Compilation Order

The project uses VHDL-2008.

### Encryption Configuration

Compile the following files in order:

1. `rtl/common/ascon_pack.vhd`
2. `rtl/common/ASCON_ROUND.vhd`
3. `rtl/common/ASCON_PERMUTATION.vhd`
4. `rtl/common/ASCON_PERFORMANCE_MONITOR.vhd`
5. `rtl/encryption/ASCON_TOP_LEVEL.vhd`
6. `rtl/interfaces/wrapper_encrypt.vhd`

### Decryption Configuration

Compile the following files in order:

1. `rtl/common/ascon_pack.vhd`
2. `rtl/common/ASCON_ROUND.vhd`
3. `rtl/common/ASCON_PERMUTATION.vhd`
4. `rtl/common/ASCON_PERFORMANCE_MONITOR.vhd`
5. `rtl/decryption/ASCON_DECRYPT_TOP_LEVEL.vhd`
6. `rtl/interfaces/wrapper_decrypt.vhd`

The performance monitor must be compiled before either wrapper that instantiates it.

Standalone cryptographic core simulations do not require the performance monitor unless the selected testbench instantiates it.

### Build Warning: Duplicate Entity Names

Both `wrapper_encrypt.vhd` and `wrapper_decrypt.vhd` declare an entity named `wrapper`.

They are alternative top-level implementations.

Compile only the selected wrapper into a given VHDL library or FPGA build, or use separate libraries and projects.

Compiling both into the same `work` library can replace the previously compiled `wrapper` design unit.

For reproducible simulation runs, use the corresponding `.do` scripts from the repository root.

---

## Differences Compared with Basic

| Architectural feature | Basic | Performance |
|---|---|---|
| Encryption core | Implemented | Implemented |
| Authenticated-decryption core | Implemented | Implemented |
| Iterative permutation engine | Implemented | Implemented |
| Byte-oriented GPIO interface | Implemented | Implemented |
| Strobe synchronization | Implemented | Implemented |
| Controlled plaintext release | Implemented | Implemented |
| Dedicated performance monitor | Not included | Included |
| Wrapper-level cycle counters | Not included | Included |
| Core-level measurement logic | Not included | Included |
| GPIO counter readback | Not included | Addresses 54–61 |

The Basic reference implementation is preserved under the Git tag `basys3-basic-v1.1`.

The Performance architecture enables investigation of the hardware overhead associated with performance instrumentation.

The actual differences in LUTs, flip-flops, occupied slices, timing, and estimated power must be established using new synthesis and implementation reports.

---

## Verification Scope and Reproducibility

The Performance implementation has recorded passing results for eight simulation workflows, covering:

- Standalone performance-monitor behavior.
- Full encryption KAT regression.
- Encryption performance regression.
- Encryption core-level measurements.
- Full decryption-core KAT regression.
- Negative authentication and corrupted-input testing.
- Decryption wrapper integration.
- Decryption core-level measurements.

The core-level testbenches use VHDL-2008 hierarchical external aliases to observe internal measurement signals.

Independent execution of all simulation scripts from clean compilation libraries remains part of the reproducibility review.

Current simulation results do not establish:

- Physical FPGA correctness.
- Complete external GPIO timing closure.
- Preservation of unused internal counters after synthesis.
- Measured maximum operating frequency.
- Physical board power consumption.
- Side-channel resistance.

FPGA implementation reports and functional hardware verification are complete on DE10-Lite. The full physical FPGA regressions passed: 1,089/1,089 encryption and 1,122/1,122 decryption/authentication tests (561 valid and 561 invalid TAG); hardware cycle counts and host times are archived. Each valid/invalid decryption pair has equal measured cycles in the tested cases. See the [encryption log](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/tree/altera-performance/reports/encryption/hardware) and [decryption log](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/tree/altera-performance/reports/decryption/hardware).

### Regression Requirements

Changes to shared components require appropriate regression testing.

| Modified component | Required regression scope |
|---|---|
| `ascon_pack.vhd` | Encryption and decryption suites |
| `ASCON_ROUND.vhd` | Encryption and decryption suites |
| `ASCON_PERMUTATION.vhd` | Encryption and decryption suites |
| `ASCON_PERFORMANCE_MONITOR.vhd` | Standalone monitor and both wrapper-level and core-level measurement suites |
| Encryption core or wrapper | Encryption functional and performance suites |
| Decryption core or wrapper | Decryption functional, authentication, integration, and performance suites |

Preserve the matching source revision, constraints, tool versions, implementation settings, and Vivado reports when creating a reference release.

---

## Related Documentation

| Document | Purpose |
|---|---|
| [../README.md](../README.md) | Project overview and Performance implementation status |
| [../simulation/README.md](../simulation/README.md) | Simulation workflows and verification results |
| [../constraints/README.md](../constraints/README.md) | FPGA pin assignments, clock constraints, and interface timing |
| [../software/README.md](../software/README.md) | Raspberry Pi control and performance readback |
| [../scripts/README.md](../scripts/README.md) | Automated FPGA build workflows |
| [../reports/README.md](../reports/README.md) | Implementation reports and comparative evaluation |

---

**Implementation variant:** Performance  
**Hardware description language:** VHDL-2008  
**Target FPGA:** Xilinx Artix-7 `xc7a35tcpg236-1`  
**Development board:** Digilent Basys3  
**Target clock:** 100 MHz  
**Git branch:** `performance`  
**Reference implementation:** `basys3-basic-v1.1`  
**Basys3 reference release:** `basys3-performance-v1.0`