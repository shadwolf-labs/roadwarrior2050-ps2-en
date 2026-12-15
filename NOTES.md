# Technical notes - Road Warrior 2050 (SLPS-20481)

Simple 2000 Series Vol. 112 *THE 逃走ハイウェイ2 ROAD WARRIOR 2050*, Tamsoft / D3 Publisher 2006. Tamsoft's own
engine: nothing of the Yamato / Gatchaman / Harlock formats applies; their PS2 tools (tools/ps2, capture,
run.py) and methods do. Everything here checked on the disc or in PCSX2 unless marked "guess".

## Disc (checked 2026-12-12)
- `Simple 2000 Series Vol. 112 - The Tousou Highway 2 - Road Warrior 2050 (Japan).bin/.cue`: a CD, one MODE2/2352
  data track, 386,191,344 bytes. Exact match with Redump (libretro copy of the database): CRC32 E5B50C99, MD5
  7d543116f0252371d92c1739dc13bee2, SHA-1 640804DD5779F93F1BDAF86263DAD34A271527A6. The patch is made against it.
- SYSTEM.CNF: BOOT2 = cdrom0:\SLPS_204.81;1, VER 1.02, NTSC. 330 files, all extracted to work/disc
  (tools/ps2/disc_extract.py). PCSX2 opens the .bin (it refuses the .cue).
- Folders: DATA/SYS (title, font, warning, logos), DATA/EFFECT (story/menu/result pictures), DATA/FIELD
  (R000-R107 road sections + scenery pictures), DATA/MODELS (cars, characters, items), DATA/SND (sound),
  DATA/MODULES (IOP modules), DATA/D3LOGO.PSS and DATA/SYS/D3LOGO.PSS (logo movie, identical size).
- Boot (captures/boot, 2026-12-12): D3 logo movie, Tamsoft logo, "Now Loading...", WARNING notice (picture
  FICTION.TI), title screen with menu はじめから / つづきから / セーブ / ロード.

## Program (SLPS_204.81)
- ELF, one segment: file offset 0x1000 -> $100000, 0x265DC4 bytes in the file, 0x2EE32C in memory; entry $100008.
  RAM address = file offset + $FF000.
