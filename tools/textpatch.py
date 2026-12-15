#!/usr/bin/env python3
"""Program patch for English text: proportional ASCII letters in the game's text rasterizer.

The game turns a string into a 4-bit picture (canvas 512 px wide, *$2FE5E0) with FUN_001b1f38 (plain text) and
FUN_001b2518 (outlined text; FUN_001b2708 is an unused third copy), each character 20 px wide, and measures lines
with FUN_001b1cd8 (to clear the canvas right of short lines). See NOTES.md "Text drawing".

RAST replaces FUN_001b1f38 in its own space (1,504 bytes); the other two copies jump to it:
  - Shift-JIS pair 0x8140-0x98FF: the game's glyph, 20 px, exactly as before.
  - 0x0A: new line (+20 px).
  - full-width ASCII pairs (0-9, A-Z, a-z, the space and punctuation: the shop's item names, which its
    picture font needs full-width, also reach dialogue through "%s") are drawn as the ASCII letter below.
  - any other byte: ASCII 0x20-0x7E from our letters in font cells CELL0.. (tools/enfont.py), advance from
    WIDTHS (even, so whole bytes are copied); other bytes are drawn as a space. Only advance/2 bytes per row are
    written, so a letter never spills past its own width.
FUN_001b1cd8's single-byte branch (+20) is sent to MSTUB, which adds the same WIDTHS value.

  python -X utf8 tools/textpatch.py     (check: assembles and prints sizes)"""
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "ps2"))
import game  # noqa: E402
import enfont  # noqa: E402
from mipsasm import assemble  # noqa: E402

BASE = 0xFF000            # RAM = file offset + BASE
RAST_AT, RAST_END = 0x1B1F38, 0x1B2518
OUTLINE_AT = 0x1B2518     # FUN_001b2518
SPARE_AT = 0x1B2708       # FUN_001b2708 (no caller)
MEASURE_BRANCH = 0x1B1D30  # bnel a1, v0(=10), $1B1D58 ; addiu a2, a2, 20
MEASURE_NEXT = 0x1B1D58    # addiu a0, a0, 1
MEASURE_PAIR = 0x1B1D24    # addiu a0, a0, 2 ; b $1B1D5C ; addiu a2, a2, 20 (a pair: +20)
MEASURE_PAIR_NEXT = 0x1B1D5C

SRC = """
RAST:                       # a0 text, a1 canvas, a2 rect {x0, y0, out max x, out max y + 20}
    addiu sp, sp, -16
    sd s0, 0(sp)
    sd ra, 8(sp)
    lw t0, 0(a2)
    lw t1, 4(a2)
    move t2, t0             # x
    move t3, t1             # y
    move t4, t0             # max x
    lui t5, 0x30
    lw t5, -0x1A20(t5)      # canvas width *$2FE5E0
    lui t6, 0x36
    lw t6, 0x5AFC(t6)       # font *$365AFC
loop:
    lbu v0, 0(a0)
    beq v0, zero, done
    lbu v1, 1(a0)
    sll t7, v0, 8
    or t7, t7, v1
    addiu t8, t7, 0x7EC0
    andi t8, t8, 0xFFFF
    sltiu t9, t8, 0x17C0
    beq t9, zero, single
    nop
    jal FW                  # full-width ASCII (the shop's item names) -> our proportional letter
    move t9, t7
    bne v0, zero, ascii
    addiu a0, a0, 2
    li t9, 0x8740
    sltu t9, t7, t9
    bne t9, zero, lowrows
    move a3, zero
    addiu t8, t7, 0x78C0
    andi t8, t8, 0xFFFF
    addiu a3, zero, 0x300
lowrows:
    srl v0, t8, 8
    andi v1, t8, 0xFF
    sll t9, v0, 6
    sll v0, v0, 7
    addu v0, v0, t9
    addu v0, v0, v1
    addu v0, v0, a3         # glyph number
    b draw
    addiu a3, zero, 20      # advance
single:
    addiu a0, a0, 1
    addiu t9, zero, 10
    bne v0, t9, ascii
    nop
    addiu t3, t3, 20        # new line
    b loop
    move t2, t0
ascii:
    addiu v0, v0, -0x20
    sltiu t9, v0, 95
    bne t9, zero, inrange
    nop
    move v0, zero
inrange:
    la t9, WIDTHS
    addu t9, t9, v0
    lbu a3, 0(t9)
    addiu v0, v0, CELL0
draw:                       # v0 glyph number, a3 advance (even)
    sll t9, v0, 7
    sll v1, v0, 6
    addu t9, t9, v1
    sll v1, v0, 3
    addu t9, t9, v1
    addu t9, t9, t6         # source = font + glyph * 200
    subu v1, t3, t1
    mult v1, t5
    mflo v1
    subu v0, t2, t0
    addu v1, v1, v0         # pixel offset of the cell's top left
    addiu t7, zero, 20      # rows
row:
    srl v0, v1, 1
    addu v0, v0, a1         # destination byte
    srl t8, a3, 1           # bytes to copy (advance / 2)
    move at, t9
byte:
    lbu s0, 0(at)
    sb s0, 0(v0)
    addiu at, at, 1
    addiu t8, t8, -1
    bne t8, zero, byte
    addiu v0, v0, 1
    addiu t9, t9, 10        # next glyph row
    addu v1, v1, t5         # next canvas row
    addiu t7, t7, -1
    bne t7, zero, row
    nop
    addu t2, t2, a3
    slt t9, t4, t2
    beq t9, zero, loop
    nop
    b loop
    move t4, t2
done:
    sw t4, 8(a2)
    addiu t3, t3, 20
    sw t3, 12(a2)
    ld s0, 0(sp)
    ld ra, 8(sp)
    jr ra
    addiu sp, sp, 16

FW:                         # t9 = Shift-JIS pair -> v0 = its ASCII character, 0 if none (uses at)
    li at, 0x824F
    subu v0, t9, at
    sltiu at, v0, 10
    bne at, zero, fwadd
    addiu at, zero, 0x30    # 0-9
    li at, 0x8260
    subu v0, t9, at
    sltiu at, v0, 26
    bne at, zero, fwadd
    addiu at, zero, 0x41    # A-Z
    li at, 0x8281
    subu v0, t9, at
    sltiu at, v0, 26
    bne at, zero, fwadd
    addiu at, zero, 0x61    # a-z
    la v0, FWTAB
fwloop:
    lhu at, 0(v0)
    beq at, zero, fwnone
    nop
    beq at, t9, fwhit
    nop
    b fwloop
    addiu v0, v0, 4
fwhit:
    jr ra
    lhu v0, 2(v0)
fwnone:
    jr ra
    move v0, zero
fwadd:
    jr ra
    addu v0, v0, at

MPAIR:                      # FUN_001b1cd8, a Shift-JIS pair (a1 = first byte): +20, or a letter's width
    move v1, ra
    lbu v0, 1(a0)
    sll t9, a1, 8
    jal FW
    or t9, t9, v0
    move ra, v1
    addiu a0, a0, 2
    beq v0, zero, mwide
    addiu a2, a2, 20
    addiu a2, a2, -20
    addiu v0, v0, -0x20
    la v1, WIDTHS
    addu v1, v1, v0
    lbu v0, 0(v1)
    addu a2, a2, v0
mwide:
    j MEASURE_PAIR_NEXT
    nop

MSTUB:                      # FUN_001b1cd8: a1 = this byte, a2 = line width so far
    addiu v0, a1, -0x20
    sltiu v1, v0, 95
    bne v1, zero, minrange
    nop
    move v0, zero
minrange:
    la v1, WIDTHS
    addu v1, v1, v0
    lbu v0, 0(v1)
    addu a2, a2, v0
    j MEASURE_NEXT
    nop

"""
FW_PUNCT = " -.!?"  # what the shop names use (space only) and a few spares


