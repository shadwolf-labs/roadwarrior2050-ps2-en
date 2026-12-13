#!/usr/bin/env python3
"""Build the translated test disc test_j.bin (+ .cue) from the original .bin (only read) and work/disc.

  python -X utf8 tools/build.py [OUT.bin]

Steps:
  - program SLPS_204.81: English text patch (tools/textpatch.py) + English strings (tools/progtext.py,
    script/en/program.tsv)
  - font DATA/SYS/F20_4.BIN: English letters (tools/enfont.py)
  - pictures (tools/pictures.py) and the program tables they need
Files keep their sectors (tools/ps2/binpatch.py: EDC/ECC rebuilt)."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "ps2"))
import bosssubs  # noqa: E402
import binpatch  # noqa: E402
import enfont  # noqa: E402
import game  # noqa: E402
import pictures  # noqa: E402
import progtext  # noqa: E402
import textpatch  # noqa: E402


def files():
    out = {}
    prog = open(game.local_path(game.BOOT), "rb").read()
    prog = textpatch.patch(prog)
    prog = progtext.apply(prog)
    prog = pictures.patch_program(prog)
    prog, n = bosssubs.patch_program(prog)
    print("boss subtitles:", n, "voice calls redirected")
    out[game.BOOT] = prog
    out[game.FONT], _ = enfont.build()
    out.update(pictures.files())
    return out


def main(argv):
    target = argv[0] if argv else os.path.join(game.ROOT, "test_j.bin")
    binpatch.patch(game.ORIGINAL_BIN, target, files())
    print("wrote", target)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
