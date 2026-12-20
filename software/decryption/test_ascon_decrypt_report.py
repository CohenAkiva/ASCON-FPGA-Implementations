
#!/usr/bin/env python3
"""ASCON Performance - Decryption hardware KAT report.

Target: Raspberry Pi 5 + Terasic DE10-Lite (MAX 10)
FPGA clock: 50 MHz

Supports:
    - Positive authentication tests
    - Corrupted-tag rejection tests
    - Multi-block associated data
    - Ciphertext lengths of 0-16 bytes
    - Wrapper-level performance measurements
    - CSV and detailed text reports
"""

import argparse
import csv
import datetime
import hashlib
import math
import platform
import re
from pathlib import Path

from test_ascon_decrypt_pi import (
    Interface,
    verify_result,
    CLOCK_HZ
)


# ------------------------------------------------------------------
# CSV report columns
# ------------------------------------------------------------------

CSV_FIELDS = [
    "count",
    "mode",
    "ad_bytes",
    "ct_bytes",
    "passed",
    "status",
    "authenticated",
    "valid",
    "done",
    "error",
    "length",
    "init_cycles",
    "ad_cycles",
    "ct_cycles",
    "total_cycles",
    "latency_ns",
    "throughput_mbps",
    "authenticated_throughput_mbps",
    "host_time_ms",
    "host_throughput_mbps",
    "error_message"
]


# ------------------------------------------------------------------
# KAT file parser
# ------------------------------------------------------------------

def parse_kat(path):

    content = Path(path).read_text(encoding="utf-8")

    seen_counts = set()

    for paragraph in re.split(r"\n\s*\n", content):

        fields = {}

        for line in paragraph.splitlines():

            if "=" in line:

                key, value = line.split("=", 1)

                fields[key.strip().upper()] = value.strip()

        if "COUNT" not in fields:
            continue

        required = ("KEY", "NONCE", "PT", "AD", "CT")

        for key in required:

            if key not in fields:

                raise ValueError(
                    f"Count {fields['COUNT']} missing {key}"
                )

        count = int(fields["COUNT"])

        if count in seen_counts:
            raise ValueError(f"Duplicate KAT Count={count}")

        seen_counts.add(count)

        key = bytes.fromhex(fields["KEY"])
        nonce = bytes.fromhex(fields["NONCE"])
        pt = bytes.fromhex(fields["PT"])
        ad = bytes.fromhex(fields["AD"])
        ct_tag = bytes.fromhex(fields["CT"])

        if len(key) != 16 or len(nonce) != 16:

            raise ValueError(
                f"Count {count}: invalid KEY or NONCE length"
            )

        if len(ct_tag) != len(pt) + 16:

            raise ValueError(
                f"Count {count}: invalid CT+TAG length"
            )

        yield {
            "count": count,
            "key": key,
            "nonce": nonce,
            "pt": pt,
            "ad": ad,
            "ct": ct_tag[:-16],
            "tag": ct_tag[-16:]
        }


# ------------------------------------------------------------------
# Execute a single KAT transaction
# ------------------------------------------------------------------

def run_one(bus, item, negative=False):

    tag = item["tag"]

    if negative:

        # Flip one bit in the authentication tag.
        tag = bytes([tag[0] ^ 0x80]) + tag[1:]

    result = bus.decrypt(
        item["key"],
        item["nonce"],
        item["ad"],
        item["ct"],
        tag
    )

    passed = verify_result(
        result,
        item["pt"],
        should_authenticate=not negative
    )

    result["passed"] = passed
    result["tag_in"] = tag

    return result


# ------------------------------------------------------------------
# Generate CSV row
# ------------------------------------------------------------------

def make_csv_row(item, result, negative):

    row = {
        "count": item["count"],
        "mode": "NEGATIVE" if negative else "POSITIVE",
        "ad_bytes": len(item["ad"]),
        "ct_bytes": len(item["ct"])
    }

    for field in CSV_FIELDS:

        if field in result:
            row[field] = result[field]

    if "status" in result:

        row["status"] = f"0x{result['status']:02X}"

    return row


# ------------------------------------------------------------------
# Detailed text report
# ------------------------------------------------------------------

