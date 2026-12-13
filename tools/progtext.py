#!/usr/bin/env python3
"""English strings into the program (SLPS_204.81).

script/en/program.tsv: one line per string, tab-separated: RAM address (hex, as work/script_program.tsv),
English, then anything (the Japanese, notes: ignored). Lines starting with # are comments. In the English,
"\\n" = new line; text is encoded as cp932, so Japanese/special codes can stay ({MC} = the 18 memory-card logo
cells 0x8760-0x8771).

Each string is written over its Japanese one when it fits (room = bytes up to the next data); otherwise it goes
into a free block (POOLS) and every reference is repointed: 32-bit pointers equal to the old address, and
lui/addiu (ori) pairs that build it in code.
"{PF}" before the English = a string drawn with the shop's picture font: written as full-width characters.
A fixed-size field (a record in an array, not in the dump) is written ADDR/SIZE (hex/decimal), e.g.
"31DF98/34": always in place, must fit SIZE bytes with its 0, and the original there must be Japanese text.

  python -X utf8 tools/progtext.py      (check: lists what fits where)"""
import os
import re
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import game  # noqa: E402
import textpatch  # noqa: E402
import bosssubs  # noqa: E402

BASE = 0xFF000
SHOPFONT_AT = 0x1B2840     # 0x1B2840-0x1B28C4: shop picture-font advance routine + widths (tools/pictures.py)


def fullwidth(text):
    """ASCII -> full-width characters (the shop picture font reads 2-byte codes only)."""
    return "".join("\u3000" if c == " " else chr(ord(c) + 0xFEE0) if "!" <= c <= "~" else c for c in text)
TSV = os.path.join(game.ROOT, "script", "en", "program.tsv")
DUMP = os.path.join(game.ROOT, "work", "script_program.tsv")
MC = bytes(range(0x60, 0x72))  # placeholder; built below
MC = b"".join(bytes((0x87, c)) for c in range(0x60, 0x72))


def pools():
    """Free blocks (start, end) in RAM: code freed by tools/textpatch.py."""
    code, labels = textpatch.build_code()
    end_code = textpatch.RAST_AT + len(code)
    return [
        ((end_code + 15) & ~15, bosssubs.SUBS_AT),            # the end holds the boss subtitles
        (textpatch.OUTLINE_AT + 16, textpatch.SPARE_AT),      # rest of FUN_001b2518 (now a jump)
        (textpatch.SPARE_AT + 16, SHOPFONT_AT),                 # rest of FUN_001b2708 (now a jump); the end
                                                                # holds the shop-font width patch (pictures.py)
    ]


def load_dump():
    rows = {}
    with open(DUMP, encoding="utf8") as f:
        next(f)
        for line in f:
            c = line.rstrip("\n").split("\t")
            rows[int(c[1], 16)] = dict(room=int(c[4]), ptrs=[int(x, 16) for x in c[5].split(",") if x],
                                       code=[int(x, 16) for x in c[6].split(",") if x], text=c[7])
    return rows


def load_script(path=TSV):
    out = []
    if not os.path.exists(path):
        return out
    with open(path, encoding="utf8") as f:
        for n, line in enumerate(f, 1):
            if not line.strip() or line.startswith("#"):
                continue
            c = line.rstrip("\n").split("\t")
            if len(c) < 2 or not c[1]:
                continue
            en = c[1].replace("\\n", "\n")
            if en.startswith("{PF}"):
                en = fullwidth(en[4:])
            b = en.replace("{MC}", "\x00MC\x00").encode("cp932")
            b = b.replace(b"\x00MC\x00", MC)
            if "/" in c[0]:
                a, size = c[0].split("/")
                out.append((int(a, 16), b, n, int(size)))
            else:
                out.append((int(c[0], 16), b, n))
    return out


def repoint_code(p, lui_at, old, new):
    """Rewrite the lui at lui_at and its addiu/ori partner from old to new address."""
    o = lui_at - BASE
    w = struct.unpack_from("<I", p, o)[0]
    rt = (w >> 16) & 31
    for k in range(1, 17):
        q = o + 4 * k
        w2 = struct.unpack_from("<I", p, q)[0]
        op = w2 >> 26
        if op in (0x09, 0x0D) and (w2 >> 21) & 31 == rt:
            lo = w2 & 0xFFFF
            a = (((w & 0xFFFF) << 16) + (lo - 0x10000 if op == 0x09 and lo & 0x8000 else lo)) & 0xFFFFFFFF
            if a != old:
                continue
            if op == 0x09:
                hi, lo2 = ((new + 0x8000) >> 16) & 0xFFFF, new & 0xFFFF
            else:
                hi, lo2 = (new >> 16) & 0xFFFF, new & 0xFFFF
            struct.pack_into("<I", p, o, (w & 0xFFFF0000) | hi)
            struct.pack_into("<I", p, q, (w2 & 0xFFFF0000) | lo2)
            return True
    return False


