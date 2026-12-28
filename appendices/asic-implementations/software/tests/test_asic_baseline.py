"""Host protocol regression. Mock returns archived CT/tag, not cryptography."""
import contextlib
import csv
import importlib.util
import io
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
KAT = ROOT / "verification/KAT/LWC_AEAD_KAT_128_128.txt"
spec = importlib.util.spec_from_file_location("asic_baseline", ROOT / "software/encryption/ascon_asic_kat.py")
asic = importlib.util.module_from_spec(spec)
spec.loader.exec_module(asic)


class MockBus:
    def __init__(self, cases):
        self.cases = iter(cases)
        self.state = "nonce"
        self.case = None
        self.buffer = bytearray(16)
        self.written = set()
        self.ct_ready = self.finished = False
        self.offset_ad = self.offset_pt = 0
        self.pending_ct = set()
        self.pending_tag = set()
        self.commands = []

    def read(self, addr):
        if 0 <= addr < 16:
            self.pending_ct.discard(addr)
            return self.buffer[addr]
        if addr == asic.REG_STATUS:
            return (dict(nonce=1, key=2, ad=4, pt=8)[self.state]
                    | (16 if self.ct_ready else 0) | (32 if self.finished else 0))
        if 0x11 <= addr < 0x20:
            return 0
        if 0x20 <= addr < 0x30:
            assert self.finished and self.state == "nonce"
            self.pending_tag.discard(addr - 0x20)
            return self.case["CT"][-16:][addr-0x20]
        raise AssertionError(f"unexpected read {addr}")

    def write(self, addr, value):
        if addr < 16:
            assert not self.pending_ct and not self.pending_tag, "Overwrote unread output"
            self.buffer[addr] = value
            self.written.add(addr)
            return
        assert addr == 0x10
        self.commands.append((self.state, value))
        if value == 0x40:
            assert self.state == "ad" and not self.case["AD"]
            self.state = "pt"
            return
        assert value & 1 and not value & 0xC0
        assert self.written == set(range(16))
        self.written.clear()
        if self.state == "nonce":
            assert value == 1
            self.case = next(self.cases)
            assert self.buffer == self.case["Nonce"]
            self.finished = False
            self.offset_ad = self.offset_pt = 0
            self.state = "key"
        elif self.state == "key":
            assert value == 1 and self.buffer == self.case["Key"]
            self.state = "ad"
        else:
            last = bool(value & 2)
            n = ((value >> 2) & 15) if last else 16
            assert value == (1 | (2 | (n << 2) if last else 0))
            data = self.case["AD" if self.state == "ad" else "PT"]
            offset = self.offset_ad if self.state == "ad" else self.offset_pt
            assert self.buffer == data[offset:offset+n].ljust(16, b"\0")
            assert (offset+n == len(data)) if last else (offset+n <= len(data))
            if self.state == "ad":
                self.offset_ad += n
                self.state = "pt" if last else "ad"
            else:
                self.buffer[:] = self.case["CT"][offset:offset+n].ljust(16, b"\0")
                self.pending_ct = set(range(n))
                self.offset_pt += n
                self.ct_ready = True
                self.finished = last
                self.state = "nonce" if last else "pt"
                if last:
                    self.pending_tag = set(range(16))

    def close(self):
        pass


class BaselineTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cases = asic.parse_kats(KAT)

    def test_all_1089_sequential_transactions(self):
        self.assertEqual(len(self.cases), 1089)
        self.assertEqual({(len(c["AD"]), len(c["PT"])) for c in self.cases},
                         {(a, p) for a in range(33) for p in range(33)})
        bus = MockBus(self.cases)
        driver = asic.ASIC(bus)
        self.assertEqual(driver.verify_reset(), 1)
        for case in self.cases:
            with self.subTest(count=case["Count"]):
                bus.commands.clear()
                ct, tag = driver.encrypt(case["Key"], case["Nonce"], case["AD"], case["PT"])
                self.assertEqual(ct + tag, case["CT"])
                self.assertFalse(bus.pending_ct or bus.pending_tag)
                self.assertEqual(bus.state, "nonce")
                if len(case["AD"]) and len(case["AD"]) % 16 == 0:
                    self.assertIn(("ad", 3), bus.commands)
                if len(case["PT"]) % 16 == 0:
                    self.assertIn(("pt", 3), bus.commands)

    def test_reject_performance_signature_and_bad_reset(self):
        for addr, value in [(0x1D, 0xA5), (0x10, 0)]:
            class Wrong(MockBus):
                def read(self, a):
                    return value if a == addr else super().read(a)
            with self.assertRaises(RuntimeError):
                asic.ASIC(Wrong([])).verify_reset()

    def test_timeout(self):
        bus = MockBus([])
        with self.assertRaises(TimeoutError):
            asic.ASIC(bus, timeout=0.002).wait_status(asic.READY_AD, "test")

    def test_cli_success_and_persistent_reports(self):
        for board in asic.BOARDS:
            with self.subTest(board=board), tempfile.TemporaryDirectory() as temp:
                output = Path(temp) / "out.csv"
                args = ["runner", str(KAT), "--board", board, "--limit", "10", "--output", str(output)]
                with patch.object(sys, "argv", args), patch("builtins.input", return_value=""), patch.object(asic, "Bus", return_value=MockBus(self.cases[:10])), contextlib.redirect_stdout(io.StringIO()):
                    self.assertEqual(asic.main(), 0)
                with output.open(newline="") as f:
                    rows = list(csv.DictReader(f))
                self.assertEqual(len(rows), 10)
                self.assertTrue(all(r["passed"] == "True" for r in rows))
                self.assertIn("ALL 10 KAT CASES PASSED", output.with_suffix(".txt").read_text())
                self.assertIn(asic.BOARDS[board][0], output.with_suffix(".txt").read_text())

    def test_cli_mismatch_stops_and_retains_report(self):
        class BadTag(MockBus):
            def read(self, addr):
                value = super().read(addr)
                return value ^ 1 if addr == 0x20 and self.case["Count"] == 2 else value
        with tempfile.TemporaryDirectory() as temp:
            output = Path(temp) / "failure.csv"
            args = ["runner", str(KAT), "--board", "basys3", "--limit", "10", "--output", str(output)]
            with patch.object(sys, "argv", args), patch("builtins.input", return_value=""), patch.object(asic, "Bus", return_value=BadTag(self.cases[:10])), contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(asic.main(), 1)
            with output.open(newline="") as f:
                rows = list(csv.DictReader(f))
            self.assertEqual([r["passed"] for r in rows], ["True", "False"])
            self.assertEqual(rows[-1]["tag_ok"], "False")
            self.assertIn("1 PASS, 1 FAIL, 2 EXECUTED", output.with_suffix(".txt").read_text())


if __name__ == "__main__":
    unittest.main()
