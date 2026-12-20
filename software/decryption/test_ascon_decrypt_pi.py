
#!/usr/bin/env python3
"""ASCON Performance - Authenticated decryption hardware test.

Target: Raspberry Pi 5 + Terasic DE10-Lite (MAX 10)
FPGA clock: 50 MHz

Supports:
    - Positive authentication tests
    - Negative authentication tests
    - Multi-block associated data
    - Single ciphertext block (0-16 bytes)
    - Wrapper-level performance measurements
"""

import argparse
import time

from gpiozero import DigitalOutputDevice, DigitalInputDevice
from gpiozero.pins.lgpio import LGPIOFactory


# ------------------------------------------------------------------
# GPIO configuration (BCM numbering)
# ------------------------------------------------------------------

ADDR_PINS = [17, 27, 22, 23, 24, 25]
DATA_IN_PINS = [5, 6, 13, 19, 26, 12, 16, 20]
DATA_OUT_PINS = [21, 4, 18, 14, 15, 7, 8, 9]

READ_PIN = 11
WRITE_PIN = 10

CLOCK_HZ = 50_000_000


# ------------------------------------------------------------------
# Register addresses
# ------------------------------------------------------------------

REG_COMMAND = 48
REG_STATUS = 49
REG_DATA_BYTES = 50
REG_FLAGS = 51
REG_HAS_AD = 52
REG_RESULT_BYTES = 53

REG_LAST_CYCLES = 54
REG_TOTAL_CYCLES = 58

REG_TAG_BANK = 62


# ------------------------------------------------------------------
# STATUS register masks
# ------------------------------------------------------------------

STATUS_READY = 0x01
STATUS_VALID = 0x02
STATUS_DONE = 0x04
STATUS_ERROR = 0x08
STATUS_AUTH = 0x10


# ------------------------------------------------------------------
# Reference KAT Count 34
# ------------------------------------------------------------------

KEY = bytes.fromhex(
    "000102030405060708090A0B0C0D0E0F"
)

NONCE = bytes.fromhex(
    "101112131415161718191A1B1C1D1E1F"
)

CIPHERTEXT = bytes.fromhex("E8")
PLAINTEXT = bytes.fromhex("20")

TAG = bytes.fromhex(
    "DD576ABA1CD3E6FC704DE02AEDB79588"
)


# ------------------------------------------------------------------
# Raspberry Pi GPIO interface
# ------------------------------------------------------------------

