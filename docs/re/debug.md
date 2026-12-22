# Debug tool: warps, string viewer, story flow

## Story flow (**verified** by disassembly and by warping; `tools/steps.py`)
- Main loop 0x800239a8: title (`0x800c7038`), then `table[step]()` until step == 100. Table of 44 wrappers at
  0x800103d0; step byte at **0x8009F4AC** (zeroed at boot by 0x80023a40; New Game starts at 0).
- A wrapper: load `MACBIN/M##.BIN` (town/story overlay, at `*0x80010484`), call it, then usually load `HEX.BIN` and
  `HEXBIN*/H##.BIN` (at 0x801f0000) and call the map battle, then `step++`.
- Steps: 0 opening, 1-22 m00..m24 (no m11/m13/m17 of their own: called inside other steps), 23-43 the `R` route,
  43 ends with `ENDING.BIN` (`0x800cebe8`).
- File loader `0x8007bf58(index, dest, 0)`; index -> file: `tools/filetable.py`.

## Warp (`tools/debug/warp.lua`, scenes `tools/debug/scenes.tsv`)
Cold boot, poke the step byte while the title is loading, press Start then circle. Scenes: `opening`, `m##`/`m##r`
(town/story part), `h##` (map battle: the warp NOPs the wrapper's town calls, because towns are free-roam), `ending`.
A scene counts as reached when the overlay in RAM equals the file on disc. Party/flag state is New Game's.
`python -X utf8 tools/check_scenes.py` regenerates every state into `work/states/` (77/77 on the original disc,
about 15 min). PCSX-Redux sometimes exits 0xC0000374 while quitting under 6 parallel jobs; the check retries misses.

## Town talk (`MACBIN/M20.BIN`, read by disassembly at base 0x800c7a78)
- 0x8006E010 = 0x80 + town talk id starts that talk (0 = idle); handlers at 0x800d1d94[id]. Script number: 0x8005ED40.
- Talk state per id: 0x8006CAE1 + id*16. Town load sets it to 0xFF when that character's status byte
  (0x8006C887 + character*16) is 0xFA or more. A map battle keeps status 0xF0 and up, so losses persist.
- Leaving Poe: speak to Marlene (31) and Natasha (13), then Marlene again offers "Call Eto". If Seil turned Rosalind down
  in M17 (flag 0x400 at 0x8005EC34) Rosalind (21) must be spoken to first. The original wanted her state to be
  exactly 1, so losing her in battle locked the game (GitHub #2; `insert.poe_patch`). Probe: `tools/debug/poe.lua`.
- Loading a save made in town skips that setup (bit 0x8000 at 0x8006FA50, tested at 0x800CB940): the talk table comes
  from the card, 0xFF included. A save written from the title (`book.lua` alone) has an all-zero table, so it doesn't
  stand for a real town save; copy 0x8006C800-0x8006CDFF from a live town first. Same stuck card: v1.1 sticks, v1.2 leaves.

## String viewer (`tools/debug/view.lua`)
Warps to `opening` and writes the wanted string over OPEN.DAT's first line in RAM (loaded at 0x801dc000) before it is
drawn, so it shows in the game's own dialogue box. **verified** with `DATA/ETC/OPEN.DAT:1ee`. String id until phase 4
= `file:hex offset`. Usage in the file's header.

Box text is drawn **once** (not every frame): writing the line buffer 0x8006fa70 during a box changes nothing.
Dispatcher callers: EXE 0x80011fa0 / 0x80012b90 (town), OPENING overlay 0x800c8860 (one glyph every few frames).
Map battle boxes did not call the dispatcher at all after frame 4700 (font looks different; drawer not found yet).

## Leftover developer menu (not used)
`DATA/HEXBIN/DEBUGSIO.BIN` ("debug program for Dragon Knight 4": map select, sound select, visual select, 236 CGs)
is still on the disc. It loads at 0x801b0000 and its EXE calls all match this EXE; main menu table at file 0xf0
(map 0x1068, sound 0x1a54, visual 0x4140). Its map select calls the MACBIN entries without loading them, so the warp
pokes the step instead. The visual select could help phase 8 check graphics (**guess**: not booted).

## Menu stress probes

Append `--script tools/debug/unit.lua --var UNIT=152 --var SETTLE=3600` to the h09 warp. It points
Kakeru's name at Northallerton. UNIT=56 checks Eagle Feather. The 6-pixel advance fits 13 letters in
the 78-pixel gap before the unit count. Both end tests in HEX.BIN must allow the 08 space.

Run `--script tools/debug/menu.lua --var MENU=520 --frames 3800` without warp.lua to draw a MWSET
entry through the notebook screen. 550 invokes the original developer selector routine. The other
shots in docs/boxes.tsv bound the widest observed English ink and pen moves in this viewer. They
do not prove that the same text is unobstructed by neighbouring fields in every native menu.

## Not covered
The ending warp loads END_LYM.PAC (index 448). ENDING.PAC (447), game over and the save/load
menus beyond the title still need routes.
No save editor: no user saves exist, so `--sav-cases` has nothing to test.
