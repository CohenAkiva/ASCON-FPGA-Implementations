# Basic FPGA Bitstreams — Altera MAX 10

## Target and Reference Builds

The selected encryption and decryption SOFs target the Terasic DE10-Lite MAX 10 `10M50DAF484C7G`, with Quartus Prime Lite 25.1std.0 Build 1129 and a 50 MHz board clock. They are separate FPGA configurations.

| Direction | Reference bitstream path | Status |
|---|---|---|
| Encryption | [ascon_basic_encrypt.sof](encryption/20261216_164705/ascon_basic_encrypt.sof) | Clean-source reference; hardware validation pending |
| Decryption | [ascon_basic_decrypt.sof](decryption/20261216_180843/ascon_basic_decrypt.sof) | Clean-source reference; hardware validation pending |

### Bitstream File Verification

| Parameter | Encryption | Decryption |
|---|---|---|
| Build ID | 20261216_164705 | 20261216_180843 |
| Source commit | `3626e78e135cc16ce6e56c972ebd2f03eec4bffb` | `5eeefbefdbbd06517bcfeaffe1309488439f8cfb` |
| Source working tree at build start | Clean | Clean |
| File format | SOF | SOF |
| Physical programming test | Pending | Pending |
| Hardware functional verification | Pending | Pending |

Both full-file SHA-256 hashes were obtained locally using CertUtil:

**Encryption**

```text
85df17a0a382301c49ae0053b4854cbbdad2e1b1d3bbd6bc65bb39934257dda7
```

**Decryption**

```text
a915838de10f708ca2f83d731e0038d30f12893aa8c2b984dc31b7243bbe03f5
```

Build metadata, source snapshot locations and reports are linked in [reports](../reports/README.md). The earlier trial builds are excluded from the active artifact tree. Their full SOF hashes differ from their respective references; internal payload equality has not been verified.

## Programming the DE10-Lite (planned)

After performing the electrical and interface reviews, use Quartus Programmer with the board's USB-Blaster JTAG interface. Select the matching MAX 10 device and the SOF for the direction under test. Confirm programming success and reset/communication behavior before executing the corresponding hardware test suite.

A JTAG-loaded SOF configures volatile logic; it does not program the persistent configuration flash. After power cycling, the board may load its previously stored configuration rather than this SOF. Permanent flash programming is a separate workflow. The earlier XOR demonstration does not establish ASCON programming or verification.

## GPIO and Functional Verification

Use the assignments in [constraints](../constraints/README.md) and logical Raspberry Pi mapping in [software](../software/README.md). Do not connect or test until the JP1 physical layout, electrical requirements, GPIO directions, ground reference, reset and safe timing sequence are validated.

Program the encryption SOF for encryption tests and the decryption SOF for decryption tests. After initial communication verification, run the smoke tests and full applicable KAT suites in the software documentation. Basic decryption supports at most 16 ciphertext bytes through the wrapper per authenticated transaction. Verify invalid-tag rejection and suppression of unauthenticated plaintext.

## Versioning and Release Policy

Keep a single active clean-source reference SOF and matching report directory per direction. Preserve superseded trial artifacts in Git history or a local archive. Record exact hashes of the programmed images together with hardware verification results.

To verify hashes in Windows Command Prompt:

```cmd
certutil -hashfile bitstreams/encryption/20261216_164705/ascon_basic_encrypt.sof SHA256
certutil -hashfile bitstreams/decryption/20261216_180843/ascon_basic_decrypt.sof SHA256
```

If RTL, pin assignments or timing constraints change, regenerate the relevant reference image and reports and repeat validation on that image. The current reference milestone is a completed FPGA build, not a hardware-validated release.

See [build automation](../scripts/README.md) and [implementation reports](../reports/README.md).
