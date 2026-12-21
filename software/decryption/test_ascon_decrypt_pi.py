#!/usr/bin/env python3
"""Raspberry Pi 5 -> DE10-Lite ASCON decryption wrapper hardware test.

Requires gpiozero and lgpio. Uses BCM numbering, not physical pin numbers.
Do not connect 3.3V rails together. Connect a common GND.
"""
import argparse
import time
from gpiozero import DigitalOutputDevice, DigitalInputDevice
from gpiozero.pins.lgpio import LGPIOFactory

ADDR_PINS = [17, 27, 22, 23, 24, 25]
DATA_IN_PINS = [5, 6, 13, 19, 26, 12, 16, 20]
DATA_OUT_PINS = [21, 4, 18, 14, 15, 7, 8, 9]
READ_PIN = 11
WRITE_PIN = 10

# Wrapper register addresses
ADDR_KEY          = 0
ADDR_NONCE        = 16
ADDR_INPUT        = 32
ADDR_PLAINTEXT    = 0

ADDR_COMMAND      = 48
ADDR_STATUS       = 49
ADDR_DATA_BYTES   = 50
ADDR_BLOCK_FLAGS  = 51
ADDR_INIT_HAS_AD  = 52
ADDR_RESULT_BYTES = 53
ADDR_TAG_BANK     = 62

# Wrapper commands
CMD_PROCESS_BLOCK = 0x02
CMD_VERIFY_INIT   = 0x03
CMD_RELEASE_INIT  = 0x04

# Status register masks
STATUS_READY      = 0x01
STATUS_VALID      = 0x02
STATUS_DONE       = 0x04
STATUS_ERROR      = 0x08
STATUS_AUTH       = 0x10
STATUS_TAG_BANK   = 0x20
STATUS_VERIFIED   = 0x40
STATUS_RELEASE    = 0x80

# ASCON parameters (bytes)
BLOCK_SIZE = 16
KEY_SIZE   = 16
NONCE_SIZE = 16
TAG_SIZE   = 16

KEY = bytes.fromhex('000102030405060708090A0B0C0D0E0F')
NONCE = bytes.fromhex('101112131415161718191A1B1C1D1E1F')
CIPHERTEXT = bytes.fromhex('E8')
PLAINTEXT = bytes.fromhex('20')
TAG = bytes.fromhex('DD576ABA1CD3E6FC704DE02AEDB79588')

class Interface:
    def __init__(self, hold_s):
        self.hold_s = hold_s
        self.factory = LGPIOFactory()
        self.outputs = []
        self.inputs = []
        try:
            self.addr = [self._out(pin) for pin in ADDR_PINS]
            self.din = [self._out(pin) for pin in DATA_IN_PINS]
            self.read_strobe = self._out(READ_PIN)
            self.write_strobe = self._out(WRITE_PIN)
            self.dout = [self._in(pin) for pin in DATA_OUT_PINS]
        except Exception:
            self.close()
            raise

    def _out(self, pin):
        obj = DigitalOutputDevice(pin, active_high=True, initial_value=False, pin_factory=self.factory)
        self.outputs.append(obj)
        return obj

    def _in(self, pin):
        obj = DigitalInputDevice(pin, pull_up=None, active_state=True, pin_factory=self.factory)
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
        if not 0 <= addr < 64 or not 0 <= value < 256:
            raise ValueError('Address or data byte out of range')
        self.set_bus(self.addr, addr)
        self.set_bus(self.din, value)
        time.sleep(self.hold_s)
        self.write_strobe.on()
        time.sleep(self.hold_s)
        self.write_strobe.off()
        time.sleep(self.hold_s)

    def read(self, addr):
        if not 0 <= addr < 64:
            raise ValueError('Address out of range')
        self.set_bus(self.addr, addr)
        time.sleep(self.hold_s)
        self.read_strobe.on()
        time.sleep(self.hold_s)
        value = sum(int(dev.value) << bit for bit, dev in enumerate(self.dout))
        self.read_strobe.off()
        time.sleep(self.hold_s)
        return value

    def write_bytes(self, base, values):
        for i, value in enumerate(values):
            self.write(base + i, value)

    def wait_status(self, mask, expected, timeout_s=3.0):
        deadline = time.monotonic() + timeout_s
        last = 0
        while time.monotonic() < deadline:
            last = self.read(49)
            if (last & mask) == expected:
                return last
            time.sleep(0.005)
        raise TimeoutError(f'STATUS timeout: mask=0x{mask:02X}, expected=0x{expected:02X}, last=0x{last:02X}')

    def close(self):
        for device in reversed(self.inputs):
            device.close()
        for device in reversed(self.outputs):
            device.close()
        self.factory.close()



