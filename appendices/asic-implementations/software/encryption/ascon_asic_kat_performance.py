#!/usr/bin/env python3
"""ASIC-origin Performance encryption KAT runner (Raspberry Pi 5).

Adapted from Akiva's performance/software/encryption/ascon_kat_v2.py.
Only for tt_um_ascon_performance; never load onto an uninstrumented build.
"""
import argparse
import csv
import re
import time
from datetime import datetime
from pathlib import Path

ADDR_PINS = [17, 27, 22, 23, 24, 25]
DATA_IN_PINS = [5, 6, 13, 19, 26, 12, 16, 20]
DATA_OUT_PINS = [21, 4, 18, 14, 15, 7, 8, 9]
TO_WRITE_PIN, TO_READ_PIN = 10, 11
CLOCK_HZ = {"basys3": 100_000_000, "de10-lite": 50_000_000}

REG_BUFFER, REG_STATUS, REG_TAG = 0x00, 0x10, 0x20
REG_LAST_CYCLES, REG_TOTAL_CYCLES = 54, 58
REG_CORE_LAST_LATENCY, REG_CORE_LAST_ACTIVE, REG_CORE_TOTAL_ACTIVE = 0x11, 0x15, 0x19
REG_MEAS_ID, REG_MEAS_VERSION = 0x1D, 0x1E
READY_NONCE, READY_KEY, READY_AD, READY_PT, CT_READY, FINISHED, MEAS_BUSY = (
    1, 2, 4, 8, 16, 32, 64
)
COLUMNS = [
    "count", "ad_bytes", "pt_bytes", "passed", "init_cycles", "ad_cycles",
    "pt_cycles", "total_cycles", "latency_ns", "throughput_mbps",
    "host_time_ms", "host_throughput_mbps",
    "core_init_active", "core_ad_active", "core_pt_active", "core_total_active",
    "core_active_latency_ns", "clock_hz",
]


