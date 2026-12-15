# Decisions taken while working unattended (Road Warrior 2050)

The earlier games' decisions (Yamato PS2 games 1-4, Gatchaman PS2, Harlock PS2, and the newest house rules of
Cosmowarrior Zero) carry over unless listed here. Each says how to reverse it.

1. (2026-12-12) **PCSX2 copy on PINE port 28131, hidden desktop "roadwarrior_capture"**, program files and
   SCPH-70004 BIOS copied from Harlock's copy (no saves, states, memory cards or settings). First set to 28132,
   but the Gunbuster PS2 project uses 28132 and reserved 28131 for this game (runs clashed while both were up). Reverse: PORT in tools/ps2/pcsx2_setup.py, NAME in
   tools/capture/hidden_desktop.py, rerun pcsx2_setup.py.
2. (2026-12-12) **Only the game-independent tools copied** from Harlock PS2 (tools/ps2, capture, re, from_ps1,
   run.py, sjscan, vag, vagbank, vcdiff, movie_audio, contact, sfdframes). Reverse: copy more.
3. (2026-12-12) **Redump match checked against the libretro copy** of the Redump database (as the Yamato games).
4. (2026-12-12) **Git not started** (newest projects' rule, user 2026-12-09: git only when the translation is
   finished). Reverse: git init.
5. (2026-12-12) **Speech recognition on the processor** (medium model for the first survey): the graphics card
   gave CUBLAS_STATUS_NOT_SUPPORTED (perhaps busy with another project). Reverse: rerun on the GPU later with
   large-v2/v3 for the real transcripts.
6. (2026-12-12) **English letters drawn by the game's own text routine, proportional**: FUN_001b1f38 replaced
   (tools/textpatch.py) so ASCII bytes draw from F20_4.BIN cells 479-573 (the Greek/Cyrillic rows, unused by the
   script) with their own widths; letters made from DejaVu Sans Bold 17 px (tools/enfont.py). Reverse: drop
   textpatch from tools/build.py and write full-width English instead.
7. (2026-12-12) **Memory card wording**: "memory card (PS2)" / "MEMORY CARD slot 1" in plain letters instead of
   the 18-cell MEMORY CARD logo (0x8760-0x8771, a Japanese-font picture). Reverse: {MC} in script/en/program.tsv.
8. (2026-12-12) **Story pages in a serif** (Libre Baskerville Bold, SIL Open Font License, tools/fonts) with the
   original's soft dark glow, one English line per Japanese line (the game reveals them line by line with the
   narration). Title words, warning, ad: DejaVu Sans Bold. Reverse: script/pictures/*.json, tools/pictures.py.
9. (2026-12-12) **M_01 / M_05 left Japanese**: pictures from the first game, never loaded by this one (not in the
   program's file list). Reverse: add them back to script/pictures/pages.json / boxes.json.
10. (2026-12-12) **Shop header place names: the cell loop changed** (FUN_0014cc70, 5 instruction constants): the
   original builds names from 36x34 kanji cells (7 per row); English names need more room than the 35 cells, so
   the cells are now 126x17 (2 per row) holding one whole name each, right-aligned before "Parking Area" /
   "Service Area" (16 px). Romaji names from the real Tomei rest stops (GLOSSARY). Reverse: SHOP_CODE and
   shopnames() in tools/pictures.py.
11. (2026-12-12) **Title: "THE ESCAPE HIGHWAY 2"** in a condensed serif like the original "THE"; "SIMPLE 2000
   SERIES Vol.112"; credit "Translation by shadwolf-labs" small above the copyright line. Reverse:
   script/pictures/boxes.json DATA/SYS/TITLEA.TI.
12. (2026-12-12) **Scenery signs left as they are**: every sign texture with Japanese (rest stops, Nagoya toll
   gate) already carries romaji under the kanji, like the real Tomei signs (sweep of all 1,756 FIELD pictures,
   work/sheets/field). Reverse: redraw them with tools/pictures.py.
13. (2026-12-12) **Item prompt**: the description and "Use it?" share a line in the game (the Japanese padded
   with 10 blank characters for the description); English descriptions shortened ("Small/Medium/Full gauge
   refill.") and "Use it?" placed after 37 spaces, clear of the longest. Reverse: script/en/program.tsv 31C348-31C3A0.
14. (2026-12-12) **Pause menu wording shortened to fit the box**: "Check or change your weapon.", "Quit and
   return to the title." / "Progress will not be saved."; 攻撃力 = "Attack" ("Attack: 120"). Reverse:
   script/en/program.tsv 31C188, 31C1E8, 31C210, 31C3D8-31C590.
15. (2026-12-12) **Boss taunts subtitled at the bottom of the screen**: only lines with words (laughs, grunts,
   screams get none), warm white on a dark band between the item box and the speedometer, 2.5 s, drawn with
   the game's own text routine. Lines in script/en/bosssubs.tsv. Reverse: drop bosssubs.patch_program from
   tools/build.py.
16. (2026-12-12) **Hero voice lines subtitled; "Start!" not**: COMSE_054 食らえ! "Take this!" and COMSE_064
   くっ、くそ、ここまでか… "Damn... Is this the end?" get the same bottom subtitle as the bosses, caught at the
   entry of the sound routine (their sound numbers are not fixed in the code, so every path is covered).
   COMSE_087 スタート! is the English word "Start!" (and possibly misheard): no subtitle. If a hero line plays
   outside a stage (e.g. on a game-over screen) it will not show, since the draw rides on the stage's radio draw.
   Reverse: delete the hero rows in script/en/bosssubs.tsv.
17. (2026-12-14) **Full-width letters drawn as proportional English** by the text drawer (the shop's item names
   are full-width for its picture font and reach the shopkeeper's lines through %s). Applies everywhere: no
   Japanese text needs full-width Latin. Reverse: drop FW/MPAIR from tools/textpatch.py.
18. (2026-12-14) **Old spots of moved lines reused** for other moved lines (only when all references were
   repointed and nothing points inside). An unused-looking 8 KB function at 1C80A0 was not used (bad code
   inside, branched into). Reverse: remove the reuse block in tools/progtext.py apply().
19. (2026-12-14) **Memory-card save title "Road Warrior" / "2050"** in full-width letters on two lines (the PS2
   browser needs Shift-JIS; 16 characters on one line would be very wide). Reverse: script/en/program.tsv
   31CAE0 and CODE in tools/progtext.py.
