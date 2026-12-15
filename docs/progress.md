# Progress (Road Warrior 2050)


## 2026-12-14 - shop menu words missing (user report after v1.0)
**Finished**
- User: only 2 of the 5 shop categories had names. Cause in tools/progtext.py: moved strings were put into
  the spare bytes after shorter English lines, then those lines were written with their whole old space
  blanked, erasing the moved strings. 9 were blank: shop Buy Gear / Car Repair / Exit, heading Body Armor,
  map goals Ashigara / Fujikawa / Makinohara / Hamanako, radio "In combat!". Fixed (blank only up to the
  spare part); all 347 references + 88 moved strings checked intact; new test_j.bin built, boots, and the
  nine strings read back from the running game's memory (PINE).
- Wider check: the released v1.0 disc really has 52 blank lines (29 radio chatter, 4 radio news,
  Hamamatsu-Nishi IC, 3 stage goals, 5 shopkeeper lines + the 9 above); the fixed build has 0 (all 371
  checked in the finished program, after the picture/subtitle patches).

- Shop screenshot fixes: full-width letters (shop item names reaching dialogue via %s) now drawn
  proportionally by the text drawer + measurer (checked in game, captures/t40); shop "Yes" (365148)
  translated. The larger drawer took pool space, so tools/progtext.py now reuses a moved line's old spot when
  every reference to it was repointed and nothing points inside it. 372 strings checked intact.
- Font survey (user: "other areas with a different font?"): the main font F20_4 is read only by the three
  text rasterizers (all now ours); the shop picture font (FUN_0014cf98) is called only by the shop, and every
  list it draws holds {PF} lines (checked table by table); no other font file is loaded; picture text was
  all redrawn earlier. One more found: the **memory-card save title** (icon.sys, drawn by the PS2's own
  browser font) was plain ASCII "Road Warrior 2050"; now full-width, two lines "Road Warrior" / "2050"
  (line-break byte 0x16 -> 0x18 at 1AFFDC, progtext CODE). Checked: saved from the title menu to the
  project's card (formatted it), header read back, and the PS2 browser (BIOS boot) shows it (captures/t42).

**Learned**
- review.py start leaves the user's settings (sound, controller) in the private PCSX2 until `review.py stop`:
  run stop before any automated run.
- The private BIOS is European (German menus): Cross confirms in its browser.
- Check moved strings after the whole text pass, not only when placing them (an in-place write later in the
  same pass can erase them).

- **v1.1 released** (user: "go ahead and push v1.1"): Road.Warrior.2050.English.v1.1.xdelta (2.47 MB), patched
  image CRC32 E8C6BABC, MD5 2b8c1e0cb3efe2cde9d88a7882dfb53f, byte-identical to the checked test_j.bin;
  README version 1.1 + history; GitHub release v1.1 with the patch + README.txt.

**Next** (only if the user wants more): reports from Issues; boss fights / game-over lines still only forced.

## 2026-12-12 (night) - review 1 and release v1.0
**Finished**
- tools/review.py: opens the test disc for the user on the normal desktop (private PCSX2 copy) with a game
  controller (SDL bindings in the Yamato game 4 format "Keyboard/K & SDL-0/FaceSouth", deadzones) and sound;
  `stop` restores the automation settings (keyboard only, muted). Review 1: "It looks great", release as 1.0.
- tools/release.py (from Gatchaman's): Road.Warrior.2050.English.v1.0.xdelta, 2.47 MB; applied to the Redump
  .bin it gives the translated disc exactly (386,191,344 bytes, CRC32 8EA2B619, MD5
  352bef2a23c89e823f24051b5934cdcb); the release disc is byte-identical to the reviewed test_j.bin.
- README.md + screenshots/ (title, story, countdown, radio, pause menu, items, map); git initialised (main,
  user shadwolf-labs), same ignore list as Gatchaman (no disc, work, captures, out, xlsx, patch).
- Delta Patcher 3.1.6 (D:\Claude\Delta Patcher), driven on the hidden desktop, applied the patch to a copy of
  the Redump .bin: "Patch successfully applied!", result identical to the release disc (CRC32 8EA2B619, MD5
  352bef2a23c89e823f24051b5934cdcb). Learned: its "Notice" box is a child of the main window, which
  deltapatcher_test.ps1 does not look for (it waits out its timeout): read the copy's checksum instead.
- **Published** (user: "push"): github.com/shadwolf-labs/roadwarrior2050-ps2-en, branch main; release v1.0 with
  Road.Warrior.2050.English.v1.0.xdelta + README.txt, both downloaded back: identical. No personal paths or
  email in any commit (checked before the push).

**Next** (only if the user wants a 1.1): the hero-line and "Start!" triggers never seen in play (game over /
on-foot fights), Game Exit confirmation seen only measured; reports from Issues.

## 2026-12-12 - project set up, disc surveyed

**Finished**
- Read the earlier projects' guides (Yamato PS2 1-4, Gatchaman PS2, Harlock PS2, Cosmowarrior Zero and the other
  newest ones) and set this project up the same way: CLAUDE.md, NOTES.md, docs/ (PLAN, DECISIONS, GLOSSARY,
  progress), REVIEW_LOG.md; game-independent PS2 tools copied from Harlock.
