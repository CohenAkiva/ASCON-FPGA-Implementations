
#!/usr/bin/env python3
"""
ASCON-AEAD128 Extended Decryption Hardware KAT Runner.

Target: Terasic DE10-Lite (MAX 10) and Raspberry Pi 5.
Architecture: Two-Pass authenticated decryption.
"""

import argparse
import datetime
import pathlib
import re
import time

from test_ascon_decrypt_pi import (
    Interface,
    decrypt_two_pass,
    check_hidden,
    STATUS_READY,
    STATUS_VALID,
    STATUS_DONE,
    STATUS_ERROR,
    STATUS_AUTH,
    STATUS_VERIFIED,
    STATUS_RELEASE
)


# ==========================================================
# KAT FILE PARSER
# ==========================================================

def parse_kat(path):
    """Read official ASCON Known Answer Test vectors."""

    content = pathlib.Path(path).read_text(
        encoding='utf-8-sig'
    )

    for paragraph in re.split(r'\n\s*\n', content):

        fields = {}

        for line in paragraph.splitlines():

            if '=' in line:
                key, value = line.split('=', 1)
                fields[key.strip().upper()] = value.strip()

        if 'COUNT' not in fields:
            continue

        for key in ('KEY', 'NONCE', 'PT', 'AD', 'CT'):

            if key not in fields:
                raise ValueError(
                    f"Count {fields['COUNT']} missing {key}"
                )

        pt = bytes.fromhex(fields['PT'])
        ct_tag = bytes.fromhex(fields['CT'])
        key = bytes.fromhex(fields['KEY'])
        nonce = bytes.fromhex(fields['NONCE'])

        if len(key) != 16 or len(nonce) != 16:
            raise ValueError('Invalid KEY or NONCE length')

        if len(ct_tag) != len(pt) + 16:
            raise ValueError(
                f"Count {fields['COUNT']}: invalid CT+TAG length"
            )

        yield {
            'count': int(fields['COUNT']),
            'key': key,
            'nonce': nonce,
            'pt': pt,
            'ad': bytes.fromhex(fields['AD']),
            'ct': ct_tag[:-16],
            'tag': ct_tag[-16:]
        }


# ==========================================================
# NEGATIVE TEST GENERATION
# ==========================================================

def corrupt_bytes(data):
    """Flip one bit without modifying the original bytes."""

    if not data:
        raise ValueError('Cannot corrupt an empty field')

    return bytes([data[0] ^ 0x80]) + data[1:]


def make_transaction(item, mode):
    """Create an unchanged or intentionally corrupted input."""

    transaction = dict(item)

    if mode == 'INVALID_TAG':
        transaction['tag'] = corrupt_bytes(item['tag'])

    elif mode == 'INVALID_CT':
        transaction['ct'] = corrupt_bytes(item['ct'])

    elif mode == 'INVALID_AD':
        transaction['ad'] = corrupt_bytes(item['ad'])

    elif mode != 'POSITIVE':
        raise ValueError(f'Unknown test mode: {mode}')

    return transaction


# ==========================================================
# SINGLE KAT EXECUTION
# ==========================================================

def run_one(bus, item, mode='POSITIVE'):

    transaction = make_transaction(item, mode)

    start = time.perf_counter()

    plaintext, status = decrypt_two_pass(
        bus,
        transaction['key'],
        transaction['nonce'],
        transaction['ad'],
        transaction['ct'],
        transaction['tag']
    )

    elapsed = time.perf_counter() - start

    ready = bool(status & STATUS_READY)
    authenticated = bool(status & STATUS_AUTH)
    verified = bool(status & STATUS_VERIFIED)
    released = bool(status & STATUS_RELEASE)
    valid = bool(status & STATUS_VALID)
    done = bool(status & STATUS_DONE)
    error = bool(status & STATUS_ERROR)

    if mode == 'POSITIVE':

        passed = (
            ready
            and done
            and authenticated
            and verified
            and released
            and not error
            and (valid or len(item['pt']) == 0)
            and plaintext == item['pt']
        )

    else:

        check_hidden(bus)

        passed = (
            ready
            and done
            and error
            and not authenticated
            and not verified
            and not released
            and not valid
            and plaintext is None
        )

    return {
        'passed': passed,
        'plaintext': plaintext,
        'status': status,
        'ready': ready,
        'authenticated': authenticated,
        'verified': verified,
        'released': released,
        'valid': valid,
        'done': done,
        'error': error,
        'elapsed': elapsed,
        'transaction': transaction
    }


# ==========================================================
# REPORT GENERATION
# ==========================================================

def hex_string(data):

    if data is None:
        return '(hidden)'

    if not data:
        return '(empty)'

    return data.hex().upper()