def prepare_transaction(bus, key, nonce, ad, tag):
    """Load the cryptographic transaction parameters."""

    if len(key) != KEY_SIZE:
        raise ValueError('Invalid key length')

    if len(nonce) != NONCE_SIZE:
        raise ValueError('Invalid nonce length')

    if len(tag) != TAG_SIZE:
        raise ValueError('Invalid tag length')

    bus.write_bytes(ADDR_KEY, key)
    bus.write_bytes(ADDR_NONCE, nonce)

    # Select authentication tag input bank.
    bus.write(ADDR_TAG_BANK, 1)
    bus.write_bytes(ADDR_INPUT, tag)

    # Return to ciphertext / AD input bank.
    bus.write(ADDR_TAG_BANK, 0)

    bus.write(ADDR_INIT_HAS_AD, int(bool(ad)))


def send_block(bus, payload, is_ad, is_last):
    """Submit one block and wait for completion."""

    if len(payload) > BLOCK_SIZE:
        raise ValueError('Invalid block length')

    bus.write(ADDR_TAG_BANK, 0)
    bus.write_bytes(ADDR_INPUT, payload)

    bus.write(ADDR_DATA_BYTES, len(payload))

    flags = int(is_ad) | (int(is_last) << 1)
    bus.write(ADDR_BLOCK_FLAGS, flags)

    bus.write(ADDR_COMMAND, CMD_PROCESS_BLOCK)

    return bus.wait_status(
        STATUS_READY,
        STATUS_READY
    )


def check_hidden(bus):
    """Verify that plaintext is not externally accessible."""

    length = bus.read(ADDR_RESULT_BYTES)

    result = bytes(
        bus.read(ADDR_PLAINTEXT + i)
        for i in range(BLOCK_SIZE)
    )

    if length != 0 or result != bytes(BLOCK_SIZE):
        raise AssertionError(
            'Plaintext exposed before authorized release'
        )


def run_pass(bus, ad, ciphertext, release=False):
    """Execute one complete verification or release pass."""

    command = (
        CMD_RELEASE_INIT if release
        else CMD_VERIFY_INIT
    )

    bus.write(ADDR_COMMAND, command)

    status = bus.wait_status(
        STATUS_READY,
        STATUS_READY
    )

    if status & STATUS_ERROR:
        raise RuntimeError('Pass initialization failed')

    if bool(status & STATUS_RELEASE) != release:
        raise RuntimeError('Incorrect wrapper mode')

    if release and not (status & STATUS_VERIFIED):
        raise RuntimeError('Release is not authorized')

    if not release:
        check_hidden(bus)

    # Process all associated-data blocks.
    for offset in range(0, len(ad), BLOCK_SIZE):

        chunk = ad[offset:offset + BLOCK_SIZE]

        is_last = offset + len(chunk) == len(ad)

        status = send_block(
            bus, chunk,
            is_ad=True,
            is_last=is_last
        )

        if status & STATUS_ERROR:
            raise RuntimeError('AD processing failed')

    plaintext = bytearray()

    # An empty ciphertext requires one final zero-byte block.
    offsets = (
        range(0, len(ciphertext), BLOCK_SIZE)
        if ciphertext else [0]
    )

    # Process all ciphertext blocks.
    for offset in offsets:

        chunk = ciphertext[offset:offset + BLOCK_SIZE]

        is_last = (
            offset + len(chunk) == len(ciphertext)
        )

        status = send_block(
            bus, chunk,
            is_ad=False,
            is_last=is_last
        )

        # Authentication failure is expected in negative tests.
        if status & STATUS_ERROR:

            if not release and is_last:
                if (
                    status & STATUS_DONE
                    and not status & STATUS_AUTH
                    and not status & STATUS_VERIFIED
                ):
                    check_hidden(bus)
                    return b'', status

            raise RuntimeError(
                f'Block processing failed: 0x{status:02X}'
            )

        if release:

            if not status & STATUS_VERIFIED:
                raise RuntimeError('Verification state lost')

            if chunk and not status & STATUS_VALID:
                raise RuntimeError('Plaintext is not valid')

            length = bus.read(ADDR_RESULT_BYTES)

            if length != len(chunk):
                raise RuntimeError('Incorrect result length')

            # Read the current block before sending the next.
            for i in range(length):
                plaintext.append(
                    bus.read(ADDR_PLAINTEXT + i)
                )

        else:
            check_hidden(bus)

    status = bus.wait_status(
        STATUS_DONE,
        STATUS_DONE
    )

    return bytes(plaintext), status


