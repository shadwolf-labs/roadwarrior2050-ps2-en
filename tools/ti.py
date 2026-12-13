#!/usr/bin/env python3
"""Tamsoft .TI pictures (Road Warrior 2050) and .CAT packs of them.

.TI layout (all little-endian), found from the files' sizes:
  0x00 u32 0x10 (id), u16 1, u16 1, u32 0x30 (header size), u32 0
  0x10 u32 ?, u32 ?, ...
  0x20 u16 ?, u16 width, u16 height, u16 type, u16 palette bytes (0x400 = 8-bit, 0x40 = 4-bit)
  0x30 palette (256 x RGBA, alpha 0x80 = opaque, PS2 style) then width*height 8-bit pixels
Formats other than 8-bit are reported, not guessed.

Usage:
  ti.py info FILE...
  ti.py png FILE OUT.png
  ti.py dir INDIR OUTDIR     every .TI (and every picture inside .CAT packs) -> PNG
"""
import os
import struct
import sys


def csm1(i):
    """PS2 CSM1 palette order: swap bits 3 and 4 of the index."""
    return (i & 0xE7) | ((i & 0x08) << 1) | ((i & 0x10) >> 1)


def parse(data, off=0):
    """Return dict(w, h, bpp, pal, pix, size) for the picture at off, or None."""
    if len(data) < off + 0x30:
        return None
    ident, a, b, hsize = struct.unpack_from("<IHHI", data, off)
    if ident != 0x10 or hsize != 0x30:
        return None
    w, h, f1, f2 = struct.unpack_from("<HHHH", data, off + 0x22)
    head = data[off:off + 0x30]
    pal_bytes = f2
    if pal_bytes == 0x400:
        bpp = 8
    elif pal_bytes == 0x40:
        bpp = 4
    else:
        bpp = None
    return dict(w=w, h=h, bpp=bpp, f1=f1, pal_bytes=pal_bytes, head=head, off=off)


def to_image(data, info, swizzle=True):
    from PIL import Image
    off = info["off"] + 0x30
    w, h, bpp = info["w"], info["h"], info["bpp"]
    if bpp == 8:
        pal = data[off:off + 0x400]
        cols = []
        for i in range(256):
            j = csm1(i) if swizzle else i
            r, g, bl, al = pal[j * 4:j * 4 + 4]
            cols.append((r, g, bl, min(255, al * 2)))
        pix = data[off + 0x400:off + 0x400 + w * h]
        im = Image.new("RGBA", (w, h))
        im.putdata([cols[p] for p in pix])
        return im
    if bpp == 4:
        pal = data[off:off + 0x40]
        cols = [(pal[i * 4], pal[i * 4 + 1], pal[i * 4 + 2], min(255, pal[i * 4 + 3] * 2)) for i in range(16)]
        raw = data[off + 0x40:off + 0x40 + w * h // 2]
        px = []
        for byte in raw:
            px.append(cols[byte & 15])
            px.append(cols[byte >> 4])
        im = Image.new("RGBA", (w, h))
        im.putdata(px[:w * h])
        return im
    return None


def cat_entries(data):
    """A .CAT pack: u32 offsets (relative to the pack start) ending with 0xFFFFFFFF."""
    offs = []
    for i in range(0, min(len(data), 0x4000), 4):
        v = struct.unpack_from("<I", data, i)[0]
        if v == 0xFFFFFFFF:
            break
        offs.append(v)
    else:
        return None
    if not offs or offs[0] != (len(offs) + 1) * 4 and offs[0] % 16:
        pass
    return offs


def main(argv):
    if not argv:
        print(__doc__)
        return 2
    cmd = argv[0]
    if cmd == "info":
        for fn in argv[1:]:
            d = open(fn, "rb").read()
            i = parse(d)
            print(fn, i and {k: v for k, v in i.items() if k != "head"}, i and i["head"][0x10:0x30].hex())
    elif cmd == "png":
        d = open(argv[1], "rb").read()
        i = parse(d)
        to_image(d, i).save(argv[2])
    elif cmd == "dir":
        src, dst = argv[1], argv[2]
        for root, _, files in os.walk(src):
            for fn in sorted(files):
                p = os.path.join(root, fn)
                rel = os.path.relpath(p, src).replace(os.sep, "_")
                d = open(p, "rb").read()
                up = fn.upper()
                if up.endswith(".TI"):
                    i = parse(d)
                    if i and i["bpp"]:
                        os.makedirs(dst, exist_ok=True)
                        to_image(d, i).save(os.path.join(dst, rel + ".png"))
                    else:
                        print("skip", rel, i and {k: v for k, v in i.items() if k != "head"})
                elif up.endswith(".CAT"):
                    offs = cat_entries(d)
                    if not offs:
                        continue
                    n = 0
                    for k, o in enumerate(offs):
                        i = parse(d, o)
                        if i and i["bpp"]:
                            os.makedirs(dst, exist_ok=True)
                            im = to_image(d, i)
                            if im:
                                im.save(os.path.join(dst, f"{rel}_{k:03d}.png"))
                                n += 1
                    if n:
                        print(rel, len(offs), "entries,", n, "pictures")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
