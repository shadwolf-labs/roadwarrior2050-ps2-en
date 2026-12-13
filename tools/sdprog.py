#!/usr/bin/env python3
"""Which sample each note of a sound bank's programs plays (.HD "Prog" -> split -> "Sset" -> "Smpl" -> Vagi).
The game asks for a sound as (bank << 16) | (note << 8) | program; this prints program, note range, sample.
  python -X utf8 -I tools/sdprog.py BANK.HD"""
import struct
import sys


def chunk(hd, name):
    p = hd.find(b"IECS" + name[::-1])
    return p


def table(hd, p):
    n = struct.unpack_from("<I", hd, p + 12)[0] + 1
    return [p + struct.unpack_from("<I", hd, p + 16 + 4 * i)[0] for i in range(n)]


def notes(hd):
    smpl = table(hd, chunk(hd, b"Smpl"))
    sset = table(hd, chunk(hd, b"Sset"))
    pp = chunk(hd, b"Prog")
    out = []
    for prog, p in enumerate(table(hd, pp)):
        if struct.unpack_from("<I", hd, p - (p - pp) + 16 + 4 * prog)[0] == 0xFFFFFFFF:
            continue
        split_at, nsplit, ssize = struct.unpack_from("<IBB", hd, p)
        for k in range(nsplit):
            s = p + split_at + k * ssize
            set_i, lo, _, hi = struct.unpack_from("<HBBB", hd, s)
            e = sset[set_i]
            nsamp = hd[e + 3]
            for j in range(nsamp):
                smp = struct.unpack_from("<H", hd, e + 4 + 2 * j)[0]
                vag = struct.unpack_from("<H", hd, smpl[smp])[0]
                out.append((prog, lo, hi, vag))
    return out


if __name__ == "__main__":
    hd = open(sys.argv[1], "rb").read()
    for prog, lo, hi, vag in notes(hd):
        print("program %d  notes %d-%d  -> sample %03d" % (prog, lo, hi, vag))
