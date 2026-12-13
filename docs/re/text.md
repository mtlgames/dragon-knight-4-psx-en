# Text engine (Dragon Knight 4, PS1, SLPS-00664)

EXE: `SLPS_006.64`, PS-X, loaded at 0x80010000 (file offset = addr - 0x8000F800).

## Character codes (u16 LE)
Not Shift-JIS. Each code is a cell of a font atlas in VRAM. **Verified**: the codes of the Mano line in
OPEN.DAT (file 0x1ee: `ba da 74 74 fa cd` = だめ……今話) equal the codes passed to the glyph dispatcher
at run time (exec hook on 0x800138d4) and the u/v of the sprites on screen.

Dispatcher 0x800138d4(code) - cell origin of each code (**verified** for code->u/v by an exec hook on
0x80013f2c, which reads the cell origin the dispatcher cached at 0x80072884 (u) and 0x8006fa44 (v)):

| Codes | Routine | VRAM page x | Cell | Shades | Glyphs |
|---|---|---|---|---|---|
| 0x00 | end of line | - | - | - | - |
| 0x01 / 0x02 | newline / wait for button | - | - | - | - |
| 0x08 / 0x09 / 0x0a | advance 8 / 12 / 14 px | - | - | - | - |
| 0x10-0x1f | 0x80013e8c | ? | 8 px wide | ? | small set (**not mapped**) |
| 0x20-0x9f | 0x80013cd8 | 832 | 12 px: `u=(n%21)*12, v=(n//21)*16`, n=code-0x20 | 8-15 | digits, Latin, punctuation, kana |
| 0xa0-0x13f | 0x80013c1c | 832 | 16x16: `u=(n&15)*16, v=(n&0xf0)+0x60` | 8-15 | kana |
| 0x180-0x1ff | 0x80013b64 | 832 | 8 px wide, v=0xf0 | 8-15 | half width (**cell u not mapped**) |
| 0x200-0x2ff | 0x80013968 | 896 | 16x16, `u=(n&15)*16, v=(n>>4&15)*16` | 1-7 | kanji |
| 0x300-0x3ff | 0x80013968 | 832 | same | 1-7 | kanji |
| 0x400-0x4ff | 0x80013968 | 896 | same | 8-15 | kanji |
| 0x500-0x5ff | 0x80013968 | 960 | same | 8-15 | kanji/big Latin (**role unconfirmed**) |
| >= 0x600 | 0x800138d4 high-nibble tree | - | - | - | script command, not a glyph |

**Two fonts per page (verified 2026-12-13).** Each page is a 4bpp TIM, so a texel is a 4-bit value: shades
1-7 hold one font and shades 8-15 the other. Rendering `value != 0` shows the two overlaid, which is what
made page 832 look like nothing but kanji. Split it and page 832 reads as: **shades 1-7** = the kanji grid
(codes 0x300-0x3ff), **shades 8-15** = the text font (digits, Latin upper and lower case, punctuation,
hiragana あいうえお…, katakana アイウエオ…, then a few specials). Page 896: shades 1-7 = codes 0x200-0x2ff,
shades 8-15 = codes 0x400-0x4ff. Page 960: shades 8-15 are the big digits and Latin of the title/menus.
Page 768 (`MWSET.PAC.01.00.00`) is the menu/UI page: ON/OFF/AUTO, NEW GAME, portraits, cursor.

The code -> character table is `tbl/codes.tsv`, built by `tools/mktbl.py` (Dice overlap against MS Gothic
at the same pixel size) and filtered by `tools/mkcodes.py`. **It is not finished**: about 90% of glyph
tokens still escape as `[XXXX]`. Codes confirmed in game are marked `verified` in the table:
0x74 `…`, 0x66 `、`, 0x67 `。`, 0x79 `［`, 0x7a `］`. The next work is to settle the 16x16 kana block, the
0x10-0x1f set and the 0x180-0x1ff cells, then re-run the matcher; `work/analyze/glyphs.tsv` holds the
measured code/u/v pairs (30 codes from the title/menu transition).

## Text format (`script/`, `tools/dk4tbl.py`)
Tokens below 0x600 are glyph codes; 0x0001 is a line break (written `\n`), 0x0002 waits for a button
(written `{p}`); everything else is a script command and stays opaque as `[XXXX]`. Codes with no table
entry are escapes too, so decode/encode round-trips byte for byte whether the table is complete or not.
`[` and `{p}` are therefore reserved in the text files.

## Display loop
0x80013704.. reads u16 line buffers at 0x8006fa70 (0x50 bytes per line) and calls the dispatcher per code.
Glyphs are drawn as one GsSPRITE each (GsSortSprite at 0x80036b9c). Fixed pitch 14 px (kana 12) - English
needs 8 px (half-width path at 0x180+ exists) or a VWF hook in this loop (phase 5 decision).

## Script blocks
- Layout (**verified** on all 115 blocks): a `u16` table of **word** offsets whose count `n = table[0]`
  doubles as script 0's offset, so the streams start at byte `2*n`. `table[i]` is script i's start;
  script i ends where script i+1 starts, and the last one ends at the end of the entry. Every stream is
  u16, ends with 0x0000, and holds only glyph tokens and 0xA000-0xBFFF commands. The table tiles the
  entry exactly: no gap, no padding, no leftover bytes - `tools/check_text.py` asserts this.
- 115 blocks, 22,875 scripts, 1,136,733 glyph tokens. Sources: `ETC/OPEN.DAT` (bare file), `MAT1/MAT*_A.PAC`,
  `HEX1/HEX*.PAC`, `HEX2/HEX*.PAC`, `MAT1/SHIN1.DAT`, `MAT2/SHIN2.DAT`, `MAT2/MAT*_A2.PAC`,
  `MAT2/ENDING.PAC`, `MAT2/END_LYM.PAC` (see `script/index.tsv`).

## Where scripts live
Mostly uncompressed entries inside PACs (see `files.md`). `tools/scripts.py list` prints every block.

Code overlays `HEXBIN/H00-H32.BIN` and `MACBIN*/` hold **bytecode**, not block text: scanning them for
glyph runs finds only the event scripts' own tokens and instruction data (**checked**; they are in
`tbl/keep.tsv` as `code`). Whether they carry inline strings that code reaches without a pointer is still
open - the phase 5 marker build is the check. Raw Shift-JIS in the EXE: memory-card save titles
(`ドラゴンナイト４カケルの冒険赤の本`) and the name-entry charset rows at file 0x92500 (**not extracted**;
name entry is graphics/input, phase 6 decides).