- Disc: exact Redump match (SLPS-20481, CRC32 E5B50C99). All 330 files extracted to work/disc.
- Private PCSX2 copy (port 28131, hidden desktop "roadwarrior_capture"): the game boots invisibly to the title
  menu (captures/boot/sheet.png).
- Pictures: the .TI format worked out (tools/ti.py); all 1,900 pictures as PNG (work/png), sheets in work/sheets.
- Sound: .XAG streams are mono 44.1 kHz PS2 ADPCM (proved by speech recognition: OP001 = prologue narration);
  sound banks .HD/.BD extracted (tools/sdbank.py). Speech recognition survey started (Whisper medium, CPU).
- Text: the program holds plain Shift-JIS text (~385 lines, ~4,200 characters: radio chatter, news, shop,
  items, pause menu, memory card, objectives); a full 20x20 Japanese font file F20_4.BIN (with A-Z already in it).
- Ghidra project for the program (out/ghidra, Headhunter's Ghidra copy; $gp = $36A870). **Text drawing found**:
  each string is rasterized into a small picture from F20_4.BIN, every character 20 px wide, then drawn as one
  sprite (NOTES "Text drawing"). English plan: patch the rasterizers for proportional ASCII letters.

**Learned**
- Tamsoft engine: simple formats (uncompressed pictures, plain text). The story's prologue and endings are text
  pictures, and the prologue is also narrated.

**Didn't work**
- PCSX2 does not open the .cue (opens the .bin). Whisper on the graphics card: CUBLAS_STATUS_NOT_SUPPORTED.

- Script dumped: script/RW2050_script.xlsx (328 strings, 5,621 characters, where each is used).

**Next**
- Proportional English letters in the text rasterizers + first English line on screen (test disc builder).
- Read the speech survey: which voices have no text on screen (radio MUSEN, bosses, endings).
- Sweep the 1,740 scenery textures for road signs with Japanese.

**User decisions (2026-12-12)**: all five recommendations accepted (docs/PLAN.md 2-6); the English logo must
keep "Road Warrior 2050" visible.

## 2026-12-12 (later, unattended) - English text in the game, pictures

**Finished** (all checked in the game: captures/t2, t5-t8)
- English text drawn proportionally by the game's own routine (tools/textpatch.py, tools/enfont.py); the whole
  program script in English (script/en/program.tsv, tools/progtext.py moves longer lines and repoints them).
- tools/build.py builds test_j.bin from the original (read only): program + font + pictures.
- Pictures (tools/pictures.py + script/pictures/*.json): prologue pages M01-M05, both endings (B_END bad,
  G_END good), countdown M06 and "too late" M07 (cut into pieces by the game: drawn as the screen shows them),
  stage lines START_01-06, the "November 30 / On Sale / Stay Tuned!" ad, the WARNING screen, the title logo
  ("THE ESCAPE HIGHWAY 2", "SIMPLE 2000 SERIES", credit line), title menu words (New Game, Continue, Time Attack
  Mode, Options, Save, Load, Handling, Game Level, With Save Data / Start Over / Continue), shop header place
  names (Kohoku Parking Area ... Kamigo Service Area).
- In the game: WARNING, title, menu, the whole prologue and the countdown are English (captures/t8/sheet.png).
- Memory card slot lines ("MEMORY CARD slot 1/2", multitap 1-A..1-D) added (they were missing from the dump).
- Speech survey finished (NOTES): prologue/ending narration = the text pages; radio = on-screen text; boss
  taunts (BOSS01-03) have no text: they need subtitles.

**Learned**
- Picture text is often cut into pieces and rearranged by the code (FUN_001485a8 = screen x, y, depth, w, h,
  texture u, v): look for the draw calls before redrawing a picture.

**Didn't work**
- Kanji-cell shop names: English needs ~45 of the 35 cells even squeezed (so the code was changed, DECISIONS 10).

- Later the same day: strings the dump had missed (found by a short-string scan) - rest-stop names for the
  radio ("Kohoku PA"...), the radio joiner (跡で -> "Tokyo IC: Found him!", checked in the game), section goals
  for "%s: %.1f km to go", "In combat!", item prompt "Yes", the read-error dots; tools/progtext.py takes
  ADDR/SIZE fields and moves them (repointing pointers) when too long.
- Shop picture font: Latin letters in SHOP.CAT #7 with their own widths (one instruction at $14D204 now calls
  a 5-instruction routine at $1B2840); all item names / menu words in English ({PF} lines). Simulated, not yet
  seen in the game (the game still runs normally with it: captures/t13).
- Scenery signs swept (all 1,756 FIELD pictures): already bilingual, left as they are (DECISIONS 12).
- tools/scriptxlsx.py: the whole script (program strings with English, picture text, voice clips) in
  script/RW2050_script.xlsx. Every program string has English now.
- tools/drive.py: scripted play (to_stage: power-on -> stage 1 in ~90 s; hold Cross drives).

- Pause menu checked in the game (captures/t16-t18): "Back to the game.", "Check or change your weapon.",
  "Refills your gauge.", "Check where you are.", item screen "Small gauge refill.", weapon screen
  "Beretta / Attack: 120", map "Ebina: 27.4 km to go" - all English and inside the box. Three descriptions were
  too long for the box (about 355 font pixels at this size) and were shortened. Game Exit's two lines
  (282/276 px) measured only, not yet seen.
- All 38 STAGE02-07 voice clips transcribed (work/audio/asr_stage): every one is a place name for the radio.

**Learned**
- Pause-menu description box: about 355 font pixels per line (text drawn at 1.5x from x 48).
- Strings right after binary data are missed by the dump (the "Attack:" lines, "Back to the game"): a scan
  for Japanese after non-text bytes found them.
- Save states only load for the same build (PCSX2 keys them to the program checksum): make them after a build.
- The STAGE sound banks are the radio speaker saying the place ("at the Tokyo IC ruins") before the radio line:
  covered by the radio text. Only the boss taunts lack text.
- Writing the progress counter ($2F3766) through PINE throws the car off the road: no shortcut to the shop.

- Boss taunt subtitles (tools/bosssubs.py, script/en/bosssubs.tsv; NOTES "Voices and boss subtitles"):
  each boss's voice calls go through a small routine that sets the English line; the radio's per-frame
  draw then shows it on a dark band at the bottom. Checked in the game: lines forced through memory show
  centred and vanish on time (captures/t21); a test build routing the radio voice through the routine
  showed its line (captures/t22), so the whole chain works. 9 lines (large-model transcripts in work/audio/asr_boss; BOSS03 clip 8 is a yell, not ほら: no line). The bosses themselves not yet reached.
- Save screen (memory card slots) and Options (English in the original) checked in the game (t24, t25).

- Completeness audit (2026-12-12): every picture file on the disc now opened (the 15 never opened are 3D
  shapes/motions with no pictures; CHA_06/07.TI read by hand: no writing; model textures incl. ITEMTI all
  English already; no pictures inside the program or font file; nothing compressed found). Audio: radio
  22 clips = 22 on-screen lines; STAGE banks = place names (radio text); boss lines subtitled. Still open:
  gameplay music BGM006-025 has no speech (speech recognition + the user's ear for BGM008).
- Hero voice lines (COMSE_054 "Take this!", COMSE_064 "Damn... Is this the end?") now subtitled through a
  hook on the sound routine itself (DECISIONS 16, NOTES). Checked: a test build mapping the radio beep to a
  test line showed it in play (captures/t30); the real build shows both lines when forced (captures/t31).
  Their real triggers were not reached (not in 4 minutes of play; likely game over / on-foot fights).

**Next**
- See the shop and a boss fight in the game (needs a stage played to its end: tools/drive.py's driving is
  too poor; may need the user's save or play).
- Stage-start lines START_01-06: not seen yet in play.
- See Game Exit's confirmation and a shop in the game.
