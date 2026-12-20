# Basic FPGA Bitstreams — Altera MAX 10

## Target and Reference Builds

The selected encryption and decryption SOFs target the Terasic DE10-Lite MAX 10 `10M50DAF484C7G`, with Quartus Prime Lite 25.1std.0 Build 1129 and a 50 MHz board clock. They are separate FPGA configurations with the onboard KEY0 active-low reset input.

| Direction | Reference bitstream path | Status |
|---|---|---|
| Encryption | [ascon_basic_encrypt.sof](encryption/20261217_152102/ascon_basic_encrypt.sof) | Clean-source reference; full encryption KAT regression passed |
| Decryption | [ascon_basic_decrypt.sof](decryption/20261217_152459/ascon_basic_decrypt.sof) | Clean-source reference; full decryption KAT regression passed |

### Bitstream File Verification

| Parameter | Encryption | Decryption |
|---|---|---|
| Build ID | 20261217_152102 | 20261217_152459 |
| Source commit | `8dda83dae8b0473432127f2627d28d6c9606a6ce` | `d3b7c7bad617e6a7768806800691c99e0514b0a6` |
| Source working tree at build start | Clean | Clean |
| File format | SOF | SOF |
| Assembler Checksum / JTAG Usercode | `0x004C290B` | `0x0050A265` |
| Physical programming test | Completed (operator-confirmed; no historical screenshot) | Completed (operator-confirmed; screenshot shows matching Checksum/Usercode and 100% Successful) |
| Hardware functional verification | 1,089/1,089 full regression | 1,122/1,122 full regression |

Both full-file SHA-256 hashes were obtained locally using CertUtil:

**Encryption**

```text
956178e2315c73aadc8606dca9301b44ba6d0b2330d2960876f9834494d0f8d8
```

**Decryption**

```text
d0e33b111ed8f39635c6b02a18013f7f53cc443f728168cda766a1074cb11397
```

Build metadata, source snapshot locations and reports are linked in [reports](../reports/README.md). The December 16 pre-KEY0 builds and earlier trial builds are superseded and excluded from the active artifact tree. The prior reference SOFs are retained in Git history. Do not use a pre-KEY0 SOF with the updated manual reset procedure.

The operator confirmed using both of these December 17 SOFs for the completed hardware tests. See [hardware results and provenance](../reports/README.md#hardware-verification). The archived SHA-256 values identify the reference files; the run logs do not independently capture the image hash. Both local file SHA-256 values were rechecked and matched, and the supplied decryption Programmer screenshot corroborates the selected final decryption build. See the hardware provenance section for limitations.

## Programming the DE10-Lite

After performing the electrical and interface reviews, use Quartus Programmer with the board's USB-Blaster JTAG interface. Select the matching MAX 10 device and the SOF for the direction under test. Confirm programming success and validate reset/communication behavior before executing the corresponding hardware test suite. The reference designs use KEY0 (press and release); no Raspberry Pi reset wire is required.

A JTAG-loaded SOF configures volatile logic; it does not program the persistent configuration flash. After power cycling, the board may load its previously stored configuration rather than this SOF. Permanent flash programming is a separate workflow. The earlier XOR demonstration does not establish ASCON programming or verification.

## GPIO and Functional Verification

Use the assignments in [constraints](../constraints/README.md) and logical Raspberry Pi mapping in [software](../software/README.md). Do not connect or test until the JP1 physical layout, electrical requirements, GPIO directions, ground reference, reset and safe timing sequence are validated.

Program the encryption SOF for encryption tests and the decryption SOF for decryption tests. After initial communication verification, run the smoke tests and full applicable KAT suites in the software documentation. Basic decryption supports at most 16 ciphertext bytes through the wrapper per authenticated transaction. Verify invalid-tag rejection and suppression of unauthenticated plaintext.

## Versioning and Release Policy

Keep a single active clean-source reference SOF and matching report directory per direction. Preserve superseded reference and trial artifacts in Git history or a local archive. Record exact hashes of the programmed images together with hardware verification results.

To verify hashes in Windows Command Prompt:

```cmd
certutil -hashfile bitstreams/encryption/20261217_152102/ascon_basic_encrypt.sof SHA256
certutil -hashfile bitstreams/decryption/20261217_152459/ascon_basic_decrypt.sof SHA256
```

If RTL, pin assignments or timing constraints change, regenerate the relevant reference image and reports and repeat validation on that image. The current reference milestone is a completed FPGA build with full functional hardware KAT verification. Formal electrical, CDC, reset-release and full external timing sign-off remain outside that milestone.

See [build automation](../scripts/README.md) and [implementation reports](../reports/README.md).
