#!/usr/bin/env python3
"""English pictures for the build (tools/build.py calls files()).

pages(): story text pages (script/pictures/pages.json): each 30-px line slot is cleared and the English line
drawn in the same style as the Japanese (light serif letters with a dark soft glow; Libre Baskerville Bold,
SIL OFL), condensed if it would not fit the 630-px width.

  python -X utf8 tools/pictures.py preview [OUTDIR]    PNGs of every edited picture (default work/preview)"""
import json
import os
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "ps2"))
import game  # noqa: E402
from tiedit import TI  # noqa: E402

SERIF = os.path.join(HERE, "fonts", "LibreBaskerville-VF.ttf")
PAGES = os.path.join(game.ROOT, "script", "pictures", "pages.json")
BOXES = os.path.join(game.ROOT, "script", "pictures", "boxes.json")
PITCH = 30
MAXW = 630


SANS = os.path.join(HERE, "from_ps1", "fonts", "DejaVuSans-Bold.ttf")


def get_font(name, size):
    return ImageFont.truetype(SANS, size) if name == "sans" else serif(size)


def serif(size, weight="Bold"):
    f = ImageFont.truetype(SERIF, size)
    f.set_variation_by_name(weight)
    return f


def glow_text(text, font, size_box, x=2, baseline=22, fill=(232, 232, 232, 232), glow=150, maxw=MAXW):
    """RGBA picture (size_box) with text in light letters on a dark soft glow, condensed to fit maxw."""
    w, h = size_box
    asc = font.getmetrics()[0]
    tw = int(font.getlength(text)) + 8
    big = Image.new("L", (tw + x + 8, h), 0)
    ImageDraw.Draw(big).text((x, baseline - asc), text, font=font, fill=255)
    if tw + x > maxw:
        big = big.resize((maxw, h), Image.LANCZOS)
    mask = Image.new("L", (w, h), 0)
    mask.paste(big.crop((0, 0, min(w, big.width), h)), (0, 0))
    halo = mask.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(2))
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    shade = Image.new("RGBA", (w, h), (0, 0, 0, 255))
    out.paste(shade, (0, 0), halo.point(lambda v: v * glow // 255))
    letters = Image.new("RGBA", (w, h), fill)
    letters.putalpha(mask.point(lambda v: v * fill[3] // 255))
    return Image.alpha_composite(out, letters)


def pages():
    spec = json.load(open(PAGES, encoding="utf8"))
    out = {}
    font = serif(19)
    for path, p in spec.items():
        if path.startswith("_"):
            continue
        t = TI(open(game.local_path(path), "rb").read())
        im = t.image()
        clear = Image.new("RGBA", (t.w, PITCH), (0, 0, 0, 0))
        keeps = p.get("keep_right", {})
        for k, line in enumerate(p["lines"]):
            if line is None:
                continue
            keep = keeps.get(str(k))
            y = PITCH * k
            row = im.crop((0, y, t.w, y + PITCH))
            new = clear.copy()
            if keep:
                new.paste(row.crop((keep, 0, t.w, PITCH)), (keep, 0))
            if line:
                txt = glow_text(line, font, (keep or t.w, PITCH), maxw=(keep or MAXW) - 4)
                new.paste(txt, (0, 0))
            t.put(new, (0, y))
        out[path] = t
    return out


def draw_text(canvas, xy, text, font, align="left", maxw=None, fill=(232, 232, 232, 232), glow=150):
    """Draw text onto an RGBA canvas at (x, baseline), condensed to maxw, with an optional dark glow."""
    asc, desc = font.getmetrics()
    tw = int(font.getlength(text)) + 4
    h = asc + desc + 8
    m = Image.new("L", (tw + 4, h), 0)
    ImageDraw.Draw(m).text((2, 4), text, font=font, fill=255)
    if maxw and m.width > maxw:
        m = m.resize((maxw, h), Image.LANCZOS)
    x, base = xy
    if align == "center":
        x -= m.width // 2
    elif align == "right":
        x -= m.width
    top = base - asc - 4
    mask = Image.new("L", canvas.size, 0)
    mask.paste(m, (x - 2, top))
    layer = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    if glow:
        halo = mask.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(2))
        layer.paste(Image.new("RGBA", canvas.size, (0, 0, 0, 255)), (0, 0), halo.point(lambda v: v * glow // 255))
    letters = Image.new("RGBA", canvas.size, fill)
    letters.putalpha(mask.point(lambda v: v * fill[3] // 255))
    layer = Image.alpha_composite(layer, letters)
    return Image.alpha_composite(canvas, layer)


def sample_fill(region):
    """Colour of a word's letters: the median of its brighter opaque pixels."""
    import numpy as np
    a = np.asarray(region.convert("RGBA")).reshape(-1, 4)
    a = a[a[:, 3] > 200]
    if not len(a):
        return (232, 232, 232, 255)
    lum = a[:, :3].mean(1)
    top = a[lum >= np.percentile(lum, 50)]
    return tuple(int(v) for v in np.median(top, 0))


def erase(im, box, thresh=18, grow=2):
    """Remove text from a textured background inside box: background estimated by blending the clean rows
    just above and below the box; pixels that differ (letters, shadows) are refilled row by row from their
    nearest clean neighbours on the same row (keeps horizontal brushing)."""
    import numpy as np
    x0, y0, x1, y1 = box
    a = np.asarray(im.convert("RGBA")).astype(np.float32)
    L = a[:, :, :3].mean(2)
    top = L[y0 - 4:y0].mean(0)
    bot = L[y1:y1 + 4].mean(0)
    t = np.linspace(0, 1, y1 - y0)[:, None]
    bg = top[None, :] * (1 - t) + bot[None, :] * t
    m = np.zeros(L.shape, bool)
    m[y0:y1, x0:x1] = np.abs(L[y0:y1, x0:x1] - bg[:, x0:x1]) > thresh
    mi = Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(2 * grow + 1))
    m = np.asarray(mi) > 0
    m[:y0] = False; m[y1:] = False; m[:, :x0] = False; m[:, x1:] = False
    for y in range(y0, y1):
        row = m[y]
        if not row.any():
            continue
        xs = np.arange(a.shape[1])
        good = ~row
        for c in range(4):
            a[y, row, c] = np.interp(xs[row], xs[good], a[y, good, c])
    return Image.fromarray(a.clip(0, 255).astype(np.uint8), "RGBA")


def erase_white(im, box, minchan=150, grow=4, iters=600):
    """Remove white letters (and a grow-px rim for edges/shadow) inside box from a busy background: the marked
    pixels are filled by smoothly spreading the surrounding colours inward (harmonic fill)."""
    import numpy as np
    x0, y0, x1, y1 = box
    a = np.asarray(im.convert("RGBA")).astype(np.float32)
    m = np.zeros(a.shape[:2], bool)
    m[y0:y1, x0:x1] = a[y0:y1, x0:x1, :3].min(2) > minchan
    m = np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(2 * grow + 1))) > 0
    ys, xs = np.where(m)
    if not len(ys):
        return im
    # first guess: row interpolation, then relax (each marked pixel = mean of its 4 neighbours)
    for y in np.unique(ys):
        row = m[y]
        good = ~row
        X = np.arange(a.shape[1])
        for c in range(4):
            a[y, row, c] = np.interp(X[row], X[good], a[y, good, c])
    sy0, sy1, sx0, sx1 = ys.min() - 1, ys.max() + 2, xs.min() - 1, xs.max() + 2
    sub = a[sy0:sy1, sx0:sx1].copy()
    mm = m[sy0:sy1, sx0:sx1]
    for _ in range(iters):
        avg = (np.roll(sub, 1, 0) + np.roll(sub, -1, 0) + np.roll(sub, 1, 1) + np.roll(sub, -1, 1)) / 4
        sub[mm] = avg[mm]
    a[sy0:sy1, sx0:sx1] = sub
    return Image.fromarray(a.clip(0, 255).astype(np.uint8), "RGBA")


def boxes(out=None):
    spec = json.load(open(BOXES, encoding="utf8"))
    out = {} if out is None else out
    for path, p in spec.items():
        if path.startswith("_"):
            continue
        t = out.get(path) or TI(open(game.local_path(path), "rb").read())
        im = t.image()
        if "pieces" in p:
            draw_pieces(t, im, p)
            out[path] = t
            continue
        st = p.get("style", {})
        for box in p.get("erase", []):
            im = erase(im, box, p.get("erase_thresh", 18))
        for e in p.get("erase_white", []):
            im = erase_white(im, e["box"], e.get("minchan", 150), e.get("grow", 4))
        for wd in p.get("words", []):
            x0, y0, x1, y1 = wd["box"]
            region = im.crop((x0, y0, x1, y1))
            fill = tuple(wd.get("fill", st.get("fill") or sample_fill(region)))
            im.paste(Image.new("RGBA", (x1 - x0, y1 - y0), (0, 0, 0, 0)), (x0, y0))
            font = get_font(wd.get("font", st.get("font")), wd.get("size", st.get("size", 30)))
            pad = wd.get("pad", 2)
            layer = draw_text(Image.new("RGBA", im.size, (0, 0, 0, 0)), ((x0 + x1) // 2, y0 + wd.get("base", st.get("base", 25))),
                              wd["text"], font, "center", x1 - x0 - 2 * pad, fill, wd.get("glow", st.get("glow", 0)))
            im.paste(layer.crop((x0, y0, x1, y1)), (x0, y0))
        for x0, y0, x1, y1 in p.get("clear", []):
            im.paste(Image.new("RGBA", (x1 - x0, y1 - y0), (0, 0, 0, 0)), (x0, y0))
        for tx in p.get("text", []):
            font = get_font(tx.get("font", st.get("font")), tx.get("size", st.get("size", 22)))
            fill = tuple(tx.get("fill", st.get("fill", (232, 232, 232, 232))))
            im = draw_text(im, tx["xy"], tx["text"], font, tx.get("align", "left"), tx.get("maxw"), fill,
                           tx.get("glow", st.get("glow", 150)))
        t.put(im)
        out[path] = t
    return out


def draw_pieces(t, im, p):
    """The game cuts strips [screen x, y, w, h, texture u, v] out of the picture: draw the English as the
    screen shows it, then copy each strip back to its place in the texture (other texture areas kept)."""
    st = p.get("style", {})
    screen = Image.new("RGBA", (640, 448), (0, 0, 0, 0))
    for tx in p["text"]:
        font = get_font(tx.get("font", st.get("font")), tx.get("size", st.get("size", 22)))
        fill = tuple(tx.get("fill", st.get("fill", (232, 232, 232, 232))))
        screen = draw_text(screen, tx["xy"], tx["text"], font, tx.get("align", "left"), tx.get("maxw"), fill,
                           tx.get("glow", st.get("glow", 150)))
    for sx, sy, w, h, u, v in p["pieces"]:
        im.paste(screen.crop((sx, sy, sx + w, sy + h)), (u, v))
    t.put(im)


SHOPNAMES = os.path.join(game.ROOT, "script", "pictures", "shopnames.json")
SHOP_CAT = "DATA/EFFECT/SHOP.CAT"
OBLIQUE = os.path.join(HERE, "from_ps1", "fonts", "DejaVuSans-BoldOblique.ttf")
# The original header = up to 4 kanji cells of 36x34 (7 per row) + label. English: the cell loop of
# FUN_0014cc70 is changed to 2 cells per row of 126x17, one whole name per cell (20 cells in the old grid area).
CELL_W, CELL_H, PER_ROW, ROWS, TOP = 126, 17, 2, 10, 34
NAME_X, LABEL_GAP, SIZE, BASE = 38, 0, 16, 13
SHOP_CODE = [  # (ram, original word, new word)
    (0x14CE90, 0x24090024, 0x24090000 | CELL_W),    # li t1, 0x24: u step and x step
    (0x14CEA0, 0x24030007, 0x24030000 | PER_ROW),   # li v1, 7: cells per row
    (0x14CEA4, 0x240D0022, 0x240D0000 | CELL_H),    # li t5, 0x22: v step
    (0x14CEC8, 0x24070024, 0x24070000 | CELL_W),    # li a3, 0x24: width
    (0x14CECC, 0x24080022, 0x24080000 | CELL_H),    # li t0, 0x22: height
]


def cat_offsets(data):
    import struct
    offs, i = [], 0
    while True:
        o = struct.unpack_from("<I", data, 4 * i)[0]
        if o == 0xFFFFFFFF:
            return offs
        offs.append(o)
        i += 1


def shopnames():
    """-> (new SHOP.CAT bytes, [(ram, bytes)] program patches, [(ram, old, new)] code words)."""
    import struct
    spec = json.load(open(SHOPNAMES, encoding="utf8"))
    data = open(game.local_path(SHOP_CAT), "rb").read()
    offs = cat_offsets(data)
    font = ImageFont.truetype(OBLIQUE, SIZE)
    cells_tab = []
    for group, pic in (("PA", 0), ("SA", 1)):
        t = TI(data, offs[pic])
        im = t.image()
        fill = sample_fill(im.crop((0, 34, 252, 68)))
        im.paste(Image.new("RGBA", (252, TOP + CELL_H * ROWS), (0, 0, 0, 0)), (0, 0))
        im = draw_text(im, (2, BASE), spec["label"][group], font, "left", 228, fill, 220)
        names = spec[group]
        if len(names) > PER_ROW * ROWS:
            raise ValueError("shop names: too many for SHOP.CAT #%d" % pic)
        for c, name in enumerate(names):
            cell = draw_text(Image.new("RGBA", (CELL_W, CELL_H), (0, 0, 0, 0)), (CELL_W - 2, BASE), name,
                             font, "right", CELL_W - 4, fill, 220)
            im.paste(cell, ((c % PER_ROW) * CELL_W, (c // PER_ROW) * CELL_H + TOP))
            cells_tab.append([c, -1, -1, -1])
        t.put(im)
        data = t.bytes()
    lx = NAME_X + CELL_W + LABEL_GAP
    patches = [(0x314818, struct.pack("<21i", *[0] * 21)),
               (0x314870, struct.pack("<84i", *sum(cells_tab, []))),
               (0x3149C0, struct.pack("<3i", lx, lx, lx))]
    return data, patches, SHOP_CODE


# Shop picture font (SHOP.CAT #7, drawn by FUN_0014cf98): characters are looked up in a 120-entry list
# ($314388, Shift-JIS); entries 0-95 = 20x24 cells (12 per row from y 44) advancing a fixed 20 px. English:
# Latin letters in those cells (strings written full-width, script/en/program.tsv {PF}) and the advance
# (addiu s2, s2, 0x14 at $14D204) replaced by a call to a routine adding the letter's own width.
PF_LETTERS = ("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789 -.!?()/&:,+")
PF_CELLS, PF_TOP, PF_SIZE, PF_BASE = 96, 44, 16, 18
PF_LIST = 0x314388
PF_ADVANCE = (0x14D204, 0x26520014)        # addiu s2, s2, 0x14
SHOPFONT_AT = 0x1B2840


def shopfont_letters():
    import progtext
    return [progtext.fullwidth(c) for c in PF_LETTERS]


def shopfont(data):
    """-> (SHOP.CAT bytes with Latin letters in #7, [(ram, bytes)] patches)."""
    from mipsasm import assemble
    offs = cat_offsets(data)
    t = TI(data, offs[7])
    im = t.image()
    font = ImageFont.truetype(SANS, PF_SIZE)
    im.paste(Image.new("RGBA", (240, 8 * 24), (0, 0, 0, 0)), (0, PF_TOP))
    widths = []
    for i in range(PF_CELLS):
        c = PF_LETTERS[i] if i < len(PF_LETTERS) else " "
        x, y = (i % 12) * 20, (i // 12) * 24 + PF_TOP
        if c != " ":
            m = Image.new("L", (20, 24), 0)
            ImageDraw.Draw(m).text((0, PF_BASE - font.getmetrics()[0]), c, font=font, fill=255)
            cell = Image.new("RGBA", (20, 24), (10, 10, 10, 255))
            cell.putalpha(m)
            im.paste(cell, (x, y))
        widths.append(min(20, int(round(font.getlength(c)))) if c != " " else 5)
    t.put(im)
    data = t.bytes()
    letters = shopfont_letters()
    old = open(game.local_path(game.BOOT), "rb").read()[PF_LIST - 0xFF000:PF_LIST - 0xFF000 + 240]
    tail = old[2 * len(letters) + 2 * (PF_CELLS - len(letters)):]          # entries 96-119 kept (kanji, digits)
    pad = "\u3000" * (PF_CELLS - len(letters))
    table = ("".join(letters) + pad).encode("cp932") + tail
    assert len(table) == 240, len(table)
    src = """
SHOPADV:
    lui v1, %hi(PFW)
    addu v1, v1, s3
    lbu v1, %lo(PFW)(v1)
    jr ra
    addu s2, s2, v1
    .align 4
PFW:
    .byte """ + ", ".join(str(w) for w in widths) + "\n"
    code, labels = assemble(src, origin=SHOPFONT_AT, ee=True)
    if SHOPFONT_AT + len(code) > 0x1B28C4:
        raise ValueError("shop font routine too big")
    jal, _ = assemble("jal SHOPADV\n", origin=PF_ADVANCE[0], ee=True, extern={"SHOPADV": labels["SHOPADV"]})
    return data, [(PF_LIST, table), (SHOPFONT_AT, code)], [(PF_ADVANCE[0], PF_ADVANCE[1], int.from_bytes(jal, "little"))]


def shop_cat():
    """SHOP.CAT with English place names (#0/#1) and Latin shop font (#7); program patches; code words."""
    data, patches, code = shopnames()
    data, p2, c2 = shopfont(data)
    return data, patches + p2, code + c2


def patch_program(prog):
    """Apply the table and code changes the pictures need (RAM = file offset + 0xFF000)."""
    import struct
    prog = bytearray(prog)
    _, patches, code = shop_cat()
    for ram, old, new in code:
        cur = struct.unpack_from("<I", prog, ram - 0xFF000)[0]
        if cur != old:
            raise ValueError("unexpected code at %X: %08X" % (ram, cur))
        struct.pack_into("<I", prog, ram - 0xFF000, new)
    for ram, b in patches:
        prog[ram - 0xFF000:ram - 0xFF000 + len(b)] = b
    return bytes(prog)


def all_pictures():
    out = pages()
    boxes(out)
    return out


def files():
    out = {path: t.bytes() for path, t in all_pictures().items()}
    out[SHOP_CAT] = shop_cat()[0]
    return out


def preview(outdir):
    os.makedirs(outdir, exist_ok=True)
    data = shop_cat()[0]
    for k in (0, 1, 7):
        im = TI(data, cat_offsets(data)[k]).image()
        bg = Image.new("RGBA", im.size, (40, 40, 40, 255))
        bg.alpha_composite(im)
        bg.convert("RGB").save(os.path.join(outdir, "SHOP.CAT_%d.png" % k))
    for path, t in all_pictures().items():
        im = t.image()
        bg = Image.new("RGBA", im.size, (40, 40, 40, 255))
        bg.alpha_composite(im)
        fn = os.path.join(outdir, path.replace("/", "_") + ".png")
        bg.convert("RGB").save(fn)
        print(fn)


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "preview":
        preview(sys.argv[2] if len(sys.argv) > 2 else os.path.join(game.ROOT, "work", "preview"))
    else:
        print(__doc__)