def describe(item, result, mode):

    transaction = result['transaction']
    expected = item['pt'] if mode == 'POSITIVE' else None

    lines = [
        '=' * 70,
        f"ASCON EXTENDED DECRYPTION | Count={item['count']}",
        f"Test mode: {mode}",
        '=' * 70,

        'INPUT - Sent to FPGA:',
        f"  KEY        : {hex_string(transaction['key'])}",
        f"  NONCE      : {hex_string(transaction['nonce'])}",
        f"  AD         : {hex_string(transaction['ad'])}",
        f"  CIPHERTEXT : {hex_string(transaction['ct'])}",
        f"  TAG_IN     : {hex_string(transaction['tag'])}",

        '',
        'OUTPUT - Read from FPGA:',
        f"  PLAINTEXT  : {hex_string(result['plaintext'])}",
        f"  STATUS     : 0x{result['status']:02X}",
        f"  READY      : {int(result['ready'])}",
        f"  AUTH       : {int(result['authenticated'])}",
        f"  VERIFIED   : {int(result['verified'])}",
        f"  RELEASE    : {int(result['released'])}",
        f"  VALID      : {int(result['valid'])}",
        f"  DONE       : {int(result['done'])}",
        f"  ERROR      : {int(result['error'])}",

        '',
        'EXPECTED:',
        f"  PLAINTEXT  : {hex_string(expected)}",
        f"  AUTH       : {int(mode == 'POSITIVE')}",

        '',
        'VERIFICATION:',
        f"  Result     : {'PASS' if result['passed'] else 'FAIL'}",
        f"  Host time  : {result['elapsed']:.6f} seconds",

        '=' * 70,

        f"Count={item['count']} "
        f"AD={len(item['ad'])} "
        f"PT={len(item['pt'])} "
        f"{mode} "
        f"{'PASS' if result['passed'] else 'FAIL'} "
        f"time={result['elapsed']:.3f}s"
    ]

    return '\n'.join(lines)


# ==========================================================
# MAIN PROGRAM
# ==========================================================

def main():

    parser = argparse.ArgumentParser(
        description='ASCON Two-Pass hardware KAT runner'
    )

    parser.add_argument(
        'kat',
        help='Path to official ASCON KAT file'
    )

    parser.add_argument(
        '--output',
        default='ascon_extended_decrypt_results.txt'
    )

    parser.add_argument(
        '--start-count',
        type=int,
        default=1
    )

    parser.add_argument(
        '--max-cases',
        type=int,
        default=20
    )

    parser.add_argument(
        '--all',
        action='store_true',
        help='Run all selected KAT vectors'
    )

    parser.add_argument(
        '--negative',
        action='store_true',
        help='Include invalid-TAG tests'
    )

    parser.add_argument(
        '--negative-all',
        action='store_true',
        help='Include invalid TAG, CT and AD tests'
    )

    parser.add_argument(
        '--hold-ms',
        type=float,
        default=5.0
    )

    args = parser.parse_args()

    if args.max_cases < 1 or args.hold_ms < 1:
        parser.error(
            '--max-cases and --hold-ms must be >= 1'
        )

    all_items = list(parse_kat(args.kat))

    selected = [
        item for item in all_items
        if item['count'] >= args.start_count
    ]

    if not args.all:
        selected = selected[:args.max_cases]

    if not selected:
        parser.error('No matching KAT vectors')

    print(f'Selected {len(selected)} KAT vectors.')
    print('Architecture: Two-Pass Extended Decryption')
    print('Check common GND, 3.3V GPIO levels, FPGA bitstream and 50 MHz CLK.')
    print('Press and release DE10-Lite KEY0, then press Enter.')

    input()

    output_path = pathlib.Path(args.output)

    log = [
        'ASCON-AEAD128 EXTENDED DECRYPTION',
        'HARDWARE KAT REPORT',
        datetime.datetime.now().isoformat(
            timespec='seconds'
        ),
        '',
        'Platform: Terasic DE10-Lite (MAX 10) / Raspberry Pi 5',
        'FPGA clock: 50 MHz',
        'Architecture: Two-Pass authenticated decryption',
        'Security assumption: Trusted identical replay',
        f'KAT vectors selected: {len(selected)}',
        f'GPIO phase delay: {args.hold_ms} ms',
        'Timing: host wall-clock time including GPIO.',
        ''
    ]

    passed = 0
    failed = 0

    bus = Interface(args.hold_ms / 1000)

    try:

        for item in selected:

            modes = ['POSITIVE']

            if args.negative or args.negative_all:
                modes.append('INVALID_TAG')

            if args.negative_all:

                if item['ct']:
                    modes.append('INVALID_CT')

                if item['ad']:
                    modes.append('INVALID_AD')

            for mode in modes:

                try:

                    result = run_one(bus, item, mode)
                    entry = describe(item, result, mode)
                    ok = result['passed']

                except Exception as exc:

                    ok = False

                    entry = (
                        f"Count={item['count']} "
                        f"{mode} ERROR: "
                        f"{type(exc).__name__}: {exc}"
                    )

                passed += int(ok)
                failed += int(not ok)

                log.append(entry + '\n')

                print(
                    entry.splitlines()[-1],
                    flush=True
                )

                output_path.write_text(
                    '\n'.join(log),
                    encoding='utf-8'
                )

                if not ok:
                    print('Stopped on failure.')
                    break

            if failed:
                break

    finally:
        bus.close()

    summary = (
        f'FINAL SUMMARY: '
        f'{passed} PASS, '
        f'{failed} FAIL, '
        f'{passed + failed} EXECUTED; '
        f'{len(selected)} KAT vectors selected'
    )

    log.append('\n' + summary)

    output_path.write_text(
        '\n'.join(log) + '\n',
        encoding='utf-8'
    )

    print(summary)
    print(f'Report saved to {output_path.resolve()}')

    raise SystemExit(1 if failed else 0)


if __name__ == '__main__':
    main()
