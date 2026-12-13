#!/usr/bin/env python3
"""Subtitles for the boss taunts (the only speech the game shows no text for).

How the game plays a voice: FUN_00103548(code), code = bank << 16 | clip << 8; bank 3 holds the voice bank of
the current boss (BOSS01/02/03.HD, clip k = sample k-1, tools/sdprog.py). Each boss is its own class:
  boss 1  object made at FUN_00183ba8, its voice calls 0x187554-0x188544
  boss 2  object made at FUN_00188988, its voice calls 0x18d840-0x190c20
  boss 3  object made at FUN_00191098, its voice calls 0x192508-0x198570
Every `jal FUN_00103548` in those ranges becomes `jal SUBV<n>`: a short routine that looks the clip up in
that boss's table, and if it is a spoken line, remembers it with a timer, then jumps on to FUN_00103548
(the sound plays exactly as before). The radio text draw (FUN_001acac0, reached by the tail jump at 0x1ACE50
in FUN_001ace18, every frame of a stage while not paused) becomes `j SUBDRAW`: it draws the radio as before,
then the remembered line, centred low on the screen over a dark band (same band call as the radio).

The lines are in script/en/bosssubs.tsv (boss, clip, Japanese, English).
  python -X utf8 tools/bosssubs.py        (writes work/preview/bosssubs.txt: the routine and the layout)"""
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "ps2"))
import game  # noqa: E402

BASE = 0xFF000
SUBS_AT = 0x1B22C0          # 0x1B22C0-0x1B2518: this routine, its tables and lines (end of the RAST pool)
SUBS_END = 0x1B2518
TSV = os.path.join(game.ROOT, "script", "en", "bosssubs.tsv")
PLAY = 0x103548
RADIO_DRAW, RADIO_TAIL = 0x1ACAC0, 0x1ACE50
RANGES = [(0x187000, 0x188600), (0x18D000, 0x190D00), (0x192400, 0x198600)]
SCALE = 1.2                 # radio text scale (DAT_00364c10)
SCALE_ADDR = 0x364C10
Y = 392                     # text top (screen 640x448); band from Y-4 to Y+26
CENTRE = 290                # between the item box (ends x 144) and the speedometer (starts x 456)
BAND = (136, 446)
FRAMES = 150                # 2.5 s at 60 fps
SOUND_ENTRY = 0x1DF398      # every sound goes through FUN_001df398: its first instruction becomes j HERO
SOUND_ENTRY_WORDS = (0x3C0F003E, 0x3C02003E)   # lui t7, 0x3e / lui v0, 0x3e (the second runs in the delay slot)
HERO_AT, HERO_END = 0x21EE10, 0x21EE80          # empty padding between .vutext and .data (no references)
HREC_AT, HREC_END = 0x362610, 0x362680          # empty padding between .rodata and .gcc_except_table
COLOUR = (0xFF, 0xD8, 0x70)  # warm yellow: not the radio's white


def load_lines():
    rows = []
    for line in open(TSV, encoding="utf8"):
        if line.startswith("#") or not line.strip():
            continue
        c = line.rstrip("\n").split("\t")
        if len(c) >= 4 and c[3].strip():
            who = c[0].strip()
            rows.append((who if who == "hero" else int(who), int(c[1], 0), c[3].strip()))
    return rows


def widths():
    import enfont
    _, w = enfont.build()
    return lambda t: sum(w[ord(ch) - 0x20] for ch in t)


def place(px, t):
    w = round(px(t) * SCALE)
    x = CENTRE - w // 2
    if x < BAND[0] + 4 or x + w > BAND[1] - 4:
        raise ValueError("subtitle too wide for the band: %r (%d px)" % (t, w))
    return x, w


def records(px, texts, label):
    src, layout = [], []
    for i, t in enumerate(texts):
        x, w = place(px, t)
        layout.append((t, x, w))
        src += [".align 1", "%s%d: .half %d" % (label, i, x), '.ascii "%s"' % t.replace('"', "'"), ".byte 0"]
    return src, layout