- **Plain Shift-JIS text in the program** (work/sjis_slps_good.txt, tools/sjscan.py then kana filter): about
  385 lines / 4,200 characters between file 0x130D48 and 0x21F2xx:
  - 0x130D48-0x1313xx: enemy gang and police radio chatter (逃げられたぞ, 小検問を突破された！, 車種はセダン！ ...),
    radio news (現在、東名高速道路で自動車強奪事件が...), "暴走集団ネットワーク" / "ラジオ放送" (channel names).
  - 0x131640-0x1319xx: Tomei expressway interchange names (東京インター ... 名古屋インター).
  - 0x17F380: car breakdown messages (ブレーキが効かない！！ ...).
  - 0x212E0F-0x212ED0: stage objectives (断崖を越えて行け！, 炎の破壊王を倒せ！ ...).
  - 0x2130E0-0x213280, 0x213C68..: debug menu leftovers (ステージ, 人アクション：○, サウンド試聴 ...) - a debug menu
    exists somewhere (useful for jumps; to find).
  - 0x2145E8 デモプレイ中, スタートボタンを押してください; 0x215388 a katakana+kanji character list (the order of
    the small font picture EFFECT/SHOP.CAT #7).
  - 0x215A60-0x216A00: shop dialogue, item names and descriptions (the shopkeeper's ぜぇ speech).
  - 0x217330: save warning; 0x21D136-0x21D678: pause menu help, item use, weapon names, "%sまであと%.1fｋｍ".
  - 0x21DAE0-0x21F273: memory card messages (many copies of each, with gaps where "メモリーカード(PS2)" etc. are
    inserted); 0x265DE0 セーブ / ロード.
- **$gp = $36A870** (start-up code: a0 = lui $37 + addiu -$5790, `daddu gp, a0, zero` at $100170).
  Ghidra project out/ghidra/roadwarrior.gpr (tools/re/ghidra_analyze.bat, Headhunter's Ghidra copy), text export
  out/ghidra/export (decomp.c, functions.tsv 3,222 functions, strings.tsv).
- File names: a table of 16-byte records with "cdrom0:/data/..." names (e.g. $2202C0 guns.cat, pointer to
  f20_4.bin at $220340); loaded by index (no direct code reference to a name).
- Shop menu ($14Dxxx, the function before FUN_0014dd08): pointer lists $314A80.. / $314AE0.. (each list of 2-3
  line pointers, 0-ended) -> sprintf(buf, $365128, line) -> draw FUN_001b3448(font, font, buf, x 0x2C, y).

## Text drawing (2026-12-12, from the decompile)
- FUN_001b3448 -> FUN_001b3078(scale x, scale y, text, x, y, r, g, b): sets a 16-step alpha ramp (palette
  $2FE5F4), rasterizes the whole string into a 4-bit canvas (FUN_001b1f38(text, canvas $365AF8, rect)), then
  draws the canvas as one textured sprite (GS packets via FUN_001d7940 / FUN_001d85e0). FUN_001b4488 is the same
  with an outline/shadow pass (FUN_001b2518 rasterizer).
- Rasterizers FUN_001b1f38, FUN_001b2518 (and ~3 more copies near $1B2xxx: glyph copies at decomp lines
  110435-110602): **every character advances 20 px**. A Shift-JIS pair 0x8140-0x9FFF/E0xx -> glyph =
  (hi row) * 0xC0 + lo, read from the font in RAM at *$365AFC (F20_4.BIN, 200 bytes a glyph, 10 bytes a row,
  copied straight into the canvas). Single bytes: 0x0A = new line (+20 px), 0x20 (and any other single byte) =
  a blank 20-px cell. Canvas width in *$2FE5E0. The rect gets the text's width and height back
  (param_3[2], [3]) for the sprite size.
- **English plan**: patch the rasterizers so bytes 0x21-0x7E draw proportional letters (our own glyphs, appended
  to F20_4.BIN or put in unused cells) with their own advance, space ~6 px; Japanese keeps working. Then the
  text is plain ASCII in the program's string slots (or appended strings with repointed pointers).
  76 call sites of the draw routines.

## Fonts
- **DATA/SYS/F20_4.BIN**: 844,800 bytes = 4,224 glyphs of 20x20 px, 4 bits a pixel (200 bytes each, low nibble =
  left pixel), in Shift-JIS/JIS row order: symbols, full-width digits, A-Z, a-z, hiragana, katakana, Greek,
  Cyrillic, box lines, then kanji (work/sheets/f20_all.png). This is what draws the program's text (guess until
  the drawing routine is found). English: either the full-width letters already there (wide) or a proportional
  hook as in the Yamato games (to decide after finding the drawing code).
- DATA/SYS/T_FONT.TI, T_FONT1.TI: 256x256 pictures of whole menu words (はじめから, つづきから, タイムアタックモード,
  オプション, セーブ, ロード, ハンドリング, ゲームレベル, セーブデータで ...) next to English ones (HARD, EASY, QUICK...).
- EFFECT/SHOP.CAT #7: small picture font: digits, G, 装備品購入車修理終了防弾 and katakana (matches the list at
  program 0x215388): shop/HUD labels.

## Pictures (.TI) - tools/ti.py
- Header 0x30 bytes: u32 0x10, u16 1, u16 1, u32 0x30, ...; at 0x22 u16 width, 0x24 height, 0x26 type,
  0x28 palette bytes (0x400 = 8-bit, 256 colours; 0x40 = 4-bit, 16 colours). Then palette (RGBA, alpha 0x80 =
  opaque; 8-bit palettes in the PS2 CSM1 order) and pixels, uncompressed. Sizes: 640x448 (287,792 bytes),
  256x256 (66,608). CHA_06.TI / CHA_07.TI have another header (not text).
- .CAT pack: u32 offsets from the pack start, ended by 0xFFFFFFFF, then the pieces (pictures or models).
- tools/ti.py dir work/disc/DATA work/png -> 1,900 PNGs; sheets in work/sheets (sys, effect_ti, cats).
- **Japanese in pictures** (first pass):
  - SYS: TITLEA (logo THE 逃走ハイウェイ2, "SIMPLE2000シリーズ"), FICTION (warning text), T_FONT / T_FONT1 (menu words).
  - EFFECT: M01-M05 (prologue text pages, narrated by OP001-...), M06/M07 and 05 (countdown "余命尽きるまで
    であと 残り 時間 分 秒！", "裁判の時間まであと..."), END / ED (ending texts), START_01-06 (stage-start lines
    「一刻も早く東京へ！」 ...), GOKITAI (a "coming 30 November - look forward to it!" ad screen), 01 (a story
    page), SHOP.CAT #0/#1 (map labels パーキングエリア / サービスエリア + one kanji per place).
  - Already English: STAGE CLEAR, CONTINUE?, results, rank, place-name bars (TOKYO, EBINA ...), options words,
    GAME OVER, GO!, staff roll (STAFFTI.CAT, romaji).
  - Not yet checked: road scenery (FIELD R000-R107, ROAD_TI: possible road signs), model textures.

## Sound
- **.XAG** (DATA/SND/OP, BE, GE, BGM): headerless PS2 ADPCM, **mono, 44,100 Hz** (checked: OP001 decoded at
  44.1 kHz is a clear Japanese narration matching picture M01; 22.05 kHz gives slowed nonsense).
  tools/vag.py IN OUT.wav 44100 -> work/audio/wav. OP000 (294 s), OP001-OP013 (6-14 s: prologue narration),
  BE000/BE001A (bad ending), GE000/GE001 (good ending, 282 s), BGM006-025 (music), JIN001-003 (jingles).
- **.HD/.BD** sound banks (Sony "SCEI" chunks stored reversed, "IECS..."): the Vagi chunk lists samples
  (BD offset, rate). tools/sdbank.py -> work/audio/bank/NAME/NNN.wav. MUSEN (無線 = radio: 22 samples,
  18 kHz), BOSS01-03, STAGE01-07, COMSE (102 common sounds). .TQ = sequence data (guess).
- Script dump: tools/scriptdump.py -> work/script_program.tsv + script/RW2050_script.xlsx: 328 strings, 5,621
  characters; 318 with their pointer-table or lui/addiu user found. Memory-card messages are whole multi-line
  strings that begin with codes 0x8760-0x8771: font cells holding the "MEMORY CARD (PS2)" logo (18 cells; to be
  redrawn as English in the font). Breakdown lines ($27E380..) and two shop lines ($314C38, $315A00) have no
  direct reference found (table index / loaded by the shop code itself). 特効薬を守りぬけ！ at $311E0C is cut by
  the scan (starts mid-string).
- **Speech survey done** (work/audio/asr_summary.txt): OP001-013 = prologue narration (= pages M01-M05);
  BE000 / GE000 = ending narration (= pages B_END / G_END); OP000, BE001A, GE001, BGM, JIN = music (Whisper
  hallucinates filler). MUSEN 000-021 = the gang radio lines, same words as the on-screen text ($22FD48..).
  STAGE banks = navigation voice ("Tokyo IC ahead", "Ebina SA ahead" ...; check whether the HUD shows it).
  BOSS01-03 = taunts and screams: need subtitles.
- (old) BE/GE ending tracks: Boss banks: short taunts (焼け焦げろ！ 燃えろ！ 覚えてろ！)
  plus shouts -> need subtitles (like Cosmowarrior Zero's battle voices).
- Speech recognition (Whisper medium, CPU: the graphics card gave CUBLAS_STATUS_NOT_SUPPORTED):
  work/audio/asr_medium/*.txt.

## Fonts used for text (survey 2026-12-14)
- F20_4.BIN: read only by FUN_001b1f38 / FUN_001b2518 / FUN_001b2708 (all now RAST, tools/textpatch.py; RAST
  also draws full-width ASCII pairs as proportional letters, and FUN_001b1cd8 measures them the same way).
- SHOP.CAT #7 picture font: FUN_0014cf98, called only from the shop (menu list $314A80, gear/part name lists);
  strings must be full-width ({PF}).
- PS2 browser: the save title (icon.sys +0xC0) is copied from $31CAE0 by FUN_001b0068 (break offset = a2,
  li at $1AFFDC); must be full-width Shift-JIS.
- Everything else with words is a picture (.TI), redrawn with tools/pictures.py.

## Voices and boss subtitles (2026-12-12)
- Play a sound: FUN_00103548(code), code = bank << 16 | clip << 8 (| program). Banks: 1 = COMSE effects,
  2 = MUSEN radio, 3 = the stage's or boss's voice bank. TSNDDRVC.IRX holds the bank file names (comse, musen,
  stage01-07, boss01-03); the game asks for them by number. In a bank, clip k plays sample k-1 (the .HD program
  maps notes 48, 50, 52, 53... to samples 0, 1, 2, 3...; tools/sdprog.py prints it). Radio voice list entries
  >= 100 are bank-3 clips (entry - 100).
- FUN_001b3078 (text) really takes f12/f13 = x/y scale (floats), a0 text, a1 x, a2 y, a3/t0/t1 = r/g/b (Ghidra
  shows the scales as int args). FUN_00104a08(x1, y1, x2, y2, depth, ABGR) = flat box (the radio's dark band,
  after FUN_001d0880(0x2fc830, 2)).
- Bosses: three classes, made in FUN_0019bdf8: FUN_00183ba8 (boss 1, voices 0x187554-0x188544), FUN_00188988
  (boss 2, 0x18d840-0x190c20), FUN_00191098 (boss 3, 0x192508-0x198570; one vtable $31B590 for its states).
- Boss subtitles (tools/bosssubs.py, block 0x1B22C0-0x1B2518): every `jal 0x103548` in those ranges -> SUBVn
  (sets line + 150-frame timer if the clip is in script/en/bosssubs.tsv, then `j 0x103548`); the radio draw tail
  jump at 0x1ACE50 -> SUBDRAW (radio, then band 136-446 x 388-418 and the centred line at y 392, scale 1.2).
  Timer u16 at 0x1B23D0, line byte at 0x1B23D2 (PINE: write32(0x1B23D0, frames | line << 16) shows a line).
- Hero voice subtitles: FUN_001df398's first instruction (0x1DF398, lui t7,0x3e) is now `j HERO`; HERO (0x21EE10,
  in the 0x70 bytes of zero padding between .vutext and .data) compares a0 with HTAB (sound number, line) and
  sets the line, then redoes lui t7 and jumps to 0x1DF3A0. Its text sits in the .rodata/.gcc_except padding
  (0x362610-0x362680). The line table SPTR is now full 32-bit addresses. Effect bank (COMSE) sound numbers =
  .TQ entry: entry k sets program k; COMSE_054 = program 70 = 0x14600, COMSE_064 = program 80 = 0x15000.
- Sound logger used for tests (scratch only, not in the build): the same entry hook writing a0 into a ring
  buffer; read with PINE. In 4 minutes of driving/fighting neither hero line played. gs+0x10/+0x14 (frames,
  216000 an hour) is the time of day (lighting), not the time limit.
