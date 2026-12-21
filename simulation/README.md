# ASCON Simulation and Verification — Extended Decryption

**Altera port status:** The encryption wrapper testbench is adapted to `RESET_N`. The inherited decryption wrapper testbenches still require reset adaptation; the core testbenches remain unchanged. The simulation description below is inherited from Basys3 and does not represent a new Altera regression run.

## 1. Overview

This directory contains the VHDL testbenches and ModelSim execution scripts used to verify the Extended Decryption implementation of ASCON-AEAD128.

The verification architecture is based on the Basic reference implementation and introduces dedicated tests for the Two-Pass authenticated-decryption wrapper.

The verification objectives are:

- Preserve cryptographic correctness.
- Verify the external byte-oriented communication interface.
- Validate multi-block authenticated decryption.
- Verify plaintext suppression during the verification pass.
- Verify authentication-dependent authorization of the release pass.
- Validate block-by-block plaintext recovery.
- Verify error handling, reset behavior, and transaction continuity.
- Provide reproducible simulation workflows.

---

## 2. Directory Structure

```text
simulation/
├── README.md
├── encryption/
│   ├── run_v2_full.do
│   └── tb_wrapper_v2_full.vhd
└── decryption/
    ├── run_all_wrapper_two_pass.do
    ├── run_decrypt.do
    ├── run_decrypt_negative.do
    ├── run_wrapper_decrypt.do
    ├── run_wrapper_decrypt_extra.do
    ├── run_wrapper_decrypt_two_pass.do
    ├── tb_ascon_decrypt_negative.vhd
    ├── tb_ascon_decrypt_top_level.vhd
    ├── tb_wrapper_decrypt.vhd
    ├── tb_wrapper_decrypt_extra.vhd
    └── tb_wrapper_decrypt_two_pass.vhd
```

The simulation files are separated into encryption and authenticated-decryption verification environments.

---

## 3. Simulation Environment

| Parameter | Configuration |
|---|---|
| Simulator | ModelSim |
| Hardware description language | VHDL-2008 |
| Compilation command | `vcom -2008` |
| Simulation command | `vsim` |
| Simulation library | `work` |
| Target hardware platform | Digilent Basys3 |
| Reference algorithm | ASCON-AEAD128 |
| Verification method | Known Answer Tests and directed functional tests |

All simulation scripts should be executed from the repository root unless explicitly stated otherwise.

The encryption and decryption wrappers declare the same entity name, `wrapper`.

Therefore, encryption and decryption simulations must use the appropriate wrapper source files and should be executed in independent simulation sessions or libraries.

---

## 4. Known Answer Test Vectors

The repository includes the reference Known Answer Test (KAT) file:

```text
verification/KAT/LWC_AEAD_KAT_128_128.txt
```

Each KAT entry contains the following fields:

| Field | Description |
|---|---|
| `Count` | Test vector identifier |
| `Key` | 128-bit secret key |
| `Nonce` | 128-bit nonce |
| `PT` | Reference plaintext |
| `AD` | Associated data |
| `CT` | Ciphertext followed by the authentication tag |

The final 16 bytes of the `CT` field represent the authentication tag.

The configured full KAT range contains 1,089 vectors.

The test vectors cover different associated-data and plaintext lengths, including empty messages, partial blocks, complete blocks, and multi-block messages.

---

## 5. Verification Architecture

Verification is divided into two principal levels.

### Core-Level Verification

The cryptographic decryption core is tested independently of the external wrapper.

This level verifies the algorithm implementation and authentication behavior.

### Wrapper-Level Verification

The complete FPGA interface is tested through its byte-oriented external ports.

This level verifies:

- Register access.
- External read and write strobes.
- Key, nonce, and authentication-tag loading.
- Input-block submission.
- Transaction initialization.
- Status-register behavior.
- Verification and release sequencing.
- Plaintext accessibility.
- Authentication failure handling.

