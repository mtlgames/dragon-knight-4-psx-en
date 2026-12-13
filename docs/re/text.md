# Text engine (Dragon Knight 4, PS1, SLPS-00664)

EXE: `SLPS_006.64`, PS-X, loaded at 0x80010000 (file offset = addr - 0x8000F800).

## Character codes (u16 LE)
Not Shift-JIS. Each code is a cell of a font atlas in VRAM. **verified**: the codes of the Mano line in OPEN.DAT
(file 0x1ee: `ba da 74 74 250 205 ..` = だめ……今話) equal the codes passed to the glyph dispatcher at run time
(exec hook on 0x800138d4) and the u/v of the sprites on screen.

Dispatcher 0x800138d4(code) - cell of each code (**verified** by disassembly; u/v checked on screen for 0x20-0x2ff):

| Codes | Routine | VRAM page x | Cell | CLUT (plane) | Glyphs |
|---|---|---|---|---|---|
| 0x10-0x1f | 0x80013e8c | ? | 8 px wide | 0 | small set (guess) |
| 0x20-0x9f | 0x80013cd8 | 832 (tpage 0xd) | 12 px, 21 per row: n=code-0x20 | 0 | punctuation, hiragana |
| 0xa0-0x17f | 0x80013c1c | 832 | 16x16, col=n&15, v=0x60+(n&0xf0), 14 px advance; n=code-0xa0 | 0 | kana |
| 0x180-0x1ff | 0x80013b64 | 832 | 8 px wide, v=0xf0 (half width; guess: digits/latin) | 0 | half width |
| 0x200-0x2ff | 0x80013968 | 896 (0xe) | 16x16, col=c&15, row=c>>4&15 | 0 | kanji |
| 0x300-0x3ff | 0x80013968 | 832 | same | 1 | kanji |
| 0x400-0x4ff | 0x80013968 | 896 | same | 1 | kanji |
| 0x500-0x5ff | 0x80013968 | 960 (0xf) | same | 0 | kanji |

Plane 0 of page 832 (codes 0x20-0x17f) is the TIM in `ETC/MWSET.PAC.00.00` (**verified** by eye: `…` sits at the
cell of code 0x74); it already has full-width A-Z a-z. The atlas is 4bpp with two 2-bit fonts per texel; CLUT 0x1e0 / 0x1e1 picks the plane. The code -> character table is
not built yet (phase 4: crop the cells and transcribe; SNES `../dragon-knight-4/tbl` helps proof the names).

Seen specials: 0x74 `…`, 0x66 `、`, 0x67 `。`, 0x79 `［`, 0x7a `］` (speaker name).

## Display loop
0x80013704.. reads u16 line buffers at 0x8006fa70 (0x50 bytes per line) and calls the dispatcher per code;
codes >= 0x600 set 0x8005d294 = (code-0x600)*2 instead of drawing (colour; guess).
Glyphs are drawn as one GsSPRITE each (GsSortSprite at 0x80036b9c). Fixed pitch 14 px (kana 12) - English needs
8 px (half-width path at 0x180+ exists) or a VWF hook in this loop (phase 5 decision).

## Script blocks
- Layout: `u16 table[n]` of **word** offsets from the block start, n = table[0]; then the u16 token stream.
  **verified** on OPEN.DAT (9 entries, tokens start at byte 0x12) and MAT00_A.PAC entry 4 (70 entries, tokens at
  byte 0x8c). Whether every block follows it: check in phase 4.
- Tokens: < 0x600 glyph; 0x0001 new line, 0x0002 wait for button (guess: `。 1 2 1` pattern); >= 0x8000-ish are
  script commands (seen 0xA8xx, 0xAFxx, 0xB0xx, 0xE6B3, 0x1EAF..). Command set and argument counts: **not
  mapped**; phase 4 needs the script interpreter disassembled, not guessed.

## Where scripts live
Mostly uncompressed entries inside PACs (see `files.md`), found by counting `67 00 01 00` / `79 00 .. 7a 00`:

| Files | Content |
|---|---|
| `MAT1/MAT*_A.PAC`, `MAT2/MAT*_A2.PAC`, `ENDING.PAC`, `END_LYM.PAC` | story events (about 2/3 of all lines) |
| `HEX1/HEX*A.PAC`, `HEX2/HEX*A.PAC` | map/battle dialogue |
| `ETC/OPEN.DAT` | opening scene (bare script block) |
| `MAT2/SHIN*.DAT` | more events |

Code overlays `HEXBIN/H00-H32.BIN` hold 100-160 glyph-code runs each (from about file 0x1900-0x4000), mixed
with 0xFA/0xFB/0xF9 bytes-as-words: battle/map messages or unit names (**guess**: phase 4 decodes them).
`MACBIN*.BIN` show none. EXE: a code table at file 0x92a94 (name entry; guess).

Raw Shift-JIS in the EXE: memory-card save titles (`ドラゴンナイト４カケルの冒険赤の本`) and the name-entry /
charset rows at file 0x92500; menus are otherwise glyph codes or graphics (phase 4: sweep EXE and `*BIN/*.BIN`
overlays for code runs).
