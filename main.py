#!/usr/bin/env python3
"""Write the entry image to /output/entry.png.

Regenerates the image from stories.md with draw.py (same folder) and
copies it to the output directory, so it needs no network and always
writes the same bytes for the same story list.
"""
import os
import runpy
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    # Regenerate entry.png deterministically from stories.md.
    old_argv = sys.argv
    sys.argv = ["draw.py"]
    try:
        runpy.run_path(os.path.join(HERE, "draw.py"), run_name="__main__")
    finally:
        sys.argv = old_argv
    src = os.path.join(HERE, "entry.png")
    dst = os.path.join(out_dir, "entry.png")
    shutil.copyfile(src, dst)
    print("wrote", dst)


if __name__ == "__main__":
    main()
