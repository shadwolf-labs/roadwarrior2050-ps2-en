#!/usr/bin/env python3
"""Drive the game in the private, invisible PCSX2 with checks (taps get missed now and then: press again until
the screen changes). Used by tools/routes.py; also a library:

  with Session(image) as s:
      s.wait(40); s.advance("Start"); s.shot(path); s.save(1)"""
import os
import sys
import time

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "ps2"))
import game  # noqa: E402
import pcsx2_ctl  # noqa: E402


class Session:
    def __init__(self, image=None, outdir=None):
        self.image = image or os.path.join(game.ROOT, "test_j.bin")
        self.outdir = outdir or os.path.join(game.ROOT, "captures", "drive")
        os.makedirs(self.outdir, exist_ok=True)
        self.n = 0

    def __enter__(self):
        self.p = pcsx2_ctl.Pcsx2(self.image)
        self.p.wait_ready()
        return self

    def __exit__(self, *a):
        self.p.stop()

    def wait(self, s):
        time.sleep(s)

    def grab(self):
        tmp = os.path.join(self.outdir, "_tmp.png")
        self.p.shot(tmp)
        return np.asarray(Image.open(tmp).convert("L"), dtype=np.int16)

    def shot(self, name):
        path = os.path.join(self.outdir, name + ".png")
        self.p.shot(path)
        return path

    def tap(self, *buttons, hold=0.3):
        self.p.press(*buttons, hold=hold, after=0.2)

    def advance(self, button="Circle", tries=6, settle=1.5, thresh=4.0):
        """Press until the picture changes clearly; True if it did."""
        before = self.grab()
        for _ in range(tries):
            self.tap(button)
            time.sleep(settle)
            now = self.grab()
            if now.shape == before.shape and np.abs(now - before).mean() > thresh:
                return True
        return False

    def save(self, slot):
        self.p.save_state(slot)

    def load(self, slot):
        self.p.load_state(slot)


def new_game(s, level_presses=0):
    """From power-on to the first story page (EASY, NORMAL handling)."""
    s.wait(40)
    s.advance("Start")          # title menu
    s.advance("Circle")         # New Game -> Game Level
    s.advance("Circle")         # -> Handling
    s.advance("Circle")         # -> story


def to_stage(s, taps=45):
    """Power-on -> first stage (taps Circle through the story pages, countdown and loading; ~90 s).
    Save states only load for the same build (PCSX2 keys them to the program's checksum): rerun after a rebuild."""
    new_game(s)
    for _ in range(taps):
        s.tap("Circle")
        s.wait(1.5)
