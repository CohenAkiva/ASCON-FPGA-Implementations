"""Regenerate the ASIC-origin wrapper's explicit KAT calls from the reference dataset."""
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
KAT = ROOT / "verification" / "KAT" / "LWC_AEAD_KAT_128_128.txt"
OUT = ROOT / "simulation" / "encryption" / "kat_vectors_full.svh"
KEY = "000102030405060708090A0B0C0D0E0F"
NONCE = "101112131415161718191A1B1C1D1E1F"
HEADER = (
    "// Auto-generated from verification/KAT/LWC_AEAD_KAT_128_128.txt.\n"
    "// All 1089 calls also match the original VHDL wrapper testbench.\n"
    "// Arguments: Count, AD hex, PT hex, CT||TAG hex.\n"
)

def main():
    blocks = re.split(r"\n\s*\n", KAT.read_text(encoding="ascii").strip())
    if len(blocks) != 1089:
        raise ValueError(f"Expected 1089 vectors, got {len(blocks)}")
    calls = []
    pairs = set()
    for n, block in enumerate(blocks, 1):
        record = {}
        for line in block.splitlines():
            field, value = line.split("=", 1)
            record[field.strip()] = value.strip()
        if int(record["Count"]) != n or record["Key"] != KEY or record["Nonce"] != NONCE:
            raise ValueError(f"Unexpected Count/Key/Nonce at {n}")
        ad, pt, ct = (record[k] for k in ("AD", "PT", "CT"))
        if any(not re.fullmatch(r"(?:[0-9A-F]{2})*", field) for field in (ad, pt, ct)):
            raise ValueError(f"Invalid hexadecimal data at {n}")
        if len(ct) != len(pt) + 32 or max(len(ad), len(pt)) > 64:
            raise ValueError(f"Unexpected data length at {n}")
        pairs.add((len(ad)//2, len(pt)//2))
        calls.append(f'    run_case({n}, "{ad}", "{pt}", "{ct}");')
    if pairs != {(a,p) for a in range(33) for p in range(33)}:
        raise ValueError("KAT length coverage is incomplete")
    OUT.write_bytes((HEADER + "\n".join(calls) + "\n").encode("ascii"))
    print(f"Generated {len(calls)} KAT calls: {OUT}")

if __name__ == "__main__":
    main()
