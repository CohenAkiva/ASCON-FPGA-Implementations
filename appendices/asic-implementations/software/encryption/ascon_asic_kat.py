#!/usr/bin/env python3
"""GPIO encryption KAT runner for Shlomo Abrams' official uninstrumented ASIC RTL.

Uses Akiva Cohen's existing Raspberry Pi 5 BCM wiring, and the compact
tt_um_ascon register protocol (upstream 1660c3c). No performance counters.
"""
import argparse
import csv
import hashlib
import math
import re
import time
from datetime import datetime
from pathlib import Path

ADDR_PINS = [17, 27, 22, 23, 24, 25]
DATA_IN_PINS = [5, 6, 13, 19, 26, 12, 16, 20]
DATA_OUT_PINS = [21, 4, 18, 14, 15, 7, 8, 9]
TO_WRITE_PIN, TO_READ_PIN = 10, 11
UPSTREAM = "1660c3c3c377fb716d26f594bf8e45191114b750"
KAT_SHA256 = "bbbc34692fe05e5fda0a3b025585622ab3e3747495e5e3655b29aae8c2a4bd33"
BOARDS = {
    "basys3": ("20261227_104533", "ascon_asic_encrypt.bit", 100_000_000,
               "08a9b7d44a8a57ad34a2aa9d516a9b1e221435be82d55d146815d0fe9024d556", "BTNC"),
    "de10-lite": ("20261227_113222", "ascon_asic_encrypt.sof", 50_000_000,
                  "2405be21f4aa0dfc20d649d53bf8bf3d1febdd4349866dcf3b4e6ff7aa707d21", "KEY0"),
}
REG_BUFFER, REG_STATUS, REG_TAG = 0x00, 0x10, 0x20
READY_NONCE, READY_KEY, READY_AD, READY_PT, CT_READY, FINISHED = (1, 2, 4, 8, 16, 32)
COLUMNS = ["count", "ad_bytes", "pt_bytes", "passed", "ct_ok", "tag_ok",
           "expected_ct", "actual_ct", "expected_tag", "actual_tag", "error"]


class Bus:
    """Existing Pi GPIO wiring; only TO_WRITE is used by the RTL."""
    def __init__(self, hold_s=0.005):
        from gpiozero import OutputDevice, InputDevice
        from gpiozero.pins.lgpio import LGPIOFactory
        self.hold_s = hold_s
        self.factory = LGPIOFactory()
        self.devices = []
        try:
            def out(pin):
                d = OutputDevice(pin, initial_value=False, pin_factory=self.factory)
                self.devices.append(d)
                return d
            def inp(pin):
                d = InputDevice(pin, pull_up=None, active_state=True, pin_factory=self.factory)
                self.devices.append(d)
                return d
            self.addr = [out(p) for p in ADDR_PINS]
            self.din = [out(p) for p in DATA_IN_PINS]
            self.dout = [inp(p) for p in DATA_OUT_PINS]
            self.wr, self.rd = out(TO_WRITE_PIN), out(TO_READ_PIN)
        except Exception:
            self.close()
            raise

    @staticmethod
    def bits(pins, value):
        for i, pin in enumerate(pins):
            pin.value = (value >> i) & 1

    def write(self, address, value):
        if not 0 <= address < 64 or not 0 <= value < 256:
            raise ValueError("Invalid address or byte")
        self.bits(self.addr, address)
        self.bits(self.din, value)
        time.sleep(self.hold_s)
        self.wr.on()
        try:
            time.sleep(self.hold_s)
        finally:
            self.wr.off()
        time.sleep(self.hold_s)

    def read(self, address):
        if not 0 <= address < 64:
            raise ValueError("Invalid address")
        self.bits(self.addr, address)
        # Combinational read; TO_READ stays low.
        time.sleep(self.hold_s)
        return sum(int(pin.value) << i for i, pin in enumerate(self.dout))

    def close(self):
        for device in reversed(self.devices):
            device.close()
        self.factory.close()


