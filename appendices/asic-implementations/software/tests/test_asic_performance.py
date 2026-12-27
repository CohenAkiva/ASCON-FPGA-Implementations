"""Host protocol / edge-count model tests. No physical FPGA or HDL simulation."""
import importlib.util
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "software/encryption/ascon_asic_kat_performance.py"
spec = importlib.util.spec_from_file_location("asic_perf", SCRIPT)
perf = importlib.util.module_from_spec(spec)
spec.loader.exec_module(perf)


class MockBus:
    """A protocol double: supplies archived expected CT/tag, not a crypto model.

    The independent expected edge schedule models one accepted load/skip
    then 0, 8 or 12 busy edges, then an observation/stop edge.
    """
    def __init__(self, case):
        self.case = case
        self.state = "nonce"
        self.buffer = bytearray(16)
        self.offset_ad = self.offset_pt = 0
        self.last = self.total = self.active = self.total_active = 0
        self.ct_ready = self.finished = False
        self.commands = []
        self.written = set()

    def read(self, addr):
        if 0 <= addr < 16:
            return self.buffer[addr]
        if addr == perf.REG_STATUS:
            return dict(nonce=1, key=2, ad=4, pt=8)[self.state] | (16 if self.ct_ready else 0) | (32 if self.finished else 0)
        if addr == perf.REG_MEAS_ID:
            return 0xA5
        if addr == perf.REG_MEAS_VERSION:
            return 1
        if 0x20 <= addr < 0x30:
            return self.case["CT"][-16:][addr-0x20]
        for base, value in ((54, self.last), (58, self.total), (0x11, self.active),
                            (0x15, self.active), (0x19, self.total_active)):
            if base <= addr < base+4:
                return (value >> (8*(addr-base))) & 255
        raise AssertionError(f"unexpected address {addr}")

    def write(self, addr, value):
        if addr < 16:
            self.buffer[addr] = value
            self.written.add(addr)
            return
        assert addr == 0x10
        state = self.state
        self.commands.append((state, value))
        if value == 0x40:
            assert state == "ad" and not self.case["AD"]
            rounds = 0
            self.state = "pt"
        else:
            assert value & 1
            assert len(self.written) == 16
            self.written.clear()
            if state == "nonce":
                assert value == 1 and self.buffer == self.case["Nonce"]
                self.total = self.total_active = 0
                self.finished = False
                self.state, rounds = "key", 0
            elif state == "key":
                assert value == 1 and self.buffer == self.case["Key"]
                self.state, rounds = "ad", 12
            else:
                last = bool(value & 2)
                n = ((value >> 2) & 15) if last else 16
                data = self.case["AD" if state == "ad" else "PT"]
                off = self.offset_ad if state == "ad" else self.offset_pt
                assert self.buffer == data[off:off+n].ljust(16, b"\0")
                assert (off + n == len(data)) if last else (off+n <= len(data))
                if state == "ad":
                    self.offset_ad += n
                    self.state, rounds = ("pt" if last else "ad"), 8
                else:
                    self.buffer[:] = self.case["CT"][off:off+n].ljust(16, b"\0")
                    self.offset_pt += n
                    self.ct_ready = True
                    self.finished = last
                    self.state, rounds = ("nonce" if last else "pt"), (12 if last else 8)

        # Explicit cycle trace: dispatch (excluded), acceptance, busy edges,
        # completion (excluded). Core starts at acceptance and excludes it.
        edges = ["dispatch", "accept"] + ["busy"] * rounds + ["stop"]
        self.last = len(edges[1:-1])
        self.active = sum(e == "busy" for e in edges)
        self.total += self.last
        self.total_active += self.active


class PerformanceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cases = list(perf.parse_kats(ROOT / "verification/KAT/LWC_AEAD_KAT_128_128.txt"))

    def test_all_1089_host_schedules_and_counters(self):
        self.assertEqual(len(self.cases), 1089)
        self.assertEqual({(len(c["AD"]), len(c["PT"])) for c in self.cases},
                         {(a, p) for a in range(33) for p in range(33)})
        for case in self.cases:
            with self.subTest(count=case["Count"]):
                bus = MockBus(case)
                driver = perf.Performance(bus, 50_000_000)
                driver.verify_build()
                result = driver.encrypt(case["Key"], case["Nonce"], case["AD"], case["PT"])
                self.assertEqual(result["ciphertext"] + result["tag"], case["CT"])
                self.assertEqual(result["total_cycles"], bus.total)
                self.assertEqual(result["core_total_active"], bus.total_active)
                self.assertEqual(result["latency_ns"], bus.total * 20)
                self.assertEqual(bus.state, "nonce")
                if len(case["AD"]) and len(case["AD"]) % 16 == 0:
                    self.assertIn(("ad", 3), bus.commands)
                if len(case["PT"]) % 16 == 0:
                    self.assertIn(("pt", 3), bus.commands)

    def test_wrong_bitstream_is_rejected(self):
        class Wrong:
            def read(self, addr):
                return 0
        with self.assertRaises(RuntimeError):
            perf.Performance(Wrong(), 100_000_000).verify_build()

    def test_bad_counter_is_rejected(self):
        class WrongCounter(MockBus):
            def read(self, addr):
                if addr == perf.REG_LAST_CYCLES:
                    return super().read(addr) ^ 1
                return super().read(addr)
        c = self.cases[0]
        with self.assertRaisesRegex(RuntimeError, "counter mismatch"):
            perf.Performance(WrongCounter(c), 100_000_000).encrypt(c["Key"], c["Nonce"], c["AD"], c["PT"])

    def test_clock_conversion(self):
        case = self.cases[-1]
        results = [perf.Performance(MockBus(case), hz).encrypt(
            case["Key"], case["Nonce"], case["AD"], case["PT"]
        ) for hz in (50_000_000, 100_000_000)]
        self.assertEqual(results[0]["total_cycles"], results[1]["total_cycles"])
        self.assertEqual(results[0]["latency_ns"], 2*results[1]["latency_ns"])
        self.assertEqual(results[1]["throughput_mbps"], 2*results[0]["throughput_mbps"])


if __name__ == "__main__":
    unittest.main()
