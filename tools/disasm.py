#!/usr/bin/env python3
"""Disassemble the program (SLPS_204.81) at RAM addresses: disasm.py START [END|+COUNT] (hex)."""
import os
import sys
import capstone

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import game  # noqa: E402

BASE = 0xFF000
d = open(game.local_path(game.BOOT), "rb").read()


def lines(start, end):
    md = capstone.Cs(capstone.CS_ARCH_MIPS, capstone.CS_MODE_MIPS64 + capstone.CS_MODE_LITTLE_ENDIAN)
    for i in md.disasm(d[start - BASE:end - BASE], start):
        yield f"{i.address:06X}  {i.bytes[::-1].hex()}  {i.mnemonic} {i.op_str}"


if __name__ == "__main__":
    s = int(sys.argv[1], 16)
    e = sys.argv[2] if len(sys.argv) > 2 else "+40"
    e = s + 4 * int(e[1:]) if e.startswith("+") else int(e, 16)
    print("\n".join(lines(s, e)))