class Interface:

    def __init__(self, hold_s=0.005):

        self.hold_s = hold_s
        self.factory = LGPIOFactory()

        self.outputs = []
        self.inputs = []

        try:

            self.addr = [
                self._out(pin) for pin in ADDR_PINS
            ]

            self.din = [
                self._out(pin) for pin in DATA_IN_PINS
            ]

            self.read_strobe = self._out(READ_PIN)
            self.write_strobe = self._out(WRITE_PIN)

            self.dout = [
                self._in(pin) for pin in DATA_OUT_PINS
            ]

        except Exception:
            self.close()
            raise

    def _out(self, pin):

        obj = DigitalOutputDevice(
            pin,
            active_high=True,
            initial_value=False,
            pin_factory=self.factory
        )

        self.outputs.append(obj)

        return obj

    def _in(self, pin):

        obj = DigitalInputDevice(
            pin,
            pull_up=None,
            active_state=True,
            pin_factory=self.factory
        )

        self.inputs.append(obj)

        return obj

    @staticmethod
    def set_bus(devices, value):

        for bit, device in enumerate(devices):

            if (value >> bit) & 1:
                device.on()
            else:
                device.off()

    def write(self, addr, value):

        if not 0 <= addr < 64:
            raise ValueError("Invalid address")

        if not 0 <= value < 256:
            raise ValueError("Invalid data byte")

        self.set_bus(self.addr, addr)
        self.set_bus(self.din, value)

        time.sleep(self.hold_s)

        self.write_strobe.on()
        time.sleep(self.hold_s)

        self.write_strobe.off()
        time.sleep(self.hold_s)

    def read(self, addr):

        if not 0 <= addr < 64:
            raise ValueError("Invalid address")

        self.set_bus(self.addr, addr)

        time.sleep(self.hold_s)

        self.read_strobe.on()
        time.sleep(self.hold_s)

        value = sum(
            int(dev.value) << bit
            for bit, dev in enumerate(self.dout)
        )

        self.read_strobe.off()
        time.sleep(self.hold_s)

        return value

    def write_bytes(self, base, values):

        for i, value in enumerate(values):
            self.write(base + i, value)

    def read_bytes(self, base, n):

        return bytes(
            self.read(base + i)
            for i in range(n)
        )

    # --------------------------------------------------------------
    # Performance counter readback
    # --------------------------------------------------------------

    def read_u32(self, base):

        return int.from_bytes(
            self.read_bytes(base, 4),
            byteorder="little"
        )

    def read_last_cycles(self):

        return self.read_u32(REG_LAST_CYCLES)

    def read_total_cycles(self):

        return self.read_u32(REG_TOTAL_CYCLES)

    # --------------------------------------------------------------
    # Status and command handling
    # --------------------------------------------------------------

    def wait_status(self, mask, expected, timeout_s=3.0):

        deadline = time.monotonic() + timeout_s
        last = 0

        while time.monotonic() < deadline:

            last = self.read(REG_STATUS)

            if last & STATUS_ERROR:

                raise RuntimeError(
                    f"FPGA ERROR: STATUS=0x{last:02X}"
                )

            if (last & mask) == expected:
                return last

            time.sleep(0.005)

        raise TimeoutError(
            f"STATUS timeout: mask=0x{mask:02X}, "
            f"expected=0x{expected:02X}, "
            f"last=0x{last:02X}"
        )

    def send_command(self, command, final=False):

        self.write(REG_COMMAND, command)

        mask = STATUS_READY

        if final:
            mask |= STATUS_DONE

        status = self.wait_status(mask, mask)

        cycles = self.read_last_cycles()

        if cycles == 0:

            raise RuntimeError(
                "Zero cycle count. "
                "Check Performance bitstream."
            )

        return status, cycles

    # --------------------------------------------------------------
    # Transaction initialization
    # --------------------------------------------------------------

    def initialize(self, key, nonce, tag, has_ad):

        if len(key) != 16:
            raise ValueError("KEY must contain 16 bytes")

        if len(nonce) != 16:
            raise ValueError("NONCE must contain 16 bytes")

        if len(tag) != 16:
            raise ValueError("TAG must contain 16 bytes")

        self.write_bytes(0, key)
        self.write_bytes(16, nonce)

        # Select TAG input bank.
        self.write(REG_TAG_BANK, 1)

        self.write_bytes(32, tag)

        # Restore AD / ciphertext input bank.
        self.write(REG_TAG_BANK, 0)

        self.write(REG_HAS_AD, int(has_ad))

        _, cycles = self.send_command(1)

        return cycles

    # --------------------------------------------------------------
    # Block processing
    # --------------------------------------------------------------

    def process_block(self, payload, is_ad, is_last):

        if len(payload) > 16:
            raise ValueError("Block exceeds 16 bytes")

        if not is_ad and not is_last:

            raise ValueError(
                "Decryption wrapper supports only "
                "one final ciphertext block"
            )

        self.write_bytes(32, payload)

        self.write(REG_DATA_BYTES, len(payload))

        flags = int(is_ad) | (int(is_last) << 1)

        self.write(REG_FLAGS, flags)

        final = not is_ad and is_last

        return self.send_command(2, final=final)

    # --------------------------------------------------------------
    # Complete authenticated-decryption transaction
    # --------------------------------------------------------------

    def decrypt(self, key, nonce, ad, ciphertext, tag):

        if len(ciphertext) > 16:

            raise ValueError(
                "Performance decryption wrapper supports "
                "0-16 ciphertext bytes per transaction"
            )

        start_time = time.perf_counter_ns()

        # Initialization
        init_cycles = self.initialize(
            key,
            nonce,
            tag,
            bool(ad)
        )

        # Verify plaintext is hidden before authentication.
        before_auth = self.read_bytes(0, 16)

        if before_auth != bytes(16):

            raise AssertionError(
                "Plaintext visible before authentication"
            )

        # Associated-data processing
        ad_cycles = 0

        for offset in range(0, len(ad), 16):

            chunk = ad[offset:offset + 16]

            _, cycles = self.process_block(
                chunk,
                is_ad=True,
                is_last=(offset + 16 >= len(ad))
            )

            ad_cycles += cycles

        # Final ciphertext processing and authentication
        status, ct_cycles = self.process_block(
            ciphertext,
            is_ad=False,
            is_last=True
        )

        length = self.read(REG_RESULT_BYTES)

        if length > 16:
            raise RuntimeError("Invalid result length")

        result = self.read_bytes(0, 16)

        total_cycles = self.read_total_cycles()

        host_time_ns = (
            time.perf_counter_ns() - start_time
        )

        # Decode STATUS register.
        authenticated = bool(status & STATUS_AUTH)
        valid = bool(status & STATUS_VALID)
        done = bool(status & STATUS_DONE)
        error = bool(status & STATUS_ERROR)

        # Check consistency of performance measurements.
        calculated_total = (
            init_cycles + ad_cycles + ct_cycles
        )

        if total_cycles == 0:

            raise RuntimeError(
                "Zero total cycles. "
                "Check Performance bitstream."
            )

        if total_cycles != calculated_total:

            raise RuntimeError(
                f"Counter mismatch: FPGA={total_cycles}, "
                f"calculated={calculated_total}"
            )

        # FPGA processing time at nominal clock frequency.
        latency_ns = total_cycles * 1e9 / CLOCK_HZ

        # Input processing throughput, including rejected inputs.
        throughput_mbps = (
            len(ciphertext) * 8 * CLOCK_HZ
            / total_cycles / 1e6
        )

        host_throughput_mbps = (
            len(ciphertext) * 8 * 1000
            / host_time_ns
        )

        # Authenticated output throughput is zero on rejection.
        released_bytes = (
            length if authenticated and valid else 0
        )

        authenticated_throughput_mbps = (
            released_bytes * 8 * CLOCK_HZ
            / total_cycles / 1e6
        )

        return {
            "status": status,
            "length": length,
            "result": result,

            "authenticated": authenticated,
            "valid": valid,
            "done": done,
            "error": error,

            "init_cycles": init_cycles,
            "ad_cycles": ad_cycles,
            "ct_cycles": ct_cycles,
            "total_cycles": total_cycles,

            "latency_ns": latency_ns,
            "throughput_mbps": throughput_mbps,
            "authenticated_throughput_mbps":
                authenticated_throughput_mbps,

            "host_time_ms": host_time_ns / 1e6,
            "host_throughput_mbps":
                host_throughput_mbps
        }

    def close(self):

        for device in reversed(self.inputs):
            device.close()

        for device in reversed(self.outputs):
            device.close()

        self.factory.close()