def expected_counts(adlen, ptlen):
    """Independent cycle schedule for the reviewed compact core, including padding."""
    init = 14 + int(adlen == 0)  # Nonce (1), key (13), optional AD-skip (1)
    ad = 0 if adlen == 0 else 9 * (adlen // 16 + 1)
    pt = 9 * (ptlen // 16) + 13
    core = 24 + (0 if adlen == 0 else 8 * (adlen // 16 + 1)) + 8 * (ptlen // 16)
    return init, ad, pt, init + ad + pt, core


class Bus:
    """Same BCM wiring as Akiva's Performance; reads remain combinational."""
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
        time.sleep(self.hold_s)
        self.wr.off()
        time.sleep(self.hold_s)

    def read(self, address):
        if not 0 <= address < 64:
            raise ValueError("Invalid address")
        self.bits(self.addr, address)
        # Keep the timing of Akiva's read routine; TO_READ is physically unused.
        time.sleep(self.hold_s)
        self.rd.on()
        time.sleep(self.hold_s)
        value = sum(int(pin.value) << i for i, pin in enumerate(self.dout))
        self.rd.off()
        time.sleep(self.hold_s)
        return value

    def close(self):
        for device in reversed(self.devices):
            device.close()
        self.factory.close()


class Performance:
    def __init__(self, bus, clock_hz):
        self.bus = bus
        self.clock_hz = clock_hz

    def read_bytes(self, base, n):
        return bytes(self.bus.read(base + i) for i in range(n))

    def read_u32(self, base):
        return int.from_bytes(self.read_bytes(base, 4), "little")

    def verify_build(self):
        signature = (self.bus.read(REG_MEAS_ID), self.bus.read(REG_MEAS_VERSION))
        if signature != (0xA5, 1):
            raise RuntimeError(f"Wrong Performance build: ID/version={signature!r}")

    def wait_status(self, mask, timeout=5.0):
        deadline = time.monotonic() + timeout
        status = 0
        while time.monotonic() < deadline:
            status = self.bus.read(REG_STATUS)
            if (status & mask) == mask and not status & MEAS_BUSY:
                return status
            time.sleep(0.001)
        raise TimeoutError(f"STATUS timeout mask=0x{mask:02X}, last=0x{status:02X}")

    def write_block(self, payload):
        if len(payload) > 16:
            raise ValueError("Block exceeds 16 bytes")
        # All 16 bytes written, so partial blocks never depend on old contents.
        for address, value in enumerate(payload.ljust(16, b"\0")):
            self.bus.write(REG_BUFFER + address, value)

    def command(self, control, next_ready, expected_cmd, expected_active):
        self.bus.write(REG_STATUS, control)
        self.wait_status(next_ready)
        cmd = self.read_u32(REG_LAST_CYCLES)
        elapsed = self.read_u32(REG_CORE_LAST_LATENCY)
        active = self.read_u32(REG_CORE_LAST_ACTIVE)
        if (cmd, elapsed, active) != (expected_cmd, expected_active, expected_active):
            raise RuntimeError(
                f"Command 0x{control:02X} counter mismatch: "
                f"cmd={cmd}/{expected_cmd} core latency={elapsed} "
                f"active={active}/{expected_active}"
            )
        return cmd, active

    def initialize(self, key, nonce, has_ad):
        if len(key) != 16 or len(nonce) != 16:
            raise ValueError("Key and nonce must be 16 bytes")
        self.wait_status(READY_NONCE)
        self.write_block(nonce)
        cmd, active = self.command(1, READY_KEY, 1, 0)
        self.write_block(key)
        c, a = self.command(1, READY_AD, 13, 12)
        cmd += c
        active += a
        if not has_ad:
            c, a = self.command(0x40, READY_PT, 1, 0)
            cmd += c
            active += a
        return cmd, active

    def block(self, payload, is_ad, is_last):
        n = len(payload)
        if n > 16 or (is_last and n == 16) or (not is_last and n != 16):
            raise ValueError("Last block must contain 0..15 bytes; otherwise exactly 16")
        self.wait_status(READY_AD if is_ad else READY_PT)
        self.write_block(payload)
        control = 1 | ((2 | (n << 2)) if is_last else 0)
        if is_ad:
            cycles, active = self.command(control, READY_PT if is_last else READY_AD, 9, 8)
            return b"", cycles, active
        cycles, active = self.command(
            control, CT_READY | (FINISHED if is_last else READY_PT),
            13 if is_last else 9, 12 if is_last else 8
        )
        return self.read_bytes(REG_BUFFER, n), cycles, active

    def encrypt(self, key, nonce, ad, pt):
        start_time = time.perf_counter_ns()
        init_cycles, core_init = self.initialize(key, nonce, bool(ad))
        ad_cycles = pt_cycles = core_ad = core_pt = 0

        if ad:
            # A nonempty aligned AD stream needs an explicit empty padded block.
            for offset in range(0, (len(ad) // 16) * 16, 16):
                _, c, a = self.block(ad[offset:offset + 16], True, False)
                ad_cycles += c
                core_ad += a
            _, c, a = self.block(ad[(len(ad) // 16) * 16:], True, True)
            ad_cycles += c
            core_ad += a

        ciphertext = bytearray()
        for offset in range(0, (len(pt) // 16) * 16, 16):
            ct, c, a = self.block(pt[offset:offset + 16], False, False)
            ciphertext.extend(ct)
            pt_cycles += c
            core_pt += a
        # Always send final partial/empty PT command, including aligned messages.
        ct, c, a = self.block(pt[(len(pt) // 16) * 16:], False, True)
        ciphertext.extend(ct)
        pt_cycles += c
        core_pt += a
        self.wait_status(FINISHED)
        tag = self.read_bytes(REG_TAG, 16)
        total = self.read_u32(REG_TOTAL_CYCLES)
        core_total = self.read_u32(REG_CORE_TOTAL_ACTIVE)
        host_time_ns = time.perf_counter_ns() - start_time
        expected = expected_counts(len(ad), len(pt))
        if (init_cycles, ad_cycles, pt_cycles, total, core_total) != expected:
            raise RuntimeError(f"Unexpected phase totals: measured={(init_cycles, ad_cycles, pt_cycles, total, core_total)}, expected={expected}")
        if total != init_cycles + ad_cycles + pt_cycles or core_total != core_init + core_ad + core_pt:
            raise RuntimeError("Counter sum mismatch")
        return {
            "ciphertext": bytes(ciphertext), "tag": tag,
            "init_cycles": init_cycles, "ad_cycles": ad_cycles, "pt_cycles": pt_cycles,
            "total_cycles": total, "latency_ns": total * 1e9 / self.clock_hz,
            "throughput_mbps": len(pt) * 8 * self.clock_hz / total / 1e6,
            "host_time_ms": host_time_ns / 1e6,
            "host_throughput_mbps": len(pt) * 8 * 1000 / max(host_time_ns, 1),
            "core_init_active": core_init, "core_ad_active": core_ad,
            "core_pt_active": core_pt, "core_total_active": core_total,
            "core_active_latency_ns": core_total * 1e9 / self.clock_hz,
            "clock_hz": self.clock_hz,
        }


def parse_kats(path):
    content = Path(path).read_text(encoding="ascii")
    for entry in re.split(r"\n\s*\n", content.strip()):
        fields = dict(re.findall(
            r"^\s*(Count|Key|Nonce|PT|AD|CT)\s*=\s*([0-9a-fA-F]*)\s*$",
            entry, re.M
        ))
        if len(fields) != 6:
            raise ValueError("Malformed KAT record")
        case = {k: int(v) if k == "Count" else bytes.fromhex(v) for k, v in fields.items()}
        if len(case["Key"]) != 16 or len(case["Nonce"]) != 16 or len(case["CT"]) != len(case["PT"]) + 16:
            raise ValueError(f"Malformed KAT Count={case['Count']}")
        yield case


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("kat_file", type=Path)
    parser.add_argument("--board", required=True, choices=CLOCK_HZ)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--count", type=int)
    group.add_argument("--limit", type=int, default=10)
    group.add_argument("--all", action="store_true")
    parser.add_argument("--hold-ms", type=float, default=5.0)
    parser.add_argument("--output", type=Path, help="CSV path; companion TXT is automatic")
    parser.add_argument("--bitstream-sha256", default="not recorded")
    args = parser.parse_args()
    if args.limit < 1 or args.hold_ms < 1:
        parser.error("--limit and --hold-ms must be >= 1")
    if args.bitstream_sha256 != "not recorded" and not re.fullmatch(r"[0-9a-fA-F]{64}", args.bitstream_sha256):
        parser.error("--bitstream-sha256 must be a 64-digit SHA-256")
    cases = list(parse_kats(args.kat_file))
    if args.count is not None:
        cases = [c for c in cases if c["Count"] == args.count]
    elif not args.all:
        cases = cases[:args.limit]
    if not cases:
        parser.error("No matching KAT cases")
    csv_path = args.output or Path(f"asic_performance_{args.board}_{datetime.now():%Y%m%d_%H%M%S}.csv")
    if csv_path.suffix.lower() != ".csv":
        parser.error("--output must end in .csv")
    txt_path = csv_path.with_suffix(".txt")
    if csv_path.exists() or txt_path.exists():
        parser.error("Refusing to overwrite existing reports; choose a new --output")
    csv_path.parent.mkdir(parents=True, exist_ok=True)

    print("Verify common GND, 3.3 V GPIO wiring and instrumented Performance bitstream.")
    print("Press and release " + ("Basys3 BTNC (RESET)." if args.board == "basys3" else "DE10-Lite KEY0 (RESET)."))
    input("Press ENTER to start...")
    completed = passed = failed = 0
    bus = None
    interrupted = False
    with csv_path.open("x", newline="", encoding="utf-8") as csv_file, txt_path.open("x", encoding="utf-8") as report:
        writer = csv.DictWriter(csv_file, fieldnames=COLUMNS)
        writer.writeheader()
        csv_file.flush()

        def log(message):
            print(message, flush=True)
            print(message, file=report, flush=True)

        log(f"ASIC-origin Performance | {args.board} | CLK={CLOCK_HZ[args.board]} Hz")
        log(f"Upstream RTL: 1660c3c3c377fb716d26f594bf8e45191114b750 | measurement map v1")
        log(f"Bitstream SHA-256 (operator supplied): {args.bitstream_sha256}")
        log(f"KAT: {args.kat_file.resolve()} | selected={len(cases)} | GPIO hold={args.hold_ms} ms")
        try:
            bus = Bus(args.hold_ms / 1000)
            perf = Performance(bus, CLOCK_HZ[args.board])
            perf.verify_build()
            for case in cases:
                ct_expected, tag_expected = case["CT"][:-16], case["CT"][-16:]
                try:
                    result = perf.encrypt(case["Key"], case["Nonce"], case["AD"], case["PT"])
                    ok = result["ciphertext"] == ct_expected and result["tag"] == tag_expected
                    row = {"count": case["Count"], "ad_bytes": len(case["AD"]),
                           "pt_bytes": len(case["PT"]), "passed": ok}
                    row.update({k: result[k] for k in COLUMNS if k in result})
                    writer.writerow(row)
                    csv_file.flush()
                    completed += 1
                    if ok:
                        passed += 1
                    else:
                        failed += 1
                    log(f"Count={case['Count']} AD={len(case['AD'])} PT={len(case['PT'])} {'PASS' if ok else 'FAIL'}")
                    log(f" INIT={result['init_cycles']} AD={result['ad_cycles']} PT={result['pt_cycles']} TOTAL={result['total_cycles']} CORE_ACTIVE={result['core_total_active']}")
                    log(f" FPGA latency={result['latency_ns']:.1f} ns; throughput={result['throughput_mbps']:.2f} Mbit/s; host={result['host_time_ms']:.3f} ms")
                    if not ok:
                        log(f" CT actual={result['ciphertext'].hex()} expected={ct_expected.hex()}")
                        log(f" TAG actual={result['tag'].hex()} expected={tag_expected.hex()}")
                        break
                except Exception as exc:
                    failed += 1
                    completed += 1
                    writer.writerow({"count": case["Count"], "ad_bytes": len(case["AD"]),
                                     "pt_bytes": len(case["PT"]), "passed": False,
                                     "clock_hz": CLOCK_HZ[args.board]})
                    csv_file.flush()
                    log(f"Count={case['Count']} ERROR {type(exc).__name__}: {exc}")
                    break
        except KeyboardInterrupt:
            interrupted = True
            log("Interrupted; completed rows retained.")
        except Exception as exc:
            log(f"RUN ERROR {type(exc).__name__}: {exc}")
        finally:
            if bus is not None:
                bus.close()
            log(f"FINAL SUMMARY: {passed} PASS, {failed} FAIL, {completed} EXECUTED; {len(cases)} KAT vectors selected")
            if passed == len(cases) and not interrupted:
                log(f"ALL {passed} KAT AND CYCLE COUNTER CASES PASSED")
            log(f"Text report: {txt_path.resolve()}\nCSV report : {csv_path.resolve()}")
    return 0 if passed == len(cases) and not interrupted else 1


if __name__ == "__main__":
    raise SystemExit(main())
