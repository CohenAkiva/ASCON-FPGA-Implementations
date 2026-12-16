# Basic FPGA Bitstreams — Altera MAX 10

## Target and Reference Builds

This branch targets the Terasic DE10-Lite, MAX 10 `10M50DAF484C7G`, in Quartus Prime Lite 25.1std.0 Build 1129, with a 50 MHz clock. Encryption and decryption require separate FPGA configurations.

| Direction | Artifact path | Status |
|---|---|---|
| Encryption | `encryption/20261216_164705/ascon_basic_encrypt.sof` | Clean-source reference build; hardware verification pending |
| Decryption | — | Quartus build pending |

### Bitstream File Verification

| Parameter | Encryption |
|---|---|
| Build ID | 20261216_164705 |
| Format | SRAM Object File (SOF) |
| Recorded source commit | `3626e78e135cc16ce6e56c972ebd2f03eec4bffb` |
| Local file availability | Confirmed by recorded build and directory listing |
| Exact file size | Not yet recorded here |
| GitHub availability | Publication to be verified after commit and push |
| Physical ASCON programming and verification | Pending |

The build started from a clean working tree at the recorded commit. Its full-file SHA-256 was verified locally using CertUtil:

```text
85df17a0a382301c49ae0053b4854cbbdad2e1b1d3bbd6bc65bb39934257dda7
```

The earlier trial (20261216_160616) is preserved in [Git history](https://github.com/CohenAkiva/ASCON-FPGA-Implementations/commit/3626e78e135cc16ce6e56c972ebd2f03eec4bffb), with the same reported utilization, internal timing and power results. The complete SOF hashes differ; internal payload equality has not been verified. See the corresponding [build reports](../reports/encryption/20261216_164705/) and local source snapshot described in `build_info.txt`.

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

The selected reference build was generated from a clean commit and its SHA-256 is recorded above. To recheck the hash or obtain the exact file size, use PowerShell:

```powershell
Get-FileHash -Algorithm SHA256 "bitstreams/encryption/20261216_164705/ascon_basic_encrypt.sof"
(Get-Item "bitstreams/encryption/20261216_164705/ascon_basic_encrypt.sof").Length
```

Substitute the intended build ID for a later build. The commands are instructions, not previously recorded results.

See [build automation](../scripts/README.md) and [implementation reports](../reports/README.md).