def fwtab():
    """(Shift-JIS pair, ASCII) for the full-width space and punctuation; 0-ended."""
    out = []
    for c in FW_PUNCT:
        try:
            b = ("\u3000" if c == " " else chr(ord(c) + 0xFEE0)).encode("cp932")
        except UnicodeEncodeError:
            continue
        out.append("    .half 0x%04X, 0x%02X" % (b[0] << 8 | b[1], ord(c)))
    return "FWTAB:\n" + "\n".join(out) + "\n    .half 0, 0\nWIDTHS:\n"


def build_code():
    _, widths = enfont.build()
    src = SRC + fwtab() + "    .byte " + ", ".join(str(b) for b in widths) + "\n"
    code, labels = assemble(src, origin=RAST_AT, ee=True,
                            extern={"CELL0": enfont.CELL0, "MEASURE_NEXT": MEASURE_NEXT,
                                    "MEASURE_PAIR_NEXT": MEASURE_PAIR_NEXT})
    if RAST_AT + len(code) > RAST_END:
        raise SystemExit("rasterizer too big: %d bytes" % len(code))
    return code, labels


def patch(prog):
    """Return the program with the English text patch applied."""
    p = bytearray(prog)
    code, labels = build_code()
    o = RAST_AT - BASE
    p[o:o + len(code)] = code
    jump, _ = assemble("j RAST\nnop\n", origin=OUTLINE_AT, ee=True, extern={"RAST": RAST_AT})
    for at in (OUTLINE_AT, SPARE_AT):
        p[at - BASE:at - BASE + 8] = jump
    br, _ = assemble("bne a1, v0, MSTUB\nnop\n", origin=MEASURE_BRANCH, ee=True,
                     extern={"MSTUB": labels["MSTUB"]})
    old = struct.unpack_from("<I", prog, MEASURE_BRANCH - BASE)[0]
    if old != 0x54A20009:
        raise SystemExit("unexpected instruction at the measure branch: %08X" % old)
    p[MEASURE_BRANCH - BASE:MEASURE_BRANCH - BASE + 8] = br
    if prog[MEASURE_PAIR - BASE:MEASURE_PAIR - BASE + 8] != bytes.fromhex("020084240c000010"):
        raise SystemExit("unexpected instructions at the measure pair branch")
    jp, _ = assemble("j MPAIR\nnop\n", origin=MEASURE_PAIR, ee=True, extern={"MPAIR": labels["MPAIR"]})
    p[MEASURE_PAIR - BASE:MEASURE_PAIR - BASE + 8] = jp
    return bytes(p)


if __name__ == "__main__":
    code, labels = build_code()
    print("rasterizer + stub + widths: %d of %d bytes" % (len(code), RAST_END - RAST_AT))
    print({k: hex(v) for k, v in labels.items() if k in ("RAST", "MSTUB", "WIDTHS")})
