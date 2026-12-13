"""Which game this project is (Simple 2000 Series Vol. 112: The Tousou Highway 2 - Road Warrior 2050, Tamsoft /
D3 Publisher 2006, SLPS-20481, a CD): the one place that names the original disc."""
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BIN_NAME = "Simple 2000 Series Vol. 112 - The Tousou Highway 2 - Road Warrior 2050 (Japan).bin"
CUE_NAME = BIN_NAME[:-4] + ".cue"
ORIGINAL = os.path.join(ROOT, BIN_NAME)   # PCSX2 opens the .bin (not the .cue); Redump: CRC32 E5B50C99, 386,191,344 bytes
ORIGINAL_BIN = os.path.join(ROOT, BIN_NAME)
BOOT = "SLPS_204.81"
FONT = "DATA/SYS/F20_4.BIN"   # 4,224 glyphs of 20x20, 4-bit, Shift-JIS (JIS row) order


def local_path(name, root=ROOT):
    """The extracted copy of a disc file in work/disc ("SLPS_204.81", "DATA/SYS/F20_4.BIN" ...)."""
    return os.path.join(root, "work", "disc", *name.split("/"))
