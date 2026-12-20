
#!/usr/bin/env python3
"""ASCON Performance - Encryption KAT and performance runner.

Target: Raspberry Pi 5 + Terasic DE10-Lite (MAX 10)
FPGA clock: 50 MHz
"""

import argparse
import csv
import re
import time
from pathlib import Path
from gpiozero import OutputDevice, InputDevice
from gpiozero.pins.lgpio import LGPIOFactory


# GPIO configuration (BCM numbering)
ADDR_PINS = [17, 27, 22, 23, 24, 25]
DATA_IN_PINS = [5, 6, 13, 19, 26, 12, 16, 20]
DATA_OUT_PINS = [21, 4, 18, 14, 15, 7, 8, 9]

TO_WRITE_PIN = 10
TO_READ_PIN = 11

CLOCK_HZ = 50_000_000

# Register addresses
REG_COMMAND = 48
REG_STATUS = 49
REG_DATA_BYTES = 50
REG_FLAGS = 51
REG_HAS_AD = 52
REG_RESULT_BYTES = 53
REG_LAST_CYCLES = 54
REG_TOTAL_CYCLES = 58


class Bus:

    def __init__(self, hold_s=0.005):
        self.hold_s = hold_s
        self.factory = LGPIOFactory()
        self.devices = []

        try:
            self.addr = [self.make_output(p) for p in ADDR_PINS]
            self.din = [self.make_output(p) for p in DATA_IN_PINS]
            self.dout = [self.make_input(p) for p in DATA_OUT_PINS]
            self.wr = self.make_output(TO_WRITE_PIN)
            self.rd = self.make_output(TO_READ_PIN)
        except Exception:
            self.close()
            raise

    def make_output(self, pin):
        device = OutputDevice(
            pin,
            initial_value=False,
            pin_factory=self.factory
        )
        self.devices.append(device)
        return device

    def make_input(self, pin):
        device = InputDevice(
            pin,
            pull_up=None,
            active_state=True,
            pin_factory=self.factory
        )
        self.devices.append(device)
        return device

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
        time.sleep(self.hold_s)

        self.rd.on()
        time.sleep(self.hold_s)

        value = sum(
            int(pin.value) << i
            for i, pin in enumerate(self.dout)
        )

        self.rd.off()
        time.sleep(self.hold_s)

        return value

    def write_bytes(self, base, payload):
        for i, byte in enumerate(payload):
            self.write(base + i, byte)

    def read_bytes(self, base, n):
        return bytes(
            self.read(base + i)
            for i in range(n)
        )

    def read_u32(self, base):
        return int.from_bytes(
            self.read_bytes(base, 4),
            byteorder="little"
        )

    def read_last_cycles(self):
        return self.read_u32(REG_LAST_CYCLES)

    def read_total_cycles(self):
        return self.read_u32(REG_TOTAL_CYCLES)

    def wait_idle(self, timeout=5.0):
        deadline = time.monotonic() + timeout

        while time.monotonic() < deadline:
            status = self.read(REG_STATUS)

            if status & 0x08:
                raise RuntimeError(
                    f"FPGA ERROR: STATUS=0x{status:02X}"
                )

            if status & 0x01:
                return status

            time.sleep(0.01)

        raise TimeoutError("FPGA not ready")

    def initialize(self, key, nonce, has_ad):
        self.write_bytes(0, key)
        self.write_bytes(16, nonce)

        self.write(REG_HAS_AD, int(has_ad))
        self.write(REG_COMMAND, 1)

        self.wait_idle()

        return self.read_last_cycles()

    def block(self, payload, is_ad, is_last):
        if len(payload) > 16:
            raise ValueError("Block exceeds 16 bytes")

        self.write_bytes(32, payload)
        self.write(REG_DATA_BYTES, len(payload))

        flags = int(is_ad) | (int(is_last) << 1)

        self.write(REG_FLAGS, flags)
        self.write(REG_COMMAND, 2)

        status = self.wait_idle()
        cycles = self.read_last_cycles()

        ciphertext = b""

        if not is_ad:

            if not (status & 0x02):
                raise RuntimeError("Ciphertext not valid")

            n = self.read(REG_RESULT_BYTES)

            if n != len(payload):
                raise RuntimeError(
                    f"Unexpected result length: {n}"
                )

            ciphertext = self.read_bytes(0, n)

        return ciphertext, status, cycles

    def encrypt(self, key, nonce, ad, pt):

        start_time = time.perf_counter_ns()

        init_cycles = self.initialize(
            key, nonce, bool(ad)
        )

        ad_cycles = 0
        pt_cycles = 0

        # Associated-data processing
        for offset in range(0, len(ad), 16):

            chunk = ad[offset:offset + 16]

            _, _, cycles = self.block(
                chunk,
                True,
                offset + 16 >= len(ad)
            )

            ad_cycles += cycles

        # Plaintext processing
        ciphertext = bytearray()

        offsets = range(0, len(pt), 16) if pt else [0]

        for offset in offsets:

            chunk = pt[offset:offset + 16]

            block_ct, status, cycles = self.block(
                chunk,
                False,
                offset + 16 >= len(pt)
            )

            ciphertext.extend(block_ct)
            pt_cycles += cycles

        if not (status & 0x04):
            raise RuntimeError("Authentication tag not ready")

        tag = self.read_bytes(16, 16)

        total_cycles = self.read_total_cycles()

        host_time_ns = (
            time.perf_counter_ns() - start_time
        )

        calculated_total = (
            init_cycles + ad_cycles + pt_cycles
        )

        if total_cycles == 0:
            raise RuntimeError(
                "Zero cycle count. Check Performance bitstream."
            )

        if total_cycles != calculated_total:
            raise RuntimeError(
                f"Counter mismatch: FPGA={total_cycles}, "
                f"calculated={calculated_total}"
            )

        latency_ns = total_cycles * 1e9 / CLOCK_HZ

        throughput_mbps = (
            len(pt) * 8 * CLOCK_HZ
            / total_cycles / 1e6
        )

        host_throughput_mbps = (
            len(pt) * 8 * 1000 / host_time_ns
        )

        return {
            "ciphertext": bytes(ciphertext),
            "tag": tag,
            "init_cycles": init_cycles,
            "ad_cycles": ad_cycles,
            "pt_cycles": pt_cycles,
            "total_cycles": total_cycles,
            "latency_ns": latency_ns,
            "throughput_mbps": throughput_mbps,
            "host_time_ms": host_time_ns / 1e6,
            "host_throughput_mbps": host_throughput_mbps
        }

    def close(self):
        for device in reversed(self.devices):
            device.close()

        self.factory.close()


