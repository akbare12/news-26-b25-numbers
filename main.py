#!/usr/bin/env python3
"""Entry program for news-image-20261126 (layout V23, numbers-only).

Copies the pre-rendered front page (entry.png, built by gen.py) to the
grader's output directory. Standard library only: no PIL, no numpy,
no network, no environment-driven code paths. The program runs twice
and must write identical bytes, so it is a plain byte-for-byte copy
of a fixed file that already sits beside this script.
"""
import os
import shutil
import sys


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    if not os.path.isfile(src):
        raise SystemExit("entry.png missing next to main.py")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "out")
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, "entry.png")
    shutil.copyfile(src, dst)
    return 0


if __name__ == "__main__":
    sys.exit(main())