The separation between these verification levels allows cryptographic errors to be distinguished from wrapper and communication-control errors.

---

## 6. Encryption Verification

### Testbench

`encryption/tb_wrapper_v2_full.vhd`

### Execution Script

`encryption/run_v2_full.do`

The encryption verification environment is unchanged relative to the Basic reference implementation.

The testbench exercises the encryption wrapper through its external interface and compares the generated cryptographic outputs against reference test data.

### Execution

From the ModelSim Transcript:

```tcl
do simulation/encryption/run_v2_full.do
```

---

## 7. Decryption Core Verification

### 7.1 Positive KAT Verification

**Testbench:** `decryption/tb_ascon_decrypt_top_level.vhd`

**Execution script:** `decryption/run_decrypt.do`

This testbench verifies the standalone authenticated-decryption core using reference KAT vectors.

The verification includes plaintext recovery and authentication-tag validation.

The execution script supports configurable KAT ranges through:

```tcl
set FIRST_COUNT 1
set LAST_COUNT 1089
```

Individual vectors or smaller ranges may be selected for debugging.

The script also configures waveform visualization for the top-level interface, internal state, and permutation engine.

### Execution

```tcl
do simulation/decryption/run_decrypt.do
```

### 7.2 Negative Authentication Verification

**Testbench:** `decryption/tb_ascon_decrypt_negative.vhd`

**Execution script:** `decryption/run_decrypt_negative.do`

This verification suite evaluates authentication behavior under multiple fault conditions.

The execution script runs four independently configured fault modes over the selected KAT range.

Its objective is to verify correct authentication behavior for valid and modified cryptographic transactions.

### Execution

```tcl
do simulation/decryption/run_decrypt_negative.do
```

Both core-level decryption testbenches and their execution scripts are unchanged relative to Basic.

---

## 8. Two-Pass Wrapper Verification

All wrapper-level decryption simulations in this branch compile the Extended Decryption wrapper:

```text
rtl/interfaces/wrapper_decrypt_two_pass_draft.vhd
```

The underlying cryptographic decryption core remains unchanged.

### 8.1 Full Two-Pass KAT Verification

**Testbench:** `decryption/tb_wrapper_decrypt_two_pass.vhd`

**Execution script:** `decryption/run_wrapper_decrypt_two_pass.do`

This testbench implements a KAT-driven verification environment for the Two-Pass wrapper.

For each selected test vector, the testbench loads the required cryptographic parameters and performs the verification and release procedures.

### Verification Pass

The testbench:

1. Loads the key, nonce, and expected authentication tag.
2. Initializes the verification pass.
3. Submits associated-data and ciphertext blocks.
4. Checks that plaintext readback remains suppressed.
5. Checks the final verification result.

### Release Pass

Following successful verification, the testbench:

1. Initializes the release pass.
2. Replays the original associated data and ciphertext.
3. Retrieves recovered plaintext blocks.
4. Compares the recovered bytes against the reference plaintext.
5. Checks output lengths and final transaction status.

### KAT Range

The execution script defines:

```tcl
set FIRST_COUNT 1
set LAST_COUNT 1089
```

For initial debugging, a smaller range may be selected.

| FIRST_COUNT | LAST_COUNT | Purpose |
|---:|---:|---|
| 1 | 1 | Initial single-vector test |
| 1 | 34 | Reduced KAT regression |
| 1 | 1089 | Complete configured KAT range |

### Execution

```tcl
do simulation/decryption/run_wrapper_decrypt_two_pass.do
```

### Expected Success Message

```text
ALL TWO-PASS KAT VECTORS PASSED
```

The testbench also reports a KAT summary containing execution statistics.

---

## 9. Wrapper Integration Tests

**Testbench:** `decryption/tb_wrapper_decrypt.vhd`

**Execution script:** `decryption/run_wrapper_decrypt.do`

This directed verification suite contains nine integration scenarios.