def source(rows, hero_recs):
    """Main block. Lines 1..n = boss lines, then the hero lines (records in the .rodata gap)."""
    px = widths()
    texts = []
    table = [[0] * 16 for _ in range(3)]
    for boss, clip, en in rows:
        if boss == "hero":
            continue
        if en not in texts:
            texts.append(en)
        table[boss - 1][clip] = texts.index(en) + 1
    src = ["SUBV1: b SUBV", "addiu v1, zero, 0",
           "SUBV2: b SUBV", "addiu v1, zero, 16",
           "SUBV3: addiu v1, zero, 32",
           "SUBV: lui t0, %hi(SBASE)",
           "addiu t0, t0, %lo(SBASE)",
           "srl t2, a0, 16",
           "addiu t3, zero, 3",
           "bne t2, t3, SPLAY",
           "srl t1, a0, 8",
           "andi t1, t1, 0x7f",
           "sltiu t2, t1, 16",
           "beq t2, zero, SPLAY",
           "addu t1, t1, v1",
           "addu t1, t1, t0",
           "lbu t1, SMAP-SBASE(t1)",
           "beq t1, zero, SPLAY",
           "addiu t2, zero, %d" % FRAMES,
           "sb t1, SCUR-SBASE(t0)",
           "sh t2, STIME-SBASE(t0)",
           "SPLAY: j 0x%X" % PLAY,
           "nop",
           # per-frame draw: the radio first, then our line
           "SUBDRAW: addiu sp, sp, -32",
           "sd ra, 0(sp)",
           "jal 0x%X" % RADIO_DRAW,
           "sd s0, 16(sp)",
           "lui s0, %hi(SBASE)",
           "addiu s0, s0, %lo(SBASE)",
           "lh t0, STIME-SBASE(s0)",
           "blez t0, SDONE",
           "addiu t0, t0, -1",
           "sh t0, STIME-SBASE(s0)",
           "li a0, 0x2fc830",                 # drawing state, as the radio sets before its band
           "jal 0x1d0880",
           "addiu a1, zero, 2",
           "addiu a0, zero, %d" % BAND[0],     # band: FUN_00104a08(x1, y1, x2, y2, depth, ABGR)
           "addiu a1, zero, %d" % (Y - 4),
           "addiu a2, zero, %d" % BAND[1],
           "addiu a3, zero, %d" % (Y + 26),
           "li t0, 0xffffff",
           "li t1, 0x60000000",
           "jal 0x104a08",
           "nop",
           "lbu t1, SCUR-SBASE(s0)",
           "sll t1, t1, 2",
           "addu t1, t1, s0",
           "lw a0, SPTR-SBASE-4(t1)",         # record: u16 x, text
           "lhu a1, 0(a0)",
           "addiu a0, a0, 2",
           "lui t0, %%hi(0x%X)" % SCALE_ADDR,     # FUN_001b3078(f12 sx, f13 sy, a0 text, a1 x, a2 y, a3 r, t0 g, t1 b)
           "lwc1 f12, %%lo(0x%X)(t0)" % SCALE_ADDR,
           "lwc1 f13, %%lo(0x%X)(t0)" % SCALE_ADDR,
           "addiu a2, zero, %d" % Y,
           "addiu a3, zero, %d" % COLOUR[0],
           "addiu t0, zero, %d" % COLOUR[1],
           "jal 0x1b3078",
           "addiu t1, zero, %d" % COLOUR[2],
           "SDONE: ld ra, 0(sp)",
           "ld s0, 16(sp)",
           "jr ra",
           "addiu sp, sp, 32",
           ".align 4",
           "SBASE:",
           "STIME: .half 0",                  # frames left
           "SCUR: .byte 0", ".byte 0"]        # line shown (1-based)
    src.append("SMAP: .byte " + ", ".join(str(v) for row in table for v in row))
    src.append(".align 2")
    src.append("SPTR: .word " + ", ".join(["REC%d" % i for i in range(len(texts))] +
                                          ["0x%X" % a for a in hero_recs]))
    rec, layout = records(px, texts, "REC")
    return "\n".join(src + rec), layout, len(texts)


def hero_source(rows, first_line, labels):
    """Hook at the sound routine's entry: if the sound is in HTAB, set that line and its timer."""
    tab = []
    for who, code, en in rows:
        if who == "hero":
            tab.append((code, first_line + len(tab)))
    src = ["HERO: lui t8, %hi(HTAB)",
           "addiu t8, t8, %lo(HTAB)",
           "HLOOP: lw t9, 0(t8)",
           "beq t9, zero, HRET",
           "addiu t8, t8, 8",
           "bne t9, a0, HLOOP",
           "nop",
           "lw t9, -4(t8)",
           "lui t8, %%hi(0x%X)" % labels["SBASE"],
           "sb t9, %%lo(0x%X)(t8)" % labels["SCUR"],
           "addiu t9, zero, %d" % FRAMES,
           "sh t9, %%lo(0x%X)(t8)" % labels["STIME"],
           "HRET: lui t7, 0x3e",               # the instruction the jump replaced
           "j 0x%X" % (SOUND_ENTRY + 8),
           "nop",
           ".align 2",
           "HTAB: .word " + ", ".join("0x%X, %d" % t for t in tab) + (", 0" if tab else "0")]
    return "\n".join(src)


