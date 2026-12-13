#!/usr/bin/env python3
"""Open the test disc for the user's review, on the normal desktop, with a game controller and sound.

Uses the project's private PCSX2 copy (captures/pcsx2), never the user's own PCSX2. The automation settings
(keyboard only, muted, PINE) are saved to inis/PCSX2.ini.automation and put back by `stop`.

  python -X utf8 -I tools/review.py start [IMAGE]    (default test_j.bin)
  python -X utf8 -I tools/review.py stop             close the review window, restore the automation settings
"""
import os
import re
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "ps2"))
import pcsx2_setup  # noqa: E402

ROOT = os.path.dirname(HERE)
PCSX2 = os.path.join(ROOT, "captures", "pcsx2")
INI = os.path.join(PCSX2, "inis", "PCSX2.ini")
SAVED = INI + ".automation"
PIDFILE = os.path.join(PCSX2, "review.pid")

# PS2 pad -> SDL game controller (Xbox, DualShock 4/5, Switch Pro... all read through SDL's standard layout)
SDL = {"Up": "DPadUp", "Down": "DPadDown", "Left": "DPadLeft", "Right": "DPadRight",
       "Cross": "FaceSouth", "Circle": "FaceEast", "Square": "FaceWest", "Triangle": "FaceNorth",
       "Start": "Start", "Select": "Back", "L1": "LeftShoulder", "R1": "RightShoulder",
       "L2": "+LeftTrigger", "R2": "+RightTrigger", "L3": "LeftStick", "R3": "RightStick",
       "LUp": "-LeftY", "LDown": "+LeftY", "LLeft": "-LeftX", "LRight": "+LeftX",
       "RUp": "-RightY", "RDown": "+RightY", "RLeft": "-RightX", "RRight": "+RightX"}


def review_ini(text):
    text = text.replace("SDL = false", "SDL = true")
    text = text.replace("OutputMuted = true", "OutputMuted = false")
    text = text.replace("OsdShowMessages = false", "OsdShowMessages = true")
    pad = ["Type = DualShock2", "Deadzone = 0.25", "ButtonDeadzone = 0.2"]   # as in Yamato game 4 (user's pad)
    for button, key in pcsx2_setup.KEYS.items():
        pad.append("%s = Keyboard/%s" % (button, key) + (" & SDL-0/%s" % SDL[button] if button in SDL else ""))
    pad += ["LargeMotor = SDL-0/LargeMotor", "SmallMotor = SDL-0/SmallMotor"]
    return re.sub(r"\[Pad1\]\n(?:[^\[\n][^\n]*\n|\n)*", "[Pad1]\n" + "\n".join(pad) + "\n\n\n", text)


def start(image):
    if os.path.exists(PIDFILE):
        raise SystemExit("a review window is already open: run `review.py stop` first")
    if not os.path.exists(SAVED):
        shutil.copyfile(INI, SAVED)
    text = open(SAVED, encoding="utf-8").read().replace("\r\n", "\n")
    with open(INI, "w", encoding="utf-8", newline="\r\n") as f:
        f.write(review_ini(text))
    p = subprocess.Popen([os.path.join(PCSX2, "pcsx2-qt.exe"), "-fastboot", "--", os.path.abspath(image)],
                         cwd=PCSX2)
    open(PIDFILE, "w").write(str(p.pid))
    print("review window open (process %d): %s" % (p.pid, image))


def stop():
    if os.path.exists(PIDFILE):
        pid = int(open(PIDFILE).read())
        subprocess.run(["taskkill", "/PID", str(pid)], capture_output=True)
        subprocess.run(["powershell", "-NoProfile", "-Command",
                        "Wait-Process -Id %d -Timeout 15 -ErrorAction SilentlyContinue" % pid], capture_output=True)
        subprocess.run(["taskkill", "/F", "/PID", str(pid)], capture_output=True)
        os.remove(PIDFILE)
    if os.path.exists(SAVED):
        shutil.copyfile(SAVED, INI)
        os.remove(SAVED)
    print("review closed, automation settings restored")


if __name__ == "__main__":
    if len(sys.argv) >= 2 and sys.argv[1] == "start":
        start(sys.argv[2] if len(sys.argv) > 2 else os.path.join(ROOT, "test_j.bin"))
    elif len(sys.argv) >= 2 and sys.argv[1] == "stop":
        stop()
    else:
        print(__doc__)
