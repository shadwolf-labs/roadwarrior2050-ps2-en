#!/usr/bin/env python3
"""Every Japanese text string in the program (SLPS_204.81) with the places that use it.

A string = bytes up to a 0 byte, holding at least one Shift-JIS kana/kanji pair, decoding cleanly as cp932.
Uses: 32-bit words in the program equal to the string's RAM address (pointer tables), and lui/addiu (or ori)
pairs that build the address in code (within 16 instructions of each other).
Output: work/script_program.tsv (id, ram, file offset, room = bytes up to the next string/non-zero data,
pointer refs, code refs, text) and script/RW2050_script.xlsx (sheet "program", English column empty).
  python -X utf8 tools/scriptdump.py"""
import os
import re
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import game  # noqa: E402

BASE = 0xFF000                      # RAM = file offset + BASE
TEXT_START, TEXT_END = 0x130000, 0x266000   # file offsets holding the game's data strings
EXTRA_STARTS = [0x212E10]   # file offsets where a string starts right after non-zero data (objective 1)
JP = re.compile(rb"[\x81-\x84\x88-\x9f\xe0-\xea][\x40-\x7e\x80-\xfc]")


def plausible(c):
    """A character real game text uses (rules out binary data that happens to decode)."""
    o = ord(c)
    return (c == "\n" or 0x20 <= o < 0x7F or 0x3000 <= o <= 0x30FF or 0x4E00 <= o <= 0x9FFF
            or 0x2150 <= o <= 0x24FF or 0x3200 <= o <= 0x33FF   # NEC row 13 cells (memory-card logo)
            or 0xFF01 <= o <= 0xFF5E or c in "…‥・―－〜～×÷±○●◎◇◆□■△▲▽▼※→←↑↓“”‘’")


def strings(d):
    out = []
    i = TEXT_START
    while i < TEXT_END:
        if d[i] == 0:
            i += 1
            continue
        j = d.index(b"\0", i)
        for x in EXTRA_STARTS:
            if i < x < j:
                i = x
        s = d[i:j]
        ok = False
        if JP.search(s):
            try:
                t = s.decode("cp932")
                kana = sum(1 for c in t if "ぁ" <= c <= "ヿ")
                bad = sum(1 for c in t if not plausible(c))
                ok = (kana >= 1 and bad == 0 and "ERROR" not in t and "//" not in t
                      and sum(1 for c in t if ord(c) > 0x2000) >= 2)
            except UnicodeDecodeError:
                pass
        if ok:
            k = j
            while k < len(d) and d[k] == 0:
                k += 1
            out.append((i, s, t, k - i))
        i = j + 1
    return out


def refs(d, addrs):
    want = {a: ([], []) for a in addrs}
    code_end = 0x1000 + 0x130000  # code lies before the data strings
    for o in range(0x1000, len(d) - 3, 4):
        w = struct.unpack_from("<I", d, o)[0]
        if w in want:
            want[w][0].append(o + BASE)
    # lui rX, hi ; addiu/ori rY, rX, lo
    for o in range(0x1000, code_end, 4):
        w = struct.unpack_from("<I", d, o)[0]
        if w >> 26 != 0x0F:
            continue
        rt, hi = (w >> 16) & 31, w & 0xFFFF
        for k in range(1, 17):
            p = o + 4 * k
            w2 = struct.unpack_from("<I", d, p)[0]
            op = w2 >> 26
            if op in (0x09, 0x0D) and (w2 >> 21) & 31 == rt:
                lo = w2 & 0xFFFF
                a = (hi << 16) + (lo - 0x10000 if op == 0x09 and lo & 0x8000 else lo)
                if a in want:
                    want[a][1].append(o + BASE)
                if (w2 >> 16) & 31 == rt:
                    break
    return want


def main():
    d = open(game.local_path(game.BOOT), "rb").read()
    st = strings(d)
    r = refs(d, [o + BASE for o, *_ in st])
    rows = []
    for n, (o, s, t, room) in enumerate(st):
        a = o + BASE
        pr, cr = r[a]
        rows.append((n, a, o, len(s), room, pr, cr, t))
    os.makedirs(os.path.join(game.ROOT, "work"), exist_ok=True)
    with open(os.path.join(game.ROOT, "work", "script_program.tsv"), "w", encoding="utf8") as f:
        f.write("id\tram\toffset\tlen\troom\tptr_refs\tcode_refs\ttext\n")
        for n, a, o, ln, room, pr, cr, t in rows:
            f.write(f"{n}\t{a:06X}\t{o:06X}\t{ln}\t{room}\t{','.join('%06X' % x for x in pr)}\t"
                    f"{','.join('%06X' % x for x in cr)}\t{t.replace(chr(10), '|')}\n")
    try:
        import openpyxl
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "program"
        ws.append(["id", "ram", "room (bytes)", "used by", "Japanese", "English", "notes"])
        for n, a, o, ln, room, pr, cr, t in rows:
            used = ("ptr " + " ".join("%06X" % x for x in pr) if pr else "") + \
                   (" code " + " ".join("%06X" % x for x in cr) if cr else "")
            ws.append([n, "%06X" % a, room, used.strip(), t, "", ""])
        for col, wdt in zip("ABCDEFG", (6, 9, 8, 30, 50, 50, 30)):
            ws.column_dimensions[col].width = wdt
        os.makedirs(os.path.join(game.ROOT, "script"), exist_ok=True)
        wb.save(os.path.join(game.ROOT, "script", "RW2050_script.xlsx"))
    except ImportError:
        print("openpyxl missing: no xlsx")
    nref = sum(1 for x in rows if x[5] or x[6])
    print(len(rows), "strings,", sum(len(x[7]) for x in rows), "characters,", nref, "with a found reference")


if __name__ == "__main__":
    main()
