#!/usr/bin/env python3
"""objcopy an ELF to a raw binary, then apply postbuild garbage-byte patches.

Avoids fragile `&&` shell chaining in ninja rules on Windows.

Usage: objcopy_and_patch.py <objcopy-binary> <in.elf> <out.bin> <target-path>
"""
import subprocess
import sys

import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from postbuild import apply_patches


def main() -> int:
    objcopy, elf, out, target = sys.argv[1:5]
    r = subprocess.run([objcopy, '-O', 'binary', elf, out])
    if r.returncode != 0:
        return r.returncode
    apply_patches(target)
    return 0


if __name__ == '__main__':
    sys.exit(main())
