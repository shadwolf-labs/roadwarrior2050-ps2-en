#!/usr/bin/env python3
"""The whole script as one workbook: script/RW2050_script.xlsx (not in git: holds game text).

Sheets:
  program   every program string (work/script_program.tsv + the fixed fields in script/en/program.tsv):
            address, room, where used, Japanese, English, notes
  pictures  text pictures (script/pictures/pages.json, boxes.json, shopnames.json): picture, line, English
  speech    voice clips and what covers them (on-screen text or a subtitle still to do)

  python -X utf8 tools/scriptxlsx.py"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import game  # noqa: E402
import progtext  # noqa: E402

OUT = os.path.join(game.ROOT, "script", "RW2050_script.xlsx")


def japanese_at(prog, addr):
    o = addr - progtext.BASE
    return prog[o:prog.find(b"\0", o)].decode("cp932", "replace").replace("\n", "|")


def program_rows():
    prog = open(game.local_path(game.BOOT), "rb").read()
    english, notes = {}, {}
    comment = ""
    with open(progtext.TSV, encoding="utf8") as f:
        for line in f:
            line = line.rstrip("\n")
            if line.startswith("#"):
                comment = line.lstrip("# ").strip()
                continue
            c = line.split("\t")
            if len(c) < 2 or not c[1]:
                continue
            key = c[0].split("/")[0].upper()
            english[key] = c[1]
            notes[key] = comment
    rows, seen = [], set()
    for line in open(os.path.join(game.ROOT, "work", "script_program.tsv"), encoding="utf8"):
        c = line.rstrip("\n").split("\t")
        if not c[0].isdigit():
            continue
        key = c[1].upper()
        seen.add(key)
        used = ",".join(x for x in (c[5], c[6]) if x)
        rows.append([key, int(c[4]), used, c[7], english.get(key, ""), notes.get(key, "")])
    for key, en in english.items():
        if key not in seen:
            rows.append([key, "", "(found later)", japanese_at(prog, int(key, 16)), en, notes.get(key, "")])
    rows.sort(key=lambda r: int(r[0], 16))
    return rows


def picture_rows():
    pdir = os.path.join(game.ROOT, "script", "pictures")
    rows = []
    pages = json.load(open(os.path.join(pdir, "pages.json"), encoding="utf8"))
    for path, p in pages.items():
        if path.startswith("_"):
            continue
        for k, line in enumerate(p["lines"]):
            rows.append([path, "line %d" % (k + 1), "" if line is None else line])
    boxes = json.load(open(os.path.join(pdir, "boxes.json"), encoding="utf8"))
    for path, p in boxes.items():
        if path.startswith("_"):
            continue
        for t in p.get("text", []) + p.get("words", []):
            rows.append([path, p.get("_what", ""), t["text"]])
    shop = json.load(open(os.path.join(pdir, "shopnames.json"), encoding="utf8"))
    for group in ("PA", "SA"):
        for name in shop[group]:
            rows.append(["DATA/EFFECT/SHOP.CAT", "shop header (%s)" % group, "%s %s" % (name, shop["label"][group])])
    return rows


COMSE_VOICES = {"COMSE_054": "subtitle: Take this! (hero, sound 0x14600)",
                "COMSE_064": "subtitle: Damn... Is this the end? (hero, sound 0x15000)",
                "COMSE_087": "スタート! 'Start!' (sound 0x13500): no subtitle (DECISIONS 16)"}


def speech_rows():
    rows = []
    import bosssubs
    boss_lines = {(b, c): en for b, c, en in bosssubs.load_lines()}
    path = os.path.join(game.ROOT, "work", "audio", "asr_summary.txt")
    if os.path.exists(path):
        for line in open(path, encoding="utf8", errors="replace"):
            name, _, text = line.partition(":")
            if name.startswith("COMSE") and name.strip() not in COMSE_VOICES:
                continue
            if name.startswith("wav_OP"):
                cover = "prologue pages M01-M05 (text on screen)"
            elif name.startswith(("wav_BE", "wav_GE")):
                cover = "ending pages B_END / G_END" if name.endswith("000") else "music"
            elif name.startswith("MUSEN"):
                cover = "radio text on screen"
            elif name.startswith("STAGE"):
                cover = "radio text on screen (place name)"
            elif name.startswith("COMSE"):
                cover = COMSE_VOICES[name.strip()]
            elif name.startswith("BOSS"):
                boss, sample = int(name[4:6]), int(name.strip()[7:10])
                en = boss_lines.get((boss, sample + 1))
                cover = "subtitle: " + en if en else "no words (laugh, grunt, scream): no subtitle"
            else:
                cover = ""
            rows.append([name.strip(), text.strip(), cover])
    return rows


def main():
    import openpyxl
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "program"
    ws.append(["ram", "room (bytes)", "used by", "Japanese", "English", "notes"])
    for r in program_rows():
        ws.append(r)
    ws2 = wb.create_sheet("pictures")
    ws2.append(["picture", "where", "English"])
    for r in picture_rows():
        ws2.append(r)
    ws3 = wb.create_sheet("speech")
    ws3.append(["clip", "Japanese (speech recognition)", "covered by"])
    for r in speech_rows():
        ws3.append(r)
    for sheet, widths in ((ws, (9, 8, 18, 60, 60, 40)), (ws2, (26, 50, 60)), (ws3, (16, 60, 40))):
        for col, w in zip("ABCDEF", widths):
            sheet.column_dimensions[col].width = w
    wb.save(OUT)
    print("wrote", OUT, "-", ws.max_row - 1, "program strings,", ws2.max_row - 1, "picture lines,",
          ws3.max_row - 1, "voice clips")


if __name__ == "__main__":
    main()
