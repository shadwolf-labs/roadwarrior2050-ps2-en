#!/usr/bin/env python3
"""Release: build the translated disc, make the xdelta (VCDIFF) patch against the Redump image, check it by
applying it to the original, and write work/release/ (patch + README.txt with checksums).

  python -X utf8 tools/release.py VERSION [--disc FILE.bin]     (Pillow + numpy: no -I)
      default: builds work/release/disc.bin; --disc uses an already built disc instead

Our build writes every changed file in place (tools/ps2/binpatch.py: same sectors, raw 2352-byte CD sectors with
their EDC/ECC rebuilt), so the plain tools/vcdiff.py windows (same range of the original as source) are enough;
each window carries xdelta3's Adler-32, so a wrong source file is refused by xdelta3 / Delta Patcher.
"""
import hashlib
import os
import subprocess
import sys
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import game  # noqa: E402
import vcdiff  # noqa: E402

NAME = "Road Warrior 2050"                               # public name (user decision)
SRC_MD5 = "7d543116f0252371d92c1739dc13bee2"           # Redump, NOTES.md


def sums(b):
    return "%d bytes, CRC32 %08X, MD5 %s, SHA-1 %s" % (len(b), zlib.crc32(b), hashlib.md5(b).hexdigest(),
                                                        hashlib.sha1(b).hexdigest())


def main(argv):
    version = argv[0]
    out = os.path.join(ROOT, "work", "release")
    os.makedirs(out, exist_ok=True)
    if "--disc" in argv:
        disc = argv[argv.index("--disc") + 1]
    else:
        disc = os.path.join(out, "disc.bin")
        r = subprocess.run([sys.executable, "-X", "utf8", os.path.join(HERE, "build.py"), disc],
                           capture_output=True, text=True, errors="replace")
        if r.returncode:
            raise SystemExit(r.stdout[-3000:] + r.stderr[-3000:])
        print("release disc built:", disc, flush=True)
    src = open(game.ORIGINAL, "rb").read()
    assert hashlib.md5(src).hexdigest() == SRC_MD5, "not the Redump image: " + game.ORIGINAL
    tgt = open(disc, "rb").read()
    assert len(tgt) == len(src)
    print("translated disc:", sums(tgt), flush=True)
    patch = vcdiff.make(src, tgt)
    assert vcdiff.apply(src, patch) == tgt, "patch does not reproduce the disc"
    pname = "Road.Warrior.2050.English.%s.xdelta" % version     # the name GitHub shows
    open(os.path.join(out, pname), "wb").write(patch)
    print("patch %s: %.2f MB; applied to the Redump image it gives the translated disc" % (pname, len(patch) / 1e6))
    open(os.path.join(out, "README.txt"), "w", encoding="utf-8", newline="\r\n").write(
        "%s (PS2) - English translation %s by shadwolf-labs\n"
        "(original title: Simple 2000 Series Vol. 112: The Tousou Highway 2 - Road Warrior 2050, SLPS-20481)\n"
        "\n"
        "Apply \"%s\" with Delta Patcher or another xdelta patcher to the Redump image:\n"
        "  %s\n  %s\n\n"
        "Keep the .cue that came with it (if you rename the .bin, change the file name inside the .cue too).\n\n"
        "Patched image:\n  %s\n" % (NAME, version, pname, game.BIN_NAME, sums(src), sums(tgt)))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