class ASIC:
    def __init__(self, bus, timeout=5):
        self.bus = bus
        self.timeout = timeout

    def read_bytes(self, base, n):
        return bytes(self.bus.read(base + i) for i in range(n))

    def verify_reset(self):
        # The baseline has no build ID. Reserved addresses must read zero.
        reserved = self.read_bytes(0x11, 15)
        if any(reserved):
            raise RuntimeError("Reserved control addresses are nonzero; use the baseline, not Performance bitstream")
        status = self.bus.read(REG_STATUS)
        if status != READY_NONCE:
            raise RuntimeError(f"Expected reset STATUS=0x01, got 0x{status:02X}; check reset, wiring and bitstream")
        return status

    def wait_status(self, mask, phase):
        deadline = time.monotonic() + self.timeout
        status = 0
        while time.monotonic() < deadline:
            status = self.bus.read(REG_STATUS)
            if status & 0xC0:
                raise RuntimeError(f"{phase}: reserved STATUS bits set: 0x{status:02X}")
            if status & mask == mask:
                return status
            time.sleep(0.001)
        raise TimeoutError(f"{phase}: STATUS timeout mask=0x{mask:02X}, last=0x{status:02X}")

    def write_block(self, payload):
        if len(payload) > 16:
            raise ValueError("Block exceeds 16 bytes")
        for i, value in enumerate(payload.ljust(16, b"\0")):
            self.bus.write(REG_BUFFER + i, value)

    def block(self, payload, is_ad, is_last):
        n = len(payload)
        if n > 16 or (is_last and n == 16) or (not is_last and n != 16):
            raise ValueError("Last block must be 0..15 bytes; otherwise exactly 16")
        phase = "AD" if is_ad else "PT"
        self.wait_status(READY_AD if is_ad else READY_PT, phase + " ready")
        self.write_block(payload)
        self.bus.write(REG_STATUS, 1 | ((2 | (n << 2)) if is_last else 0))
        if is_ad:
            self.wait_status(READY_PT if is_last else READY_AD, "AD complete")
            return b""
        # Require CT ready and return-to-ready (or final tag); read shared
        # ciphertext before writing the next block or starting another packet.
        self.wait_status(CT_READY | (FINISHED | READY_NONCE if is_last else READY_PT),
                         "PT complete")
        return self.read_bytes(REG_BUFFER, n)

    def encrypt(self, key, nonce, ad, pt):
        if len(key) != 16 or len(nonce) != 16:
            raise ValueError("Key and nonce must be 16 bytes")
        self.wait_status(READY_NONCE, "nonce ready")
        self.write_block(nonce)
        self.bus.write(REG_STATUS, 1)
        self.wait_status(READY_KEY, "key ready")
        self.write_block(key)
        self.bus.write(REG_STATUS, 1)
        self.wait_status(READY_AD, "initialization complete")

        if not ad:
            self.bus.write(REG_STATUS, 0x40)
            self.wait_status(READY_PT, "AD skip complete")
        else:
            end = len(ad) // 16 * 16
            for off in range(0, end, 16):
                self.block(ad[off:off+16], True, False)
            self.block(ad[end:], True, True)
        ciphertext = bytearray()
        end = len(pt) // 16 * 16
        for off in range(0, end, 16):
            ciphertext.extend(self.block(pt[off:off+16], False, False))
        # Mandatory last partial/empty padded block, including aligned PT.
        ciphertext.extend(self.block(pt[end:], False, True))
        self.wait_status(FINISHED | READY_NONCE, "tag ready")
        return bytes(ciphertext), self.read_bytes(REG_TAG, 16)


