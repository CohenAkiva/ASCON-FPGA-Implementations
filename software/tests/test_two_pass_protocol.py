
#!/usr/bin/env python3
"""
Host-side tests for the ASCON Two-Pass protocol.

No Raspberry Pi, FPGA or GPIO library is required.
This mock tests software sequencing, not cryptography.
"""

import sys
import types
import unittest
from pathlib import Path
from unittest.mock import patch


# Locate the decryption software.
sys.path.insert(
    0,
    str(Path(__file__).resolve().parents[1] / 'decryption')
)

# Replace unavailable GPIO modules during import only.
gpiozero = types.ModuleType('gpiozero')
gpiozero.DigitalOutputDevice = object
gpiozero.DigitalInputDevice = object

pins = types.ModuleType('gpiozero.pins')

lgpio = types.ModuleType('gpiozero.pins.lgpio')
lgpio.LGPIOFactory = object

with patch.dict(sys.modules, {
    'gpiozero': gpiozero,
    'gpiozero.pins': pins,
    'gpiozero.pins.lgpio': lgpio
}):
    import test_ascon_decrypt_pi as driver
    import test_ascon_decrypt_report as report


class MockInterface:
    """Simplified model of the wrapper register protocol."""

    def __init__(self, reject=False, fail_release=False):

        self.registers = {}
        self.input_block = bytearray(16)
        self.output_block = bytes(16)

        self.status = driver.STATUS_READY
        self.result_length = 0

        self.mode = None
        self.reject = reject
        self.fail_release = fail_release

        self.commands = []
        self.verify_blocks = []
        self.release_blocks = []

    def write_bytes(self, base, values):

        for i, value in enumerate(values):
            self.write(base + i, value)

    def write(self, address, value):

        self.registers[address] = value

        if 32 <= address <= 47:

            if self.registers.get(62, 0) == 0:
                self.input_block[address - 32] = value

        if address == 48:
            self.execute(value)

    def read(self, address):

        if address == 49:
            return self.status

        if address == 53:
            return self.result_length

        if 0 <= address <= 15:
            return self.output_block[address]

        return 0

    def wait_status(self, mask, expected, timeout_s=3.0):

        if (self.status & mask) != expected:
            raise TimeoutError(
                f'Mock status mismatch: {self.status:02X}'
            )

        return self.status

    def execute(self, command):

        self.commands.append(command)

        # Start verification.
        if command == driver.CMD_VERIFY_INIT:

            self.mode = 'VERIFY'
            self.status = driver.STATUS_READY
            self.output_block = bytes(16)
            self.result_length = 0
            self.verify_blocks = []
            self.release_blocks = []
            return

        # Start authorized release.
        if command == driver.CMD_RELEASE_INIT:

            if not self.status & driver.STATUS_VERIFIED:
                raise AssertionError('Unauthorized release')

            self.mode = 'RELEASE'

            self.status = (
                driver.STATUS_READY
                | driver.STATUS_AUTH
                | driver.STATUS_VERIFIED
                | driver.STATUS_RELEASE
            )

            self.output_block = bytes(16)
            self.result_length = 0
            return

        if command != driver.CMD_PROCESS_BLOCK:
            raise AssertionError('Unexpected command')

        if self.mode is None:
            raise AssertionError('Block before initialization')

        length = self.registers[50]
        flags = self.registers[51]

        is_ad = bool(flags & 1)
        is_last = bool(flags & 2)

        if not 0 <= length <= 16:
            raise AssertionError('Invalid block length')

        if length < 16 and not is_last:
            raise AssertionError('Non-final partial block')

        payload = bytes(self.input_block[:length])

        block = (payload, is_ad, is_last)

        self.output_block = bytes(16)
        self.result_length = 0

        if self.mode == 'VERIFY':

            self.verify_blocks.append(block)
            self.status = driver.STATUS_READY

            if not is_ad and is_last:

                self.status |= driver.STATUS_DONE

                if self.reject:
                    self.status |= driver.STATUS_ERROR
                else:
                    self.status |= (
                        driver.STATUS_AUTH
                        | driver.STATUS_VERIFIED
                    )

        else:

            self.release_blocks.append(block)

            self.status = (
                driver.STATUS_READY
                | driver.STATUS_AUTH
                | driver.STATUS_VERIFIED
                | driver.STATUS_RELEASE
            )

            if not is_ad:

                # Artificial plaintext for protocol testing.
                # This is NOT the ASCON algorithm.
                self.output_block = payload.ljust(16, b'\x00')
                self.result_length = length
                self.status |= driver.STATUS_VALID

                if is_last:

                    self.status |= driver.STATUS_DONE

                    if self.fail_release:

                        self.status = (
                            driver.STATUS_READY
                            | driver.STATUS_DONE
                            | driver.STATUS_RELEASE
                            | driver.STATUS_ERROR
                        )

                        self.output_block = bytes(16)
                        self.result_length = 0


