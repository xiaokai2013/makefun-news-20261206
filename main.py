#!/usr/bin/env python3
"""Dec 6 make.fun entry: copy the finished front page to /output/entry.png.

Runs with no network and no third-party packages (pure standard library).
"""

import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    src = os.path.join(HERE, "entry.png")
    if not os.path.isfile(src):
        print("missing entry.png next to main.py", file=sys.stderr)
        sys.exit(1)
    out_dir = "/output"
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, "entry.png")
    shutil.copyfile(src, dst)
    if os.path.getsize(dst) != os.path.getsize(src):
        print("size mismatch after copy", file=sys.stderr)
        sys.exit(1)
    print("copied", src, "->", dst, os.path.getsize(dst), "bytes")


if __name__ == "__main__":
    main()