def parse_kats(path):
    content = Path(path).read_text(encoding="ascii")
    cases, seen = [], set()
    for entry in re.split(r"\n\s*\n", content.strip()):
        fields = {}
        for line in entry.splitlines():
            match = re.fullmatch(r"\s*(Count|Key|Nonce|PT|AD|CT)\s*=\s*([0-9a-fA-F]*)\s*", line)
            if not match or match[1] in fields:
                raise ValueError("Malformed or duplicate KAT field")
            fields[match[1]] = match[2]
        if len(fields) != 6 or not fields["Count"].isdigit():
            raise ValueError("Malformed KAT record")
        case = {k: int(v) if k == "Count" else bytes.fromhex(v) for k, v in fields.items()}
        if (case["Count"] in seen or case["Count"] < 1 or len(case["Key"]) != 16 or
                len(case["Nonce"]) != 16 or len(case["CT"]) != len(case["PT"]) + 16):
            raise ValueError(f"Malformed KAT Count={case['Count']}")
        seen.add(case["Count"])
        cases.append(case)
    return cases


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("kat_file", type=Path)
    parser.add_argument("--board", required=True, choices=BOARDS)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--count", type=int)
    group.add_argument("--limit", type=int, default=10)
    group.add_argument("--all", action="store_true")
    parser.add_argument("--hold-ms", type=float, default=5.0)
    parser.add_argument("--output", type=Path, help="CSV path; companion TXT is automatic")
    parser.add_argument("--bitstream-sha256", help="Operator-verified SHA-256 of the programmed file")
    args = parser.parse_args()
    if args.limit < 1 or not math.isfinite(args.hold_ms) or args.hold_ms < 1:
        parser.error("--limit must be positive and --hold-ms must be finite and >= 1")
    build_id, program_file, clock, expected_hash, reset = BOARDS[args.board]
    if args.bitstream_sha256 is not None and args.bitstream_sha256.lower() != expected_hash:
        parser.error("SHA-256 does not match the archived baseline bitstream for this board")
    try:
        raw = args.kat_file.read_bytes()
        # Accept Windows checkout line-ending conversion, but not changed vectors.
        actual_kat_hash = hashlib.sha256(raw.replace(b"\r\n", b"\n")).hexdigest()
        if actual_kat_hash != KAT_SHA256:
            parser.error("KAT does not match archived 1089-vector dataset (LF-normalized SHA-256)")
        cases = parse_kats(args.kat_file)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    if len(cases) != 1089 or {c["Count"] for c in cases} != set(range(1, 1090)):
        parser.error("Expected complete archived KAT dataset")
    if args.count is not None:
        cases = [case for case in cases if case["Count"] == args.count]
    elif not args.all:
        cases = cases[:args.limit]
    if not cases:
        parser.error("No matching KAT cases")

    csv_path = args.output or Path(f"asic_baseline_{args.board}_{datetime.now():%Y%m%d_%H%M%S}.csv")
    if csv_path.suffix.lower() != ".csv":
        parser.error("--output must end in .csv")
    txt_path = csv_path.with_suffix(".txt")
    if csv_path.exists() or txt_path.exists():
        parser.error("Refusing to overwrite existing reports; choose a new --output")
    csv_path.parent.mkdir(parents=True, exist_ok=True)

    print(f"Use ONLY archived baseline {args.board}: {build_id}/{program_file}")
    print(f"Expected SHA-256: {expected_hash}")
    print("Verify common GND, 3.3 V GPIO and correct input/output wiring.")
    print(f"Press and release {reset}, then press ENTER to start.")
    input()
    bus = None
    completed = passed = failed = started = 0
    interrupted = False
    run_error = None
    with csv_path.open("x", newline="", encoding="utf-8") as csv_file, txt_path.open("x", encoding="utf-8") as report:
        writer = csv.DictWriter(csv_file, fieldnames=COLUMNS)
        writer.writeheader()
        csv_file.flush()

        def log(message):
            print(message, flush=True)
            print(message, file=report, flush=True)

        log(f"ASIC-origin baseline | {args.board} | nominal CLK={clock} Hz")
        log(f"Upstream RTL: {UPSTREAM}")
        log(f"Expected archived build: {build_id}/{program_file}")
        log(f"Expected archived bitstream SHA-256: {expected_hash}")
        log(f"Operator-verified bitstream SHA-256: {args.bitstream_sha256 or 'not provided'}")
        log("Baseline has no readable build ID; actual programming requires operator evidence.")
        log(f"KAT: {args.kat_file.resolve()} | SHA-256 (LF-normalized): {actual_kat_hash} | selected={len(cases)} | GPIO hold={args.hold_ms} ms")
        try:
            bus = Bus(args.hold_ms / 1000)
            driver = ASIC(bus)
            log(f"Reset STATUS=0x{driver.verify_reset():02X}; reserved control addresses zero")
            for case in cases:
                expected_ct, expected_tag = case["CT"][:-16], case["CT"][-16:]
                row = {"count": case["Count"], "ad_bytes": len(case["AD"]), "pt_bytes": len(case["PT"]),
                       "expected_ct": expected_ct.hex(), "expected_tag": expected_tag.hex()}
                started += 1
                try:
                    actual_ct, actual_tag = driver.encrypt(case["Key"], case["Nonce"], case["AD"], case["PT"])
                    row.update(actual_ct=actual_ct.hex(), actual_tag=actual_tag.hex(),
                               ct_ok=actual_ct == expected_ct, tag_ok=actual_tag == expected_tag)
                    ok = row["ct_ok"] and row["tag_ok"]
                    row["passed"] = ok
                except Exception as exc:
                    ok = False
                    row.update(passed=False, error=f"{type(exc).__name__}: {exc}")
                writer.writerow(row)
                csv_file.flush()
                completed += 1
                passed += int(ok)
                failed += int(not ok)
                log(f"Count={case['Count']} AD={len(case['AD'])} PT={len(case['PT'])} {'PASS' if ok else 'FAIL'}")
                if not ok:
                    if "error" in row:
                        log(row["error"])
                    else:
                        log(f"CT expected={row['expected_ct']} actual={row['actual_ct']}")
                        log(f"TAG expected={row['expected_tag']} actual={row['actual_tag']}")
                    log("Stopped on failure; reset before retrying.")
                    break
        except KeyboardInterrupt:
            interrupted = True
            log("Interrupted; completed rows retained.")
        except Exception as exc:
            run_error = f"{type(exc).__name__}: {exc}"
            log(f"RUN ERROR: {run_error}")
        finally:
            if bus is not None:
                try:
                    bus.close()
                except Exception as exc:
                    run_error = f"GPIO close error: {exc}"
                    log(run_error)
            log(f"FINAL SUMMARY: {passed} PASS, {failed} FAIL, {completed} EXECUTED; {len(cases)} KAT vectors selected")
            log(f"Started={started}; Unfinished={started-completed}; Not started={len(cases)-started}; Interrupted={interrupted}")
            if passed == len(cases) and not interrupted and run_error is None:
                log(f"ALL {passed} KAT CASES PASSED")
            log(f"Text report: {txt_path.resolve()}\nCSV report : {csv_path.resolve()}")
    return 0 if passed == len(cases) and not interrupted and run_error is None else 1


if __name__ == "__main__":
    raise SystemExit(main())