# ------------------------------------------------------------------
# Functional verification
# ------------------------------------------------------------------

def verify_result(result, expected_pt, should_authenticate):

    if result["error"] or not result["done"]:
        return False

    if should_authenticate:

        return (
            result["authenticated"]
            and result["valid"]
            and result["length"] == len(expected_pt)
            and result["result"][:result["length"]]
                == expected_pt
        )

    return (
        not result["authenticated"]
        and not result["valid"]
        and result["length"] == 0
        and result["result"] == bytes(16)
    )


# ------------------------------------------------------------------
# Display performance measurements
# ------------------------------------------------------------------

def print_performance(result):

    print()
    print("PERFORMANCE MEASUREMENTS")
    print("-" * 55)

    print(f"INIT cycles   : {result['init_cycles']}")
    print(f"AD cycles     : {result['ad_cycles']}")
    print(f"CT cycles     : {result['ct_cycles']}")
    print(f"TOTAL cycles  : {result['total_cycles']}")

    print(
        f"FPGA latency  : "
        f"{result['latency_ns']:.1f} ns"
    )

    print(
        f"Input throughput : "
        f"{result['throughput_mbps']:.2f} Mbit/s"
    )

    print(
        f"Authenticated output throughput : "
        f"{result['authenticated_throughput_mbps']:.2f} Mbit/s"
    )

    print(
        f"Host time     : "
        f"{result['host_time_ms']:.3f} ms"
    )

    print(
        f"Host input throughput : "
        f"{result['host_throughput_mbps']:.6f} Mbit/s"
    )


# ------------------------------------------------------------------
# Single KAT test
# ------------------------------------------------------------------

def run_case(bus, tag, should_authenticate):

    result = bus.decrypt(
        KEY,
        NONCE,
        b"",
        CIPHERTEXT,
        tag
    )

    print()
    print("ASCON PERFORMANCE - DECRYPTION")
    print("KAT Count 34")
    print("-" * 55)

    print("KEY        :", KEY.hex().upper())
    print("NONCE      :", NONCE.hex().upper())
    print("AD         : (empty)")
    print("CIPHERTEXT :", CIPHERTEXT.hex().upper())
    print("TAG_IN     :", tag.hex().upper())

    print()
    print(f"STATUS     : 0x{result['status']:02X}")
    print(f"AUTH_VALID : {int(result['authenticated'])}")
    print(f"VALID      : {int(result['valid'])}")
    print(f"DONE       : {int(result['done'])}")
    print(f"ERROR      : {int(result['error'])}")
    print(f"LENGTH     : {result['length']}")

    print(
        "RESULT REG :",
        result["result"].hex().upper()
    )

    passed = verify_result(
        result,
        PLAINTEXT,
        should_authenticate
    )

    print_performance(result)

    print()

    if not passed:

        raise AssertionError(
            "Decryption or authentication verification failed"
        )

    if should_authenticate:

        print(
            "PASS: Valid TAG accepted; "
            "plaintext matches KAT"
        )

    else:

        print(
            "PASS: Invalid TAG rejected; "
            "plaintext hidden"
        )

    return result


# ------------------------------------------------------------------
# Main program
# ------------------------------------------------------------------

def main():

    parser = argparse.ArgumentParser(
        description="ASCON Performance decryption test"
    )

    parser.add_argument(
        "--hold-ms",
        type=float,
        default=5.0
    )

    parser.add_argument(
        "--negative",
        action="store_true",
        help="Run corrupted authentication-tag test"
    )

    args = parser.parse_args()

    if args.hold_ms < 1:
        parser.error("--hold-ms must be >= 1")

    print("Check common GND and 3.3V GPIO levels.")
    print("Load Performance decryption bitstream.")
    print("Press and release DE10-Lite KEY0.")

    input("Press ENTER to start...")

    bus = Interface(args.hold_ms / 1000)

    try:

        if args.negative:

            bad_tag = (
                bytes([TAG[0] ^ 0x80]) + TAG[1:]
            )

            run_case(
                bus,
                bad_tag,
                should_authenticate=False
            )

        else:

            run_case(
                bus,
                TAG,
                should_authenticate=True
            )

    finally:

        bus.close()


if __name__ == "__main__":
    main()
