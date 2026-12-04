#!/usr/bin/env python3
"""Entrypoint: copy the prebuilt entry.png into the output directory.

Standard library only. The image itself is built locally by
build_image.py; this program just delivers it byte for byte so
two runs always produce identical output.
"""

import hashlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "entry.png")
MAX_BYTES = 1024 * 1024  # gate: image must be at most 1 MiB
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"


def output_dir():
    return os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"


def main():
    if not os.path.isfile(SRC):
        print("entry.png missing next to main.py", file=sys.stderr)
        return 1
    with open(SRC, "rb") as fh:
        data = fh.read()
    if len(data) > MAX_BYTES:
        print(f"entry.png is {len(data)} bytes, over the 1 MiB gate", file=sys.stderr)
        return 1
    if not data.startswith(PNG_MAGIC):
        print("entry.png is not a PNG file", file=sys.stderr)
        return 1
    digest = hashlib.sha256(data).hexdigest()
    out_dir = output_dir()
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, "entry.png")
    with open(dst, "wb") as fh:
        fh.write(data)
    try:
        os.chmod(dst, 0o644)
    except OSError:
        pass
    print(f"wrote {dst} bytes={len(data)} sha256={digest}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
