# Road Warrior 2050 (PlayStation 2) — English Translation

An English fan translation of *Road Warrior 2050* (original title *Simple 2000 Series Vol. 112: The Tousou
Highway 2 – Road Warrior 2050*, SIMPLE2000シリーズ Vol.112 THE 逃走ハイウェイ2 ～ROAD WARRIOR 2050～, Tamsoft /
D3 Publisher 2006, SLPS-20481) for the Sony PlayStation 2, by **shadwolf-labs**. A post-apocalyptic driving and
shooting game: Genshiro Okawara races back down the ruined Tomei Expressway from Tokyo to Nagoya with the
cure for the woman he loves, and four hours on the clock.

**Current version: 1.0** (12 December 2026). Download it from [Releases](../../releases/latest).

## Screenshots

![Title screen](screenshots/title.png)
![Story page](screenshots/story.png)
![Countdown](screenshots/countdown.png)
![On the road: radio chatter](screenshots/radio.png)
![Pause menu](screenshots/pause_menu.png)
![Items](screenshots/items.png)
![Map](screenshots/map.png)

## Translated

- The title screen: an English logo ("THE ESCAPE HIGHWAY 2", with ROAD WARRIOR 2050 kept), "SIMPLE 2000
  SERIES", and "Translation by shadwolf-labs"; the warning screen at boot
- The menus: New Game, Continue, Options, Save, Load, game level and handling, memory-card screens and messages
- The story: the prologue pages, the countdown, the stage-start lines and both endings, redrawn in English
- On the road: radio chatter, place names, distances to go, the HUD messages
- The pause menu, items, weapons, map, and the rest-stop shops (shop names, items, prices, menus)
- Subtitles for the spoken lines that had no text on screen: the bosses' taunts and the hero's lines

The game's own English (HUD labels, Options) is kept as it was. The road signs already show romaji under the
Japanese, as on the real expressway, and are left as they are.

## Patching

The patch applies to the Redump image of the game (a CD image, `.bin` + `.cue`):

| Your copy (Redump) | Patch |
|---|---|
| `Simple 2000 Series Vol. 112 - The Tousou Highway 2 - Road Warrior 2050 (Japan).bin` | `Road.Warrior.2050.English.v1.0.xdelta` |

Apply it to the `.bin` with [Delta Patcher](https://github.com/marco-calautti/DeltaPatcher) or another xdelta
patcher, and keep the `.cue` that came with it (if you rename the `.bin`, change the file name inside the `.cue`
too). The patch refuses a file that is not the right image.

Checksums of the `.bin` before patching (Redump):

| Size | CRC32 | MD5 | SHA-1 |
|---|---|---|---|
| 386,191,344 | E5B50C99 | 7d543116f0252371d92c1739dc13bee2 | 640804dd5779f93f1bdaf86263dad34a271527a6 |

After patching (same size):

| CRC32 | MD5 | SHA-1 |
|---|---|---|
| 8EA2B619 | 352bef2a23c89e823f24051b5934cdcb | 96c12b305403303e8f25b0a898b0ed141e33fce9 |

The patched game is meant to run on a real PlayStation 2 (burned CD or the usual loaders); it was tested in
PCSX2. Only the contents of the game's files change: the disc layout and size stay those of the original.

## Known limitations

- Some lines were checked only in parts of the game an automated test could reach; the rest stops, the boss
  fights and the game-over screen were checked in previews and by forcing the text on screen.
- If the hero's "Is this the end?" line plays outside a stage, its subtitle is not shown.

Reports are welcome in [Issues](../../issues).

## Building from source

The tools in [`tools/`](tools/) rebuild the translation from your own copy of the game (Python 3, Pillow,
numpy). No game data is included in this repository. Put the Redump `.bin` in the project folder under the name
given in [`tools/game.py`](tools/game.py) and extract the disc into `work/disc` as described in
[`NOTES.md`](NOTES.md); `python -X utf8 tools/build.py` builds `test_j.bin`, and
`python -X utf8 tools/release.py v1.0` makes the patch in `work/release/`.

## Credits

Translation and hacking: shadwolf-labs.
Fonts: DejaVu (see `tools/from_ps1/fonts/LICENSE_DEJAVU`), Libre Baskerville (SIL Open Font License, see
`tools/fonts/LICENSE_LIBREBASKERVILLE_OFL.txt`).
*THE 逃走ハイウェイ2 ROAD WARRIOR 2050* © 2006 TAMSOFT, © 2006 D3 PUBLISHER. This is an unofficial fan project,
not affiliated with the rights holders. Please own the original game.

## Version history

- **1.0** (2026-12-12): first release.
