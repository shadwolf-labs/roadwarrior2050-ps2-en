#!/usr/bin/env python3
"""English letters for the game's 20x20 font (DATA/SYS/F20_4.BIN, 4-bit, 200 bytes a glyph, low nibble = left
pixel). ASCII 0x20-0x7E go into cells CELL0.. (the Greek/Cyrillic rows, unused by the game's text), drawn
left-aligned from DejaVu Sans Bold with the game's own metrics (capitals ~13 px on baseline row 16, descenders
to row 19, 16 shades). Each letter's advance is even (the rasterizer copies whole bytes = 2 pixels), stored in
WIDTHS (used by tools/textpatch.py).

  python -X utf8 tools/enfont.py [SHEET.png]      writes a preview sheet (default work/sheets/enfont.png)"""
import os
import sys

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import game  # noqa: E402

TTF = os.path.join(HERE, "from_ps1", "fonts", "DejaVuSans-Bold.ttf")
SIZE = 17          # capital height ~12-13 px, as the game's full-width letters
BASELINE = 16      # row the letters stand on
TRACK = 0          # extra pixels between letters (even rounding adds ~0.5 px on average)
SPACE = 6          # advance of a space
CELL0 = 479        # font cell of ' ' (SJIS 0x839F, Greek row); '~' ends at cell 573 (0x8440)
FIRST, LAST = 0x20, 0x7E


def glyph_index(code):
    """The game's own glyph number for a Shift-JIS code (FUN_001b1f38)."""
    if code < 0x8740:
        v = (code + 0x7EC0) & 0xFFFF
        return (v >> 8) * 0xC0 + (v & 0xFF)
    v = (code + 0x78C0) & 0xFFFF
    return (v >> 8) * 0xC0 + (v & 0xFF) + 0x300


def render():
    """{char: (20x20 list of 0-15 levels, advance)}"""
    font = ImageFont.truetype(TTF, SIZE)
    asc = font.getmetrics()[0]
    out = {}
    for c in range(FIRST, LAST + 1):
        ch = chr(c)
        im = Image.new("L", (40, 24), 0)
        d = ImageDraw.Draw(im)
        d.text((1, BASELINE - asc), ch, font=font, fill=255)
        box = im.getbbox()
        if ch == " " or not box:
            out[ch] = ([[0] * 20 for _ in range(20)], SPACE)
            continue
        left = box[0]
        ink_w = box[2] - left
        adv = ink_w + 1 + TRACK          # ink aligned to x 0: spacing from the ink, not the bearings
        adv += adv & 1
        adv = min(adv, 20)
        px = [[0] * 20 for _ in range(20)]
        for y in range(20):
            for x in range(min(20, ink_w)):
                v = im.getpixel((left + x, y))
                px[y][x] = (v * 15 + 127) // 255
        out[ch] = (px, adv)
    return out


def cell_bytes(px):
    b = bytearray(200)
    for y in range(20):
        for x in range(0, 20, 2):
            b[y * 10 + x // 2] = px[y][x] | (px[y][x + 1] << 4)
    return bytes(b)


def build(font_data=None):
    """Return (new F20_4.BIN bytes, WIDTHS bytes for 0x20..0x7E)."""
    data = bytearray(font_data or open(game.local_path(game.FONT), "rb").read())
    glyphs = render()
    widths = bytearray()
    for c in range(FIRST, LAST + 1):
        px, adv = glyphs[chr(c)]
        o = (CELL0 + c - FIRST) * 200
        data[o:o + 200] = cell_bytes(px)
        widths.append(adv)
    return bytes(data), bytes(widths)


def sheet(path, sample="Tch! So the cure's in Tokyo... 300 km to go? (Genshiro Okawara)"):
    data, widths = build()
    w = sum(widths[ord(c) - FIRST] for c in sample) + 4
    im = Image.new("L", (w, 24), 0)
    x = 2
    for c in sample:
        o = (CELL0 + ord(c) - FIRST) * 200
        for y in range(20):
            for i in range(10):
                b = data[o + y * 10 + i]
                for k, v in ((0, b & 15), (1, b >> 4)):
                    if v and x + 2 * i + k < w:
                        im.putpixel((x + 2 * i + k, y + 2), v * 17)
        x += widths[ord(c) - FIRST]
    im = im.resize((w * 3, 72), Image.NEAREST)
    im.save(path)
    return path


if __name__ == "__main__":
    print(sheet(sys.argv[1] if len(sys.argv) > 1 else os.path.join(game.ROOT, "work", "sheets", "enfont.png")))