def decrypt_two_pass(bus, key, nonce, ad, ciphertext, tag):
    """Authenticate and decrypt using trusted identical replay."""

    # Preserve immutable copies for both passes.
    key = bytes(key)
    nonce = bytes(nonce)
    ad = bytes(ad)
    ciphertext = bytes(ciphertext)
    tag = bytes(tag)

    prepare_transaction(
        bus, key, nonce, ad, tag
    )

    # PASS 1: VERIFY
    _, verify_status = run_pass(
        bus, ad, ciphertext,
        release=False
    )

    verified = bool(verify_status & STATUS_VERIFIED)
    authenticated = bool(verify_status & STATUS_AUTH)
    error = bool(verify_status & STATUS_ERROR)

    # Reject unauthenticated transactions without releasing data.
    if not verified or not authenticated or error:
        check_hidden(bus)
        return None, verify_status

    # PASS 2: RELEASE
    # Replay exactly the same AD and ciphertext.
    plaintext, release_status = run_pass(
        bus, ad, ciphertext,
        release=True
    )

    required = (
        STATUS_DONE
        | STATUS_AUTH
        | STATUS_VERIFIED
        | STATUS_RELEASE
    )

    if (
        (release_status & required) != required
        or release_status & STATUS_ERROR
    ):
        raise RuntimeError(
            'Final release authentication failed'
        )

    return plaintext, release_status


def run_case(bus, tag, should_authenticate):
    """Run the original single-vector hardware test."""

    plaintext, status = decrypt_two_pass(
        bus,
        KEY,
        NONCE,
        b'',
        CIPHERTEXT,
        tag
    )

    print(f'STATUS=0x{status:02X}')

    if should_authenticate:

        if plaintext != PLAINTEXT:
            raise AssertionError('Plaintext mismatch')

        print(f'Plaintext: {plaintext.hex().upper()}')
        print('PASS: Valid TAG accepted')

    else:

        if plaintext is not None:
            raise AssertionError('Invalid TAG accepted')

        if not status & STATUS_ERROR:
            raise AssertionError('Expected ERROR flag')

        check_hidden(bus)

        print('PASS: Invalid TAG rejected')
        print('PASS: Plaintext remains hidden')



def main():
    parser = argparse.ArgumentParser(description='Test DE10-Lite ASCON decryption via Raspberry Pi GPIO')
    parser.add_argument('--hold-ms', type=float, default=5.0,
                        help='Time to hold each GPIO phase in milliseconds (default: 5)')
    parser.add_argument('--negative', action='store_true',
                        help='Run invalid-TAG test only (requires fresh FPGA reset via KEY0)')
    args = parser.parse_args()
    if args.hold_ms < 1:
        parser.error('--hold-ms must be >= 1')
    print('Check common GND, 3.3V GPIO levels, FPGA bitstream and 50 MHz CLK.')
    print('Press and release DE10-Lite KEY0, then press Enter to start.')
    input()
    bus = Interface(args.hold_ms / 1000)
    try:
        if args.negative:
            bad_tag = bytes([TAG[0] ^ 0x80]) + TAG[1:]
            run_case(bus, bad_tag, False)
        else:
            run_case(bus, TAG, True)
    finally:
        bus.close()


if __name__ == '__main__':
    main()