| Test | Description |
|---:|---|
| 1 | Reject release initialization without successful verification |
| 2 | Valid KAT Count 1 |
| 3 | Valid KAT Count 2 |
| 4 | Valid KAT Count 34 |
| 5 | Valid KAT Count 50 |
| 6 | Valid KAT Count 529 |
| 7 | Reject an invalid authentication tag |
| 8 | Reject invalid ciphertext |
| 9 | Reject invalid associated data |

The suite verifies authentication status, plaintext accessibility, output lengths, and unauthorized-release rejection.

### Execution

```tcl
do simulation/decryption/run_wrapper_decrypt.do
```

### Expected Success Message

```text
ALL 9 TWO-PASS INTEGRATION TESTS PASSED
```

---

## 10. Additional Wrapper Regression Tests

**Testbench:** `decryption/tb_wrapper_decrypt_extra.vhd`

**Execution script:** `decryption/run_wrapper_decrypt_extra.do`

This suite contains six additional scenarios focused on transaction continuity, error recovery, and reset behavior.

| Test | Description |
|---:|---|
| 1 | Empty message |
| 2 | Valid transaction without reset |
| 3 | Invalid authentication tag following a valid transaction |
| 4 | Valid 15-byte transaction following an authentication failure |
| 5 | Reset clears status and plaintext accessibility |
| 6 | Invalid block length of 17 bytes is rejected |

These tests complement the full KAT verification and directed integration tests.

### Execution

```tcl
do simulation/decryption/run_wrapper_decrypt_extra.do
```

### Expected Success Message

```text
ALL 6 TWO-PASS EXTRA TESTS PASSED
```

---

## 11. Combined Two-Pass Verification

The following script provides a centralized execution sequence for the three wrapper-level decryption suites:

```text
simulation/decryption/run_all_wrapper_two_pass.do
```

The script executes:

1. Full Two-Pass KAT verification.
2. Directed wrapper integration tests.
3. Additional wrapper regression tests.

### Execution

```tcl
do simulation/decryption/run_all_wrapper_two_pass.do
```

### Configured Verification Scope

| Verification suite | Configured scenarios |
|---|---:|
| Two-Pass KAT verification | 1,089 |
| Directed integration tests | 9 |
| Additional regression tests | 6 |
| Total | 1,104 |

The total represents configured test executions rather than unique cryptographic vectors.

The combined script does not include encryption verification or standalone decryption-core verification.

Those suites must be executed separately when performing complete project verification.

The individual scripts include error-handling directives. Successful completion of the combined workflow must be confirmed through the simulator transcript and the final results of all three suites.

---

## 12. Recommended Simulation Workflow

### Step 1 — Open ModelSim

Start the simulator and open the Transcript window.

### Step 2 — Select the Repository Root

For the project author's local Windows environment:

```tcl
cd C:/FPGA_Projects/ASCON-FPGA-Implementations
```

Other users should substitute their own repository location.

### Step 3 — Verify Encryption

```tcl
do simulation/encryption/run_v2_full.do
```

### Step 4 — Verify the Decryption Core

```tcl
do simulation/decryption/run_decrypt.do
```

```tcl
do simulation/decryption/run_decrypt_negative.do
```

### Step 5 — Verify the Extended Decryption Wrapper

```tcl
do simulation/decryption/run_wrapper_decrypt_two_pass.do
```

```tcl
do simulation/decryption/run_wrapper_decrypt.do
```

```tcl
do simulation/decryption/run_wrapper_decrypt_extra.do
```

Independent simulation sessions are recommended when switching between configurations.

### Step 6 — Review Results

Review the ModelSim Transcript for:

- Compilation errors.
- Assertion failures.
- Status timeouts.
- Authentication failures.
- Plaintext mismatches.
- Test execution summaries.
- Final success messages.

Successful compilation alone does not establish successful functional verification.

---