def describe(item, result, negative):

    def hx(data):

        return data.hex().upper() if data else "(empty)"

    mode = "INVALID TAG" if negative else "VALID TAG"

    out = [
        "=" * 65,
        f"ASCON PERFORMANCE DECRYPTION",
        f"KAT Count={item['count']} | {mode}",
        "=" * 65,

        "INPUT - Sent to FPGA:",
        f"  KEY        : {hx(item['key'])}",
        f"  NONCE      : {hx(item['nonce'])}",
        f"  AD         : {hx(item['ad'])}",
        f"  CIPHERTEXT : {hx(item['ct'])}",
        f"  TAG_IN     : {hx(result['tag_in'])}",

        "",
        "OUTPUT - Read from FPGA:",
        f"  STATUS     : 0x{result['status']:02X}",
        f"  AUTH_VALID : {int(result['authenticated'])}",
        f"  VALID      : {int(result['valid'])}",
        f"  DONE       : {int(result['done'])}",
        f"  ERROR      : {int(result['error'])}",
        f"  LENGTH     : {result['length']}",
        f"  RESULT REG : {hx(result['result'])}",

        "",
        "EXPECTED RESULT:",
        f"  AUTH_VALID : {0 if negative else 1}",
        f"  PLAINTEXT  : "
        f"{'(hidden)' if negative else hx(item['pt'])}",

        "",
        "PERFORMANCE MEASUREMENTS:",
        f"  INIT cycles  : {result['init_cycles']}",
        f"  AD cycles    : {result['ad_cycles']}",
        f"  CT cycles    : {result['ct_cycles']}",
        f"  TOTAL cycles : {result['total_cycles']}",

        f"  FPGA processing time : "
        f"{result['latency_ns']:.1f} ns",

        f"  Input throughput : "
        f"{result['throughput_mbps']:.2f} Mbit/s",

        f"  Authenticated output throughput : "
        f"{result['authenticated_throughput_mbps']:.2f} Mbit/s",

        f"  Host transaction time : "
        f"{result['host_time_ms']:.3f} ms",

        f"  Host input throughput : "
        f"{result['host_throughput_mbps']:.6f} Mbit/s",

        "",
        "VERIFICATION:",
        f"  Result : {'PASS' if result['passed'] else 'FAIL'}",

        "=" * 65
    ]

    return "\n".join(out)


# ------------------------------------------------------------------
# Compare positive and negative measurements
# ------------------------------------------------------------------

def compare_pair(positive, negative):

    delta = (
        negative["total_cycles"]
        - positive["total_cycles"]
    )

    return (
        "POSITIVE / NEGATIVE COMPARISON\n"
        f"  Valid TAG cycles   : {positive['total_cycles']}\n"
        f"  Invalid TAG cycles : {negative['total_cycles']}\n"
        f"  Cycle difference   : {delta:+d}\n"
        f"  Time difference    : "
        f"{delta * 1e9 / CLOCK_HZ:+.1f} ns\n"
    )


# ------------------------------------------------------------------
# Aggregate performance statistics
# ------------------------------------------------------------------

def new_statistics():

    return {
        "passed": 0,
        "total_cycles": 0,
        "input_bytes": 0,
        "released_bytes": 0,
        "host_time_ms": 0.0,
        "min_cycles": None,
        "max_cycles": None
    }


def update_statistics(stats, item, result):

    if not result["passed"]:
        return

    cycles = result["total_cycles"]

    stats["passed"] += 1
    stats["total_cycles"] += cycles
    stats["input_bytes"] += len(item["ct"])
    stats["host_time_ms"] += result["host_time_ms"]

    if result["authenticated"] and result["valid"]:

        stats["released_bytes"] += result["length"]

    if stats["min_cycles"] is None:

        stats["min_cycles"] = cycles
        stats["max_cycles"] = cycles

    else:

        stats["min_cycles"] = min(
            stats["min_cycles"], cycles
        )

        stats["max_cycles"] = max(
            stats["max_cycles"], cycles
        )


def describe_statistics(name, stats):

    if stats["passed"] == 0:
        return f"{name}: No passing measurements\n"

    cycles = stats["total_cycles"]

    average_cycles = cycles / stats["passed"]

    input_throughput = (
        stats["input_bytes"] * 8 * CLOCK_HZ
        / cycles / 1e6
    )

    output_throughput = (
        stats["released_bytes"] * 8 * CLOCK_HZ
        / cycles / 1e6
    )

    return (
        f"{name}\n"
        f"  Passing tests       : {stats['passed']}\n"
        f"  Total input bytes   : {stats['input_bytes']}\n"
        f"  Released bytes      : {stats['released_bytes']}\n"
        f"  Total cycles        : {cycles}\n"
        f"  Minimum cycles      : {stats['min_cycles']}\n"
        f"  Maximum cycles      : {stats['max_cycles']}\n"
        f"  Average cycles      : {average_cycles:.2f}\n"
        f"  Aggregate input throughput : "
        f"{input_throughput:.2f} Mbit/s\n"
        f"  Aggregate authenticated throughput : "
        f"{output_throughput:.2f} Mbit/s\n"
        f"  Total measured host time : "
        f"{stats['host_time_ms']:.3f} ms\n"
    )