def build():
    """-> pieces [(address, bytes)], labels, layout, source."""
    from mipsasm import assemble
    rows = load_lines()
    px = widths()
    hero_texts = [en for who, _, en in rows if who == "hero"]
    hsrc, hlayout = records(px, hero_texts, "HREC")
    hrec, hlab = assemble("\n".join(hsrc), origin=HREC_AT, ee=True)
    src, layout, nboss = source(rows, [hlab["HREC%d" % i] for i in range(len(hero_texts))])
    code, labels = assemble(src, origin=SUBS_AT, ee=True)
    hook_src = hero_source(rows, nboss + 1, labels)
    hook, klab = assemble(hook_src, origin=HERO_AT, ee=True)
    for at, data, end, what in ((SUBS_AT, code, SUBS_END, "subtitle block"), (HREC_AT, hrec, HREC_END, "hero lines"),
                                (HERO_AT, hook, HERO_END, "sound hook")):
        if at + len(data) > end:
            raise ValueError("%s too big: %d bytes, room %d" % (what, len(data), end - at))
    labels.update(klab)
    return [(SUBS_AT, code), (HREC_AT, hrec), (HERO_AT, hook)], labels, layout + hlayout, src + "\n\n" + hook_src


def patch_program(prog):
    """Write the routine and redirect the boss voice calls and the radio draw."""
    from mipsasm import assemble
    prog = bytearray(prog)
    pieces, labels, layout, _ = build()
    for at, data in pieces:
        o = at - BASE
        if any(prog[o:o + len(data)]) and at != SUBS_AT:
            raise ValueError("padding at %X is not empty" % at)
        prog[o:o + len(data)] = data
    if struct.unpack_from("<2I", prog, SOUND_ENTRY - BASE) != SOUND_ENTRY_WORDS:
        raise ValueError("sound routine entry not as expected at %X" % SOUND_ENTRY)
    struct.pack_into("<I", prog, SOUND_ENTRY - BASE, 0x08000000 | (labels["HERO"] >> 2))
    jal_play = 0x0C000000 | (PLAY >> 2)
    n = 0
    for k, (lo, hi) in enumerate(RANGES):
        new = 0x0C000000 | (labels["SUBV%d" % (k + 1)] >> 2)
        for a in range(lo, hi, 4):
            if struct.unpack_from("<I", prog, a - BASE)[0] == jal_play:
                struct.pack_into("<I", prog, a - BASE, new)
                n += 1
    old = struct.unpack_from("<I", prog, RADIO_TAIL - BASE)[0]
    if old != 0x08000000 | (RADIO_DRAW >> 2):
        raise ValueError("radio draw tail jump not found at %X (%08X)" % (RADIO_TAIL, old))
    struct.pack_into("<I", prog, RADIO_TAIL - BASE, 0x08000000 | (labels["SUBDRAW"] >> 2))
    return bytes(prog), n


def main():
    pieces, labels, layout, src = build()
    code = b"".join(p[1] for p in pieces)
    prog = open(game.local_path(game.BOOT), "rb").read()
    _, n = patch_program(prog)
    out = os.path.join(game.ROOT, "work", "preview", "bosssubs.txt")
    with open(out, "w", encoding="utf8") as f:
        f.write(src + "\n\n")
        for k, v in sorted(labels.items(), key=lambda x: x[1]):
            f.write("%-8s %X\n" % (k, v))
        for t, x, w in layout:
            f.write("x %3d  w %3d  %s\n" % (x, w, t))
    print("%d bytes in 3 pieces (%s), %d boss voice calls redirected, %d lines" %
          (len(code), ", ".join("%X: %d" % (a, len(d)) for a, d in pieces), n, len(layout)))
    for t, x, w in layout:
        print("  x %3d  w %3d  %s" % (x, w, t))


if __name__ == "__main__":
    main()