def parse_kats(path):

    content = Path(path).read_text(encoding="ascii")

    for entry in re.split(r"\n\s*\n", content):

        fields = dict(re.findall(
            r"^\s*(Count|Key|Nonce|PT|AD|CT)"
            r"\s*=\s*([0-9a-fA-F]*)\s*$",
            entry,
            re.M
        ))

        if len(fields) == 6:

            yield {
                k: int(v) if k == "Count"
                else bytes.fromhex(v)
                for k, v in fields.items()
            }


def main():

    parser = argparse.ArgumentParser(
        description="ASCON Performance encryption KAT runner"
    )

    parser.add_argument("kat_file")
    parser.add_argument("--count", type=int)
    parser.add_argument("--limit", type=int, default=10)
    parser.add_argument("--hold-ms", type=float, default=5.0)

    parser.add_argument(
        "--output",
        default="ascon_encrypt_performance.csv"
    )

    args = parser.parse_args()

    if args.limit < 1 or args.hold_ms < 1:
        parser.error("--limit and --hold-ms must be >= 1")

    cases = [
        c for c in parse_kats(args.kat_file)
        if args.count is None or c["Count"] == args.count
    ]

    if args.count is None:
        cases = cases[:args.limit]

    if not cases:
        parser.error("No matching KAT cases")

    print("ASCON Performance - Encryption")
    print("Check wiring and Performance bitstream.")
    print("Press and release DE10-Lite KEY0.")

    input("Press ENTER to start...")

    columns = [
        "count",
        "ad_bytes",
        "pt_bytes",
        "passed",
        "init_cycles",
        "ad_cycles",
        "pt_cycles",
        "total_cycles",
        "latency_ns",
        "throughput_mbps",
        "host_time_ms",
        "host_throughput_mbps"
    ]

    bus = Bus(args.hold_ms / 1000)

    passed_count = 0

    try:

        with open(
            args.output, "w", newline="", encoding="utf-8"
        ) as report:

            writer = csv.DictWriter(
                report, fieldnames=columns
            )

            writer.writeheader()

            for case in cases:

                result = bus.encrypt(
                    case["Key"],
                    case["Nonce"],
                    case["AD"],
                    case["PT"]
                )

                expected_ct = case["CT"][:-16]
                expected_tag = case["CT"][-16:]

                passed = (
                    result["ciphertext"] == expected_ct
                    and result["tag"] == expected_tag
                )

                print("-" * 55)

                print(
                    f"Count={case['Count']} "
                    f"AD={len(case['AD'])} "
                    f"PT={len(case['PT'])} "
                    f"{'PASS' if passed else 'FAIL'}"
                )

                print(f"INIT cycles  : {result['init_cycles']}")
                print(f"AD cycles    : {result['ad_cycles']}")
                print(f"PT cycles    : {result['pt_cycles']}")
                print(f"TOTAL cycles : {result['total_cycles']}")

                print(
                    f"FPGA latency : "
                    f"{result['latency_ns']:.1f} ns"
                )

                print(
                    f"Throughput   : "
                    f"{result['throughput_mbps']:.2f} Mbit/s"
                )

                print(
                    f"Host time    : "
                    f"{result['host_time_ms']:.3f} ms"
                )

                row = {
                    "count": case["Count"],
                    "ad_bytes": len(case["AD"]),
                    "pt_bytes": len(case["PT"]),
                    "passed": passed
                }

                row.update({
                    k: result[k]
                    for k in columns
                    if k in result
                })

                writer.writerow(row)
                report.flush()

                if not passed:

                    print("CT actual  :", result["ciphertext"].hex())
                    print("CT expected:", expected_ct.hex())

                    print("TAG actual :", result["tag"].hex())
                    print("TAG expect :", expected_tag.hex())

                    raise SystemExit(1)

                passed_count += 1

        print(f"ALL {passed_count} KAT CASES PASSED")

    finally:
        bus.close()

    print(f"Report saved to: {Path(args.output).resolve()}")


if __name__ == "__main__":
    main()
