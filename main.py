#!/usr/bin/env python3
"""Ship the bundled front page (entry.png) to the grader's output folder.

The entry image is drawn once and stored in this repository. The program
runs offline, twice, and both runs must write identical bytes, so it copies
that one fixed file. The output folder is $MAKEFUN_OUTPUT_DIR outside the
grader, or /output inside it.
"""
import hashlib
import os
import shutil
import sys

SIZE_LIMIT = 1_048_576
SIDE_LIMIT = 1024
READ_CHUNK = 1 << 20  # bytes read per pass while hashing


def file_sha256(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        while True:
            chunk = handle.read(READ_CHUNK)
            if not chunk:
                break
            digest.update(chunk)
    return digest.hexdigest()


def png_dimensions(path):
    with open(path, "rb") as handle:
        head = handle.read(33)
    if len(head) < 24 or head[:8] != b"\x89PNG\r\n\x1a\n":
        return None
    if head[12:16] != b"IHDR":
        return None
    width = int.from_bytes(head[16:20], "big")
    height = int.from_bytes(head[20:24], "big")
    return width, height


def main():
    base = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(base, "entry.png")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    target = os.path.join(out_dir, "entry.png")

    size = os.path.getsize(source)
    dims = png_dimensions(source)
    if size > SIZE_LIMIT:
        print(f"entry.png is {size} bytes, over the {SIZE_LIMIT} cap",
              file=sys.stderr)
        raise SystemExit(1)
    if dims is None:
        print("entry.png is not a PNG file", file=sys.stderr)
        raise SystemExit(1)
    if dims[0] > SIDE_LIMIT or dims[1] > SIDE_LIMIT:
        print(f"entry.png is {dims[0]}x{dims[1]} px, "
              f"over the {SIDE_LIMIT}x{SIDE_LIMIT} cap", file=sys.stderr)
        raise SystemExit(1)

    shutil.copyfile(source, target)
    if file_sha256(target) != file_sha256(source):
        print("entry.png did not copy cleanly", file=sys.stderr)
        raise SystemExit(1)
    print(f"wrote {target} ({size} bytes, sha256 {file_sha256(source)[:12]})")


if __name__ == "__main__":
    main()