# ------------------------------------------------------------------
# Main program
# ------------------------------------------------------------------

def main():

    parser = argparse.ArgumentParser(
        description="ASCON Performance decryption KAT report"
    )

    parser.add_argument(
        "kat",
        help="Path to reference KAT file"
    )

    parser.add_argument(
        "--max-cases",
        type=int,
        default=20
    )

    parser.add_argument(
        "--start-count",
        type=int,
        default=1
    )

    parser.add_argument(
        "--negative",
        action="store_true",
        help="Also test a corrupted TAG for each KAT"
    )

    parser.add_argument(
        "--hold-ms",
        type=float,
        default=5.0
    )

    parser.add_argument(
        "--output",
        default="ascon_decrypt_performance.txt"
    )

    parser.add_argument(
        "--csv",
        default="ascon_decrypt_performance.csv"
    )

    parser.add_argument(
        "--revision",
        default="not recorded",
        help="Git commit or release tag of FPGA build"
    )

    args = parser.parse_args()

    if (
        args.max_cases < 1
        or args.start_count < 1
        or not math.isfinite(args.hold_ms)
        or args.hold_ms < 1
    ):

        parser.error(
            "Invalid case count or GPIO hold time"
        )

    # Load and validate KAT records.
    all_items = list(parse_kat(args.kat))

    supported = [
        item for item in all_items
        if len(item["ct"]) <= 16
    ]

    eligible = [
        item for item in supported
        if item["count"] >= args.start_count
    ]

    selected = eligible[:args.max_cases]

    if not selected:
        parser.error("No eligible KAT records")

    planned = len(selected) * (2 if args.negative else 1)

    txt_path = Path(args.output)
    csv_path = Path(args.csv)
    kat_path = Path(args.kat)

    if len({
        txt_path.resolve(),
        csv_path.resolve(),
        kat_path.resolve()
    }) != 3:

        parser.error("Input and output paths must be distinct")

    if txt_path.exists() or csv_path.exists():

        parser.error(
            "Output already exists. "
            "Choose new --output and --csv filenames."
        )

    txt_path.parent.mkdir(parents=True, exist_ok=True)
    csv_path.parent.mkdir(parents=True, exist_ok=True)

    kat_hash = hashlib.sha256(
        kat_path.read_bytes()
    ).hexdigest()

    print("ASCON PERFORMANCE - DECRYPTION REPORT")
    print("-" * 55)
    print(f"Total KAT records : {len(all_items)}")
    print(f"Supported records : {len(supported)}")
    print(f"Unsupported       : {len(all_items)-len(supported)}")
    print(f"Selected records  : {len(selected)}")
    print(f"Planned tests     : {planned}")
    print()

    print("Check common GND and GPIO wiring.")
    print("Load Performance decryption bitstream.")
    print("Press and release DE10-Lite KEY0.")

    input("Press ENTER to start...")

    passed = 0
    failed = 0
    executed = 0
    equal_cycle_pairs = 0
    different_cycle_pairs = 0

    positive_stats = new_statistics()
    negative_stats = new_statistics()

    interrupted = False
    bus = None

    with (
        txt_path.open("x", encoding="utf-8") as log,
        csv_path.open(
            "x", newline="", encoding="utf-8"
        ) as csv_file
    ):

        writer = csv.DictWriter(
            csv_file,
            fieldnames=CSV_FIELDS
        )

        writer.writeheader()
        csv_file.flush()

        timestamp = datetime.datetime.now().astimezone()

        header = (
            "ASCON PERFORMANCE DECRYPTION HARDWARE REPORT\n"
            + "=" * 65 + "\n"
            f"Timestamp      : {timestamp.isoformat()}\n"
            f"Git revision   : {args.revision}\n"
            f"Host platform  : {platform.platform()}\n"
            f"Python version : {platform.python_version()}\n"
            f"Clock frequency: {CLOCK_HZ} Hz\n"
            f"GPIO hold time : {args.hold_ms} ms\n"
            f"KAT file       : {kat_path.resolve()}\n"
            f"KAT SHA-256    : {kat_hash}\n"
            f"Total records  : {len(all_items)}\n"
            f"Supported      : {len(supported)}\n"
            f"Unsupported    : "
            f"{len(all_items)-len(supported)}\n"
            f"Selected       : {len(selected)}\n"
            f"Planned tests  : {planned}\n"
            "Scope          : Ciphertext <=16 bytes\n"
            "Metrics        : Wrapper-level counters\n"
            "FPGA times     : Calculated at nominal clock\n"
            "Host times     : Include GPIO and verification reads\n"
            + "=" * 65 + "\n\n"
        )

        log.write(header)
        log.flush()

        try:

            bus = Interface(args.hold_ms / 1000)

            for item in selected:

                pair = {}

                modes = (
                    [False, True]
                    if args.negative
                    else [False]
                )

                for negative in modes:

                    executed += 1

                    mode = (
                        "NEGATIVE"
                        if negative
                        else "POSITIVE"
                    )

                    try:

                        result = run_one(
                            bus,
                            item,
                            negative
                        )

                        entry = describe(
                            item,
                            result,
                            negative
                        )

                    except Exception as exc:

                        message = (
                            f"{type(exc).__name__}: {exc}"
                        )

                        result = {
                            "passed": False,
                            "error_message": message
                        }

                        entry = (
                            f"Count={item['count']} "
                            f"{mode} ERROR: {message}"
                        )

                    ok = result["passed"]

                    passed += int(ok)
                    failed += int(not ok)

                    log.write(entry + "\n\n")
                    log.flush()

                    writer.writerow(
                        make_csv_row(
                            item,
                            result,
                            negative
                        )
                    )

                    csv_file.flush()

                    print(
                        f"[{executed}/{planned}] "
                        f"Count={item['count']} "
                        f"AD={len(item['ad'])} "
                        f"CT={len(item['ct'])} "
                        f"{mode} "
                        f"{'PASS' if ok else 'FAIL'} "
                        f"Cycles={result.get('total_cycles', 'N/A')}",
                        flush=True
                    )

                    if not ok:

                        print(
                            "Stopped on failure. "
                            "Inspect report and hardware."
                        )

                        break

                    stats = (
                        negative_stats
                        if negative
                        else positive_stats
                    )

                    update_statistics(
                        stats,
                        item,
                        result
                    )

                    pair[negative] = result

                # Compare valid and invalid TAG transactions.
                if False in pair and True in pair:

                    comparison = compare_pair(
                        pair[False],
                        pair[True]
                    )

                    log.write(comparison + "\n")
                    log.flush()

                    if (
                        pair[False]["total_cycles"]
                        == pair[True]["total_cycles"]
                    ):

                        equal_cycle_pairs += 1

                    else:

                        different_cycle_pairs += 1

                if failed:
                    break

        except KeyboardInterrupt:

            interrupted = True

            log.write("\nExecution interrupted by user.\n")

            print("\nExecution interrupted.")

        except Exception as exc:

            interrupted = True

            log.write(
                f"\nSESSION ERROR: "
                f"{type(exc).__name__}: {exc}\n"
            )

            print(f"Session error: {exc}")

        finally:

            if bus is not None:
                bus.close()

        # ----------------------------------------------------------
        # Final report summary
        # ----------------------------------------------------------

        completed = passed + failed

        summary = (
            "\n" + "=" * 65 + "\n"
            "FINAL SUMMARY\n"
            + "=" * 65 + "\n"
            f"Selected KAT vectors : {len(selected)}\n"
            f"Planned tests        : {planned}\n"
            f"Started tests        : {executed}\n"
            f"Completed tests      : {completed}\n"
            f"Passed tests         : {passed}\n"
            f"Failed tests         : {failed}\n"
            f"Unfinished tests     : {executed-completed}\n"
            f"Not started          : {planned-executed}\n"
            f"Equal-cycle pairs    : {equal_cycle_pairs}\n"
            f"Different-cycle pairs: {different_cycle_pairs}\n"
            f"Interrupted          : {interrupted}\n\n"
            + describe_statistics(
                "POSITIVE TEST STATISTICS",
                positive_stats
            )
            + "\n"
            + describe_statistics(
                "NEGATIVE TEST STATISTICS",
                negative_stats
            )
            + "\n"
            "Cycle equality in tested cases does not establish\n"
            "constant-time or side-channel-resistant behavior.\n"
            + "=" * 65 + "\n"
        )

        log.write(summary)
        log.flush()

        print(summary)

    print(f"Text report: {txt_path.resolve()}")
    print(f"CSV report : {csv_path.resolve()}")

    success = (
        not interrupted
        and failed == 0
        and passed == planned
    )

    raise SystemExit(0 if success else 1)


if __name__ == "__main__":
    main()
