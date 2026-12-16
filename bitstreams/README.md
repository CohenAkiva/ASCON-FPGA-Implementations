# Basic FPGA Bitstreams — Altera MAX 10

## Target and Reference Builds

This branch targets the Terasic DE10-Lite, MAX 10 `10M50DAF484C7G`, in Quartus Prime Lite 25.1std.0 Build 1129, with a 50 MHz clock. Encryption and decryption require separate FPGA configurations.

| Direction | Artifact path | Status |
|---|---|---|
| Encryption | `encryption/20261216_160616/ascon_basic_encrypt.sof` | Generated locally; trial build; hardware verification pending |
| Decryption | — | Quartus build pending |

### Bitstream File Verification

| Parameter | Encryption |
|---|---|
| Build ID | 20261216_160616 |
| Format | SRAM Object File (SOF) |
| Recorded base source commit | `d49288115ff5f49844abe837b06cb3a687f7ba98` |
| Local file availability | Confirmed by recorded build and directory listing |
| Exact file size and SHA-256 | Not yet recorded here |
| GitHub availability | Not yet verified |
| Physical ASCON programming and verification | Pending |

The build used modified/untracked input files; the commit alone does not identify its exact inputs. See the corresponding [build reports](../reports/encryption/20261216_160616/) and local source snapshot described in `build_info.txt`.

## Programming the DE10-Lite (planned)

After reviewing the image and constraints, use Quartus Programmer with the board's USB-Blaster JTAG interface to select the target MAX 10 device and matching encryption SOF. Confirm the programming result before any functional tests.

A JTAG-loaded SOF configures volatile logic; it does not program the persistent configuration flash. After power cycling, the board may load its previously stored configuration rather than this SOF. Persistent flash programming is a different workflow and is outside this milestone. Do not infer flash programming from successful SOF generation or JTAG loading.

The earlier XOR demonstration is not evidence of ASCON programming or verification.

## GPIO and Functional Verification

The current pin assignments are documented in [constraints](../constraints/README.md); the inherited logical GPIO assignments and test scripts are in [software](../software/README.md).

Do not connect the Raspberry Pi or execute its hardware test commands until the board-level electrical requirements, JP1 pinout, GPIO directions, reset source and safe timing sequence are validated. After the interface has been reviewed and initial communication verified, the encryption smoke test can be followed by the ten-case and full KAT tests described in the software documentation.

No Altera decryption SOF exists yet. Do not use an encryption SOF to test decryption.

Store hardware results separately from build artifacts, recording the exact artifact and build ID used.

## Versioning and Release Policy

Preserve each selected SOF alongside its matching timestamped report directory. Do not overwrite existing builds. Keep Quartus generated working databases outside Git, while retaining selected output reports, logs and SOF files.

The initial trial is not a clean-source reference release. After committing the reviewed source configuration, rerun the automated build and record the artifact's exact file size and SHA-256, e.g. in PowerShell:

```powershell
Get-FileHash -Algorithm SHA256 "bitstreams/encryption/20261216_160616/ascon_basic_encrypt.sof"
(Get-Item "bitstreams/encryption/20261216_160616/ascon_basic_encrypt.sof").Length
```

Substitute the intended build ID for a later build. The commands are instructions, not previously recorded results.

See [build automation](../scripts/README.md) and [implementation reports](../reports/README.md).
