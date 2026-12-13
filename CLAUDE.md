# Road Warrior 2050 PS2 translation - project guide

English fan translation of the Japanese PS2 game *Simple 2000 Series Vol. 112: The Tousou Highway 2 - Road
Warrior 2050* (THE 逃走ハイウェイ2 ROAD WARRIOR 2050, Tamsoft / D3 Publisher 2006, SLPS-20481, a CD): a
post-apocalyptic driving/shooting game down the Tomei expressway from Nagoya to Tokyo. Translation only, not a
port: it stays a PS2 game, released as an xdelta patch. Done the way the earlier PS2 games were:
`D:\claude\Yamato PS2\` games 1-4 (the root model: font/text methods in games 1-3, pictures in game 4),
`D:\claude\Gatchaman PS2\` (also a CD .bin) and `D:\claude\Harlock PS2\` (newest PS2 tools); newest house rules
from `..\Cosmowarrior Zero\`. Read their CLAUDE.md, NOTES.md and docs/ for methods. **Never edit those folders**
(copy, don't edit). Different engine from all of them (Tamsoft): their PS2 tools carry over, their format tools don't.

## The user
- Not a programmer. Plain English, explain any jargon. Short reports; say clearly what you need from them.
- Decisions: the options, what each means for the game, and a recommendation with reasons.
- When they must do something: one step at a time, wait for them to confirm.
- Never claim something works without proof (screenshots, test runs, memory checks); say what is a guess.
- Ask before anything that can't be undone (deleting, pushing to GitHub, publishing), except: once a new test
  disc is confirmed good, delete the older test discs it replaces.

## Ground rules
- Never modify, move or rename the .bin/.cue. Work on copies; every test disc is a new file (reuse test_j.bin).
- Only translation-related changes. Must work on a real PS2 (burned CD and usual loaders): no emulator-only
  tricks; respect PS2 memory, timing and disc-reading limits.
- Wording: names and terms from docs/GLOSSARY.md; one name per thing everywhere; ask before settling an unclear
  one. Subtitle all speech, not songs; no theme-song title card. Don't move subtitles; black box behind ours if
  they overlap the game's own text.
- "Translation by shadwolf-labs" on the title screen. Reviews: at most two scenes per viewing, a group's pending
  fixes reviewed together, jumps/states for each scene, cutscenes first, feedback in REVIEW_LOG.md.
- PCSX2 automation stays invisible: hidden desktop "roadwarrior_capture", screenshots of the emulator window
  only, never take focus. Use only the private copy in captures\pcsx2 (PINE port 28131). Never touch
  D:\pcsx2-v2.0.2-windows-x64-Qt, the user's PCSX2 settings in Documents, or other projects' PCSX2 copies (one
  may be running: leave it alone).
- Whole script in script/RW2050_script.xlsx (Japanese, English, where it's used) - not in git (holds game text).
- Git: NOT used until the translation is finished (as the newest projects, user 2026-12-09); then init, commit
  and push as user shadwolf-labs, email 344594856+shadwolf-labs@users.noreply.github.com. Never commit game data
  or anything extracted from it (work/, captures/, out/, test discs, xlsx).
- Release: xdelta patch against the Redump .bin, public repo github.com/shadwolf-labs/roadwarrior2050-ps2-en,
  public name "Road Warrior 2050", README with title-screen screenshots, v1.0 - only when the user says the game is done.

## Every task
- At the end of every task, update docs/progress.md (finished, learned, didn't work, next step) without being asked.
- Working unattended: don't stop to ask. Take the option most consistent with docs/PLAN.md, the user's
  decisions (the earlier games' carry over unless they say otherwise) and docs/DECISIONS.md, log it in
  docs/DECISIONS.md with how to reverse it, note anything only the user can decide in docs/progress.md,
  and move on (work around a blocker or switch to another task rather than halting).

## Folder layout
- `NOTES.md` technical findings (formats, addresses). Read first. `docs/PLAN.md` milestones + open decisions;
  `docs/progress.md`; `docs/DECISIONS.md`; `docs/GLOSSARY.md`; `REVIEW_LOG.md`.
- `tools/` our tools (Python 3). `tools/game.py` names this game's disc. `tools/ti.py` pictures (.TI, .CAT),
  `tools/sdbank.py` sound banks (.HD/.BD), `tools/vag.py` streamed audio (.XAG). `tools/ps2/` game-independent
  PS2 tools, `tools/capture/` hidden desktop, `tools/re/` Ghidra scripts (still name Harlock: adapt before use),
  `tools/from_ps1/` PS1 tools kept for reference. `tools/run.py` scripted invisible PCSX2 runs;
  `tools/sjscan.py` Shift-JIS text.
- Not in git: `work/` (disc files, pictures, audio, scans), `captures/` (PCSX2 copy, screenshots, states),
  `out/` (Ghidra), test discs. Ghidra/Java: the Yamato game 1 copy (D:\claude\Yamato PS2\Game 1\devtools).
- Python: `python -X utf8 -I tools/X.py`; tools that need Pillow or numpy run without `-I`.
