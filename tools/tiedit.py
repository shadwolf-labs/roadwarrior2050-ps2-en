#!/usr/bin/env python3
"""Edit Tamsoft .TI pictures (format: tools/ti.py) in place: same size, same palette.

  t = TI(data)            # bytes of a .TI (or of one inside a .CAT, with off=)
  im = t.image()          # RGBA PIL image (alpha 0-255)
  t.put(rgba, box=None)   # quantize an RGBA image into the picture's own palette (nearest colour, alpha
                          # weighted) and write it at box's top-left (whole picture if None)
  t.bytes()               # the edited .TI

Pixel values are logical palette indices (8-bit palettes are stored in the PS2 CSM1 order; tools/ti.py's
image() already un-swizzles, and the pixel data uses the logical index)."""
import numpy as np
from PIL import Image

import ti


class TI:
    def __init__(self, data, off=0):
        self.data = bytearray(data)
        self.off = off
        info = ti.parse(self.data, off)
        if not info or not info["bpp"]:
            raise ValueError("not a supported .TI")
        self.w, self.h, self.bpp = info["w"], info["h"], info["bpp"]
        p = off + 0x30
        if self.bpp == 8:
            raw = self.data[p:p + 0x400]
            self.pal = np.array([[raw[ti.csm1(i) * 4 + k] for k in range(4)] for i in range(256)], dtype=np.int32)
            self.pix_off = p + 0x400
            self.pix = np.frombuffer(bytes(self.data[self.pix_off:self.pix_off + self.w * self.h]),
                                     dtype=np.uint8).reshape(self.h, self.w).copy()
        else:
            raw = self.data[p:p + 0x40]
            self.pal = np.array([[raw[i * 4 + k] for k in range(4)] for i in range(16)], dtype=np.int32)
            self.pix_off = p + 0x40
            b = np.frombuffer(bytes(self.data[self.pix_off:self.pix_off + self.w * self.h // 2]), dtype=np.uint8)
            self.pix = np.stack([b & 15, b >> 4], 1).reshape(self.h, self.w).copy()
        self.pal[:, 3] = np.minimum(255, self.pal[:, 3] * 2)

    def image(self):
        rgba = self.pal[self.pix].astype(np.uint8)
        return Image.fromarray(rgba, "RGBA")

    def quantize(self, rgba):
        """RGBA image -> logical indices (nearest palette colour; colours compared premultiplied by alpha)."""
        a = np.asarray(rgba.convert("RGBA")).astype(np.int32)
        flat = a.reshape(-1, 4)
        pm = np.concatenate([flat[:, :3] * flat[:, 3:4] // 255, flat[:, 3:4]], 1)
        pp = np.concatenate([self.pal[:, :3] * self.pal[:, 3:4] // 255, self.pal[:, 3:4]], 1)
        uniq, inv = np.unique(pm, axis=0, return_inverse=True)
        best = np.empty(len(uniq), dtype=np.uint8)
        for s in range(0, len(uniq), 4096):
            u = uniq[s:s + 4096]
            dist = ((u[:, None, :] - pp[None, :, :]) ** 2).sum(2)
            best[s:s + 4096] = dist.argmin(1)
        return best[inv.reshape(-1)].reshape(a.shape[0], a.shape[1])

    def put(self, rgba, box=None):
        x, y = (box[0], box[1]) if box else (0, 0)
        idx = self.quantize(rgba)[:self.h - y, :self.w - x]
        self.pix[y:y + idx.shape[0], x:x + idx.shape[1]] = idx

    def bytes(self):
        if self.bpp == 8:
            self.data[self.pix_off:self.pix_off + self.w * self.h] = self.pix.astype(np.uint8).tobytes()
        else:
            p = self.pix.astype(np.uint8).reshape(-1, 2)
            self.data[self.pix_off:self.pix_off + self.w * self.h // 2] = (p[:, 0] | (p[:, 1] << 4)).tobytes()
        return bytes(self.data)
