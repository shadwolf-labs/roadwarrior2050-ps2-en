# Review log (Road Warrior 2050)

The user's feedback from each viewing, and what was changed. Newest at the bottom.

## Review 1 (2026-12-12)
- Played by the user on test_j.bin (tools/review.py: private PCSX2 copy, controller + sound): opening, story,
  countdown, first stage, pause menu. User: "It looks great!" - no fixes asked. Decision: release as v1.0.

## Report after v1.0 (2026-12-14)
- User: in the rest-stop shop menu only two of the five category names showed (Car Repair and others blank).
- Cause: tools/progtext.py put strings that did not fit into the spare bytes after shorter English lines, then
  blanked those lines' whole old space when writing them, erasing what had been moved there. Nine strings were
  blank: shop menu Buy Gear / Car Repair / Exit, the Body Armor heading, the map goals Ashigara / Fujikawa /
  Makinohara / Hamanako ("... km to go"), the radio "In combat!". Fixed (only the bytes up to the spare part
  are blanked); every string reference checked intact (347 + 88 moved), the nine read back from the running
  game's memory. Not yet seen on screen: user to check a shop.
- Wider check: the released v1.0 program (read from work/release/disc.bin, identical to what the old tool
  makes) has **52** blank lines, not 9: also 29 police/gang radio lines, 4 radio news lines, the
  Hamamatsu-Nishi IC name, 3 stage goals (Protect the cure! ...), 5 shopkeeper lines. The fixed build has none
  (371 strings checked in the finished program, and no later patch touches any of them).
- User's shop screenshot (captures/pcsx2/snaps, 2026-12-14 17:52): (1) "The G r i l l e  G u a r d, huh?":
  the shopkeeper's "%s" gets the item name in the shop's full-width letters, drawn 20 px each. Fixed: the text
  drawer and line measurer now draw full-width 0-9 A-Z a-z, space and - . ! ? as our proportional letters
  (tools/textpatch.py FW/MPAIR); checked in the game: a forced subtitle mixing full-width "Grille" and ASCII
  "Guard, huh?" draws as one even line (captures/t40). (2) Yes/No showed "はい": the shop has its own copy
  at 365148, now " Yes". (3) the "-" after "Kohoku" in the header is the bar artwork's raised edge, not text:
  left as it is.