def apply(prog, log=None):
    p = bytearray(prog)
    dump = load_dump()
    free = [list(x) for x in pools()]
    starts = set(dump)
    for a, d in dump.items():   # room: up to the next string, else only the string's own 8-byte padding
        if a + d["room"] not in starts:
            d["room"] = min(d["room"], (len(d["text"].replace("|", "\n").encode("cp932")) + 1 + 7) & ~7)
    script, fixed = [], []
    for row in load_script():
        (fixed if len(row) == 4 else script).append(row)
    for addr, b, n in script:  # spare bytes after shorter English, before anything is moved
        if addr in dump and len(b) + 1 <= dump[addr]["room"]:
            s0 = (addr + len(b) + 1 + 3) & ~3
            if addr + dump[addr]["room"] - s0 >= 8:
                free.append([s0, addr + dump[addr]["room"]])
    free.sort(key=lambda f: f[1] - f[0])
    moved = 0
    for addr, b, n, size in fixed:
        o = addr - BASE
        old = bytes(p[o:o + size]).split(b"\0")[0]
        try:
            ok = len(old) >= 2 and old[0] >= 0x81 and bool(old.decode("cp932"))
        except UnicodeDecodeError:
            ok = False
        if not ok:
            raise SystemExit("program.tsv line %d: %06X/%d is not Japanese text" % (n, addr, size))
        if len(b) + 1 <= size:
            p[o:o + size] = b + b"\0" * (size - len(b))
            continue
        # too long: move it and repoint every aligned 32-bit pointer to it
        ptrs = [i + BASE for i in range(0, len(p) - 3, 4) if struct.unpack_from("<I", p, i)[0] == addr]
        if not ptrs:
            raise SystemExit("program.tsv line %d: %06X too long for %d bytes, no pointer to move it" % (n, addr, size))
        need = len(b) + 1
        blk = next((f for f in free if f[1] - f[0] >= need), None)
        if blk is None:
            raise SystemExit("program.tsv line %d: no free space left for %d bytes" % (n, need))
        new = blk[0]
        blk[0] = (blk[0] + need + 3) & ~3
        p[new - BASE:new - BASE + need] = b + b"\0"
        for ptr in ptrs:
            struct.pack_into("<I", p, ptr - BASE, new)
        if log:
            log("moved fixed %06X -> %06X (%d bytes; pointers %s)" % (addr, new, need,
                ",".join("%06X" % x for x in ptrs)))
        moved += 1
    for addr, b, n in script:
        if addr not in dump:
            raise SystemExit("program.tsv line %d: %06X is not a string in the dump" % (n, addr))
        d = dump[addr]
        fj = re.findall(r"%[-0-9.]*[a-z]", d["text"])
        fe = re.findall(r"%[-0-9.]*[a-z]", b.decode("cp932", "replace"))
        if fj != fe:
            raise SystemExit("program.tsv line %d: %06X format codes %s, Japanese has %s" % (n, addr, fe, fj))
        need = len(b) + 1
        if need <= d["room"]:
            o = addr - BASE
            p[o:o + d["room"]] = b + b"\0" * (d["room"] - len(b))
            continue
        if not d["ptrs"] and not d["code"]:
            raise SystemExit("program.tsv line %d: %06X too long (%d > %d) and no reference to move it"
                             % (n, addr, need, d["room"]))
        blk = next((f for f in free if f[1] - f[0] >= need), None)
        if blk is None:
            raise SystemExit("program.tsv line %d: no free space left for %d bytes" % (n, need))
        new = blk[0]
        blk[0] = (blk[0] + need + 3) & ~3
        p[new - BASE:new - BASE + need] = b + b"\0"
        for ptr in d["ptrs"]:
            struct.pack_into("<I", p, ptr - BASE, new)
        for lui in d["code"]:
            if not repoint_code(p, lui, addr, new):
                raise SystemExit("program.tsv line %d: code reference at %06X not repointed" % (n, lui))
        moved += 1
        if log:
            log("moved %06X -> %06X (%d bytes)" % (addr, new, need))
    if log:
        log("strings moved: %d; free left: %s" % (moved, [(hex(a), b - a) for a, b in free]))
    return bytes(p)


if __name__ == "__main__":
    apply(open(game.local_path(game.BOOT), "rb").read(), log=print)
