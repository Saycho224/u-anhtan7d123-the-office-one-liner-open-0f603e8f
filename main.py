#!/usr/bin/env python3
"""Write the office one-liner to $MAKEFUN_OUTPUT_DIR/entry.txt.

Reads entry.txt from the same directory as this script, copies it byte
for byte to the output directory, and verifies the copy by SHA-256.
Python 3.13 standard library only; no network, no randomness.
"""

import hashlib
import os
import sys
from pathlib import Path

SOURCE_NAME = "entry.txt"
OUTPUT_NAME = "entry.txt"


def sha256_hex(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def main() -> int:
    here = Path(__file__).resolve().parent
    source = here / SOURCE_NAME
    if not source.is_file():
        print(f"missing source file: {source}", file=sys.stderr)
        return 1

    payload = source.read_bytes()
    try:
        text = payload.decode("utf-8")
    except UnicodeDecodeError:
        print("entry is not valid UTF-8", file=sys.stderr)
        return 1
    if not text.strip():
        print("entry is empty or whitespace only", file=sys.stderr)
        return 1
    if "\n" in text.rstrip("\n"):
        print("entry must be a single line", file=sys.stderr)
        return 1
    if not 1 <= len(text.rstrip("\n")) <= 280:
        print("entry must be 1-280 characters", file=sys.stderr)
        return 1

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if not out_dir:
        print("MAKEFUN_OUTPUT_DIR is not set", file=sys.stderr)
        return 1

    target = Path(out_dir) / OUTPUT_NAME
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(payload)

    written = target.read_bytes()
    if hashlib.sha256(written).hexdigest() != sha256_hex(payload):
        print("sha256 mismatch after write", file=sys.stderr)
        return 1

    print(f"wrote {target} ({len(written)} bytes, sha256 {sha256_hex(written)})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