## 13. RTL Compilation Dependencies

### Encryption Configuration

```text
ascon_pack.vhd
ASCON_ROUND.vhd
ASCON_PERMUTATION.vhd
ASCON_TOP_LEVEL.vhd
wrapper_encrypt.vhd
Encryption testbench
```

### Standalone Decryption Core

```text
ascon_pack.vhd
ASCON_ROUND.vhd
ASCON_PERMUTATION.vhd
ASCON_DECRYPT_TOP_LEVEL.vhd
Decryption core testbench
```

### Extended Decryption Wrapper

```text
ascon_pack.vhd
ASCON_ROUND.vhd
ASCON_PERMUTATION.vhd
ASCON_DECRYPT_TOP_LEVEL.vhd
wrapper_decrypt_two_pass_draft.vhd
Selected wrapper testbench
```

The execution scripts provide the required compilation order.

---

## 14. Comparison with the Basic Reference

| Verification component | Extended Decryption status |
|---|---|
| Encryption testbench | Unchanged |
| Encryption execution script | Unchanged |
| Positive decryption-core testbench | Unchanged |
| Negative decryption-core testbench | Unchanged |
| Decryption-core execution scripts | Unchanged |
| Wrapper integration testbench | Updated |
| Wrapper regression testbench | Updated |
| Wrapper execution scripts | Updated |
| Full Two-Pass KAT testbench | Added |
| Two-Pass KAT execution script | Added |
| Combined wrapper execution script | Added |

The Extended Decryption verification environment preserves the existing cryptographic reference tests while extending verification at the wrapper level.

This reflects the architectural decision to implement the Two-Pass mechanism without modifying the underlying cryptographic cores.

---

## 15. Trusted Replay and Verification Limitations

The Two-Pass wrapper assumes that the external host replays the same authenticated transaction during both passes.

The verification environment tests correct operation under this assumption.

Negative authentication tests verify rejection of invalid transactions and unauthorized plaintext-release requests.

However, these tests do not establish security against an adversarial host that modifies the transaction between the verification and release passes.

The wrapper does not independently retain and compare the complete first-pass transaction against the second-pass transaction.

A failed authentication check at the end of the release pass cannot revoke plaintext that has already been released.

Consequently, functional simulation must not be interpreted as:

- A formal security proof.
- Verification of replay integrity against a compromised host.
- Side-channel resistance verification.
- Physical clock-domain-crossing validation.
- FPGA timing verification.
- Physical GPIO communication verification.

---

## 16. Verification Status

The Two-Pass RTL development and functional simulation activities have been completed by the project author.

The simulation files are retained to support reproducibility and future regression testing.

The configured test counts and expected success messages documented above describe the verification environment. They are not independently recorded execution results.

| Activity | Status |
|---|---|
| Simulation environment development | Completed |
| Two-Pass functional simulation | Completed by project author |
| Release-specific transcript archiving | Pending |
| Release-specific verification summary | Pending |
| Physical FPGA verification | Pending |
| Raspberry Pi GPIO integration testing | Pending |

Physical verification will be performed when the Basys3 development board becomes available.

---

## 17. Related Documentation

| Resource | Description |
|---|---|
| [../README.md](../README.md) | Project overview |
| [../rtl/README.md](../rtl/README.md) | RTL architecture and security assumptions |
| [../verification/KAT/](../verification/KAT/) | Reference KAT vectors |
| [../constraints/](../constraints/) | FPGA constraints |
| [../software/](../software/) | Host communication software |
| [../docs/](../docs/) | Additional project documentation |

---

**Implementation variant:** Extended Decryption  
**Simulator:** ModelSim  
**Hardware description language:** VHDL-2008  
**Verification approach:** KAT and directed functional regression  
**Git branch:** `extended-decryption`  
**Reference architecture:** `basys3-basic-v1.1`  
**Planned release:** `basys3-extended-decryption-v1.0`