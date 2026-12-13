#!/usr/bin/env python3
"""Sony sound-chip banks (.HD header + .BD samples, "SCEI" chunks stored reversed as "IECS"): every sample as
WAV. The HD's "Vagi" chunk lists the samples: u32 count-1, then u32 offsets (from the chunk start) to 8-byte
entries {u32 offset in BD, u16 rate, u16 flags}. Each sample runs to the next one's offset.
  python -X utf8 -I tools/sdbank.py BANK.HD OUTDIR       (BANK.BD next to it)"""
import os
import struct
import sys
import wave

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vag  # noqa: E402


def samples(hd):
    p = hd.find(b"IECSigaV")
    if p < 0:
        raise ValueError("no Vagi chunk")
    n = struct.unpack_from("<I", hd, p + 12)[0] + 1
    out = []
    for i in range(n):
        e = p + struct.unpack_from("<I", hd, p + 16 + 4 * i)[0]
        off, rate = struct.unpack_from("<IH", hd, e)
        out.append((off, rate))
    return out


def main(argv):
    if len(argv) != 2:
        print(__doc__)
        return 2
    hd = open(argv[0], "rb").read()
    bd = open(argv[0][:-2] + "BD", "rb").read()
    os.makedirs(argv[1], exist_ok=True)
    s = samples(hd)
    for i, (off, rate) in enumerate(s):
        end = s[i + 1][0] if i + 1 < len(s) else len(bd)
        pcm = vag.decode(bd[off:end])
        fn = os.path.join(argv[1], f"{i:03d}.wav")
        with wave.open(fn, "wb") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(rate)
            w.writeframes(pcm.tobytes())
        print(f"{fn}\t{rate} Hz\t{len(pcm) / rate:.2f} s")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