class TestTwoPassProtocol(unittest.TestCase):

    KEY = bytes(range(16))
    NONCE = bytes(range(16, 32))
    TAG = bytes(16)

    def expected_blocks(self, ad, ciphertext):

        blocks = []

        for data, is_ad in (
            (ad, True),
            (ciphertext, False)
        ):

            if not data and is_ad:
                continue

            offsets = range(0, len(data), 16) if data else [0]

            for offset in offsets:

                chunk = data[offset:offset + 16]

                blocks.append((
                    chunk,
                    is_ad,
                    offset + len(chunk) == len(data)
                ))

        return blocks

    def test_message_lengths(self):

        for length in (0, 1, 15, 16, 17, 32, 37, 64):

            for ad_length in (0, 1, 16, 20, 32):

                with self.subTest(
                    length=length,
                    ad_length=ad_length
                ):

                    bus = MockInterface()

                    ad = bytes(range(ad_length))
                    ct = bytes(range(length))

                    plaintext, status = driver.decrypt_two_pass(
                        bus,
                        self.KEY,
                        self.NONCE,
                        ad,
                        ct,
                        self.TAG
                    )

                    expected = self.expected_blocks(ad, ct)

                    self.assertEqual(plaintext, ct)

                    self.assertEqual(
                        bus.verify_blocks,
                        expected
                    )

                    self.assertEqual(
                        bus.release_blocks,
                        expected
                    )

                    self.assertEqual(
                        bus.commands,
                        [3] + [2] * len(expected)
                        + [4] + [2] * len(expected)
                    )

                    self.assertTrue(
                        status & driver.STATUS_VERIFIED
                    )

                    self.assertTrue(
                        status & driver.STATUS_DONE
                    )

    def test_rejected_authentication(self):

        bus = MockInterface(reject=True)

        plaintext, status = driver.decrypt_two_pass(
            bus,
            self.KEY,
            self.NONCE,
            bytes(range(20)),
            bytes(range(37)),
            self.TAG
        )

        self.assertIsNone(plaintext)

        self.assertTrue(
            status & driver.STATUS_ERROR
        )

        self.assertNotIn(
            driver.CMD_RELEASE_INIT,
            bus.commands
        )

        self.assertEqual(bus.release_blocks, [])

        driver.check_hidden(bus)

    def test_release_failure(self):

        bus = MockInterface(fail_release=True)

        with self.assertRaises(RuntimeError):

            driver.decrypt_two_pass(
                bus,
                self.KEY,
                self.NONCE,
                b'',
                bytes(range(37)),
                self.TAG
            )

    def test_repeated_transactions(self):

        bus = MockInterface()

        for length in (37, 0, 15, 32):

            ct = bytes(range(length))

            plaintext, status = driver.decrypt_two_pass(
                bus,
                self.KEY,
                self.NONCE,
                b'',
                ct,
                self.TAG
            )

            self.assertEqual(plaintext, ct)

    def test_negative_report_inputs(self):

        item = {
            'count': 1,
            'key': self.KEY,
            'nonce': self.NONCE,
            'pt': b'\x20',
            'ct': b'\xE8',
            'ad': b'\x30',
            'tag': self.TAG
        }

        for mode, field in (
            ('INVALID_TAG', 'tag'),
            ('INVALID_CT', 'ct'),
            ('INVALID_AD', 'ad')
        ):

            with self.subTest(mode=mode):

                transaction = report.make_transaction(
                    item, mode
                )

                for name in item:

                    if name == field:

                        self.assertEqual(
                            transaction[name][0],
                            item[name][0] ^ 0x80
                        )

                        self.assertEqual(
                            transaction[name][1:],
                            item[name][1:]
                        )

                    else:

                        self.assertEqual(
                            transaction[name],
                            item[name]
                        )

    def test_kat_parser(self):

        root = Path(__file__).resolve().parents[2]

        kat_path = (
            root / 'verification' / 'KAT'
            / 'LWC_AEAD_KAT_128_128.txt'
        )

        items = list(report.parse_kat(kat_path))

        self.assertEqual(len(items), 1089)

        self.assertEqual(
            [item['count'] for item in items],
            list(range(1, 1090))
        )

        self.assertTrue(
            any(len(item['pt']) > 16 for item in items)
        )

        self.assertTrue(
            any(len(item['ad']) > 16 for item in items)
        )


if __name__ == '__main__':
    unittest.main(verbosity=2)
