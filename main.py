#!/usr/bin/env python3
"""news-image-20261126 v4 - entry runner.

Copies the pre-rendered entry.png shipped next to this file to the
output location make.fun expects: argv[1], MAKEFUN_OUTPUT_DIR, or
./output. The output file is always named entry.png.
Standard library only - no image libraries, no third-party imports.
"""
import hashlib
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, "entry.png")


def resolve_output():
    if len(sys.argv) > 1 and sys.argv[1]:
        dest = sys.argv[1]
    else:
        dest = os.environ.get("MAKEFUN_OUTPUT_DIR") or os.path.join(HERE, "output")
    # argv[1] is normally the output directory; only a path that ends
    # in .png is treated as an explicit file path.
    if dest.endswith(".png"):
        return dest
    return os.path.join(dest, "entry.png")


def sha256_of(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(65536), b""):
            h.update(block)
    return h.hexdigest()


def main():
    dest = resolve_output()
    parent = os.path.dirname(os.path.abspath(dest))
    os.makedirs(parent, exist_ok=True)
    shutil.copyfile(SOURCE, dest)
    if sha256_of(SOURCE) != sha256_of(dest):
        raise SystemExit("copy failed integrity check: %s" % dest)
    print("wrote", dest)


if __name__ == "__main__":
    main()
