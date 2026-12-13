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
| 0x200-0x2ff | 0x80013968 | 896 | 16x16, `u=(n&15)*16, v=(n>>4&15)*16` | text CLUT | kanji |
| 0x300-0x3ff | 0x80013968 | 832 | same | kanji CLUT | kanji |
| 0x400-0x4ff | 0x80013968 | 896 | same | kanji CLUT | kanji |
| 0x500-0x5ff | 0x80013968 | 960 | same | text CLUT | kanji (rare) |
| >= 0x600 | 0x800138d4 high-nibble tree | - | - | - | script command, not a glyph |

**Two fonts per page, split by CLUT (settled 2026-12-14).** Each page is a 4bpp TIM holding two fonts
with drop shadows. The page-832 TIM's CLUT comes in row pairs: row 0 (text font) draws texels 6/8/9/10 as
ink, row 1 (kanji font) draws 4/7/9/14; the other values are shadows (`fontps1.INK`). The earlier
"shades 1-7 / 8-15" split mixed ink with shadow, which is why kanji came out as blobs.
Page 832 text CLUT: 12 px cells `0..9 A..Z a..z 、。．・：？！‼⁉々―／～…“”（）［］「」『』 ー ヶ ▼` from code
0x28, small kana ぁぃぅぇぉっゃゅょァィゥェォッャュョ from 0x89; then the 16x16 kana block from 0xa0 in plain
JIS order (あいうえお…ん, アイウエオ…ンヴ, to 0x12e), then battle labels (AT DF RE MV SL UN, not text).
Page 768 (`MWSET.PAC.01.00.00`) is the menu/UI page: ON/OFF/AUTO, NEW GAME, portraits, cursor.

The code -> character table `tbl/codes.tsv` is **complete** for every glyph code the script uses (1,129 codes,
928 kanji): `tools/mkcodes.py` writes it from the layout rule above plus `tbl/kanji_read.txt`, kanji read by
eye off `tools/glyphsheet.py` sheets. 658 kanji were confirmed against the SNES project's Japanese script on
7,028 pages whose kana skeleton matches a SNES line (5 misreads fixed: 狭 貸 条 …); the rest are single reads,
so a translator who meets a kanji that makes no sense should say so (`NOTE: kanji`). Script commands stay
`[XXXX]` escapes; `[000A]` is the 14 px advance control.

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
open - the phase 5 marker build is the check. The six Shift-JIS memory-card title slots at b8048 are 64 bytes
each. The build writes fullwidth Latin game, hero and book colour, NUL padded. The character arrays at 92500
are a sprite lookup table referenced from a5090, used by the original side-view renderer at 800ac1b0.
They do not establish that a name-entry screen exists.

### Side-view battle text

The AA00 leaf in 33 BTLP archives contains executable code and 98 Shift-JIS attack announcements.
The loader copies the leaf starting at +8 to 801e8000. LUI/ADDIU references in this code address the names.
The animation copies one to 800b54e4 (strcpy at 800ac6ac), then calls 800ac43c from 800ae53c.
The original 800ac1b0 maps Shift-JIS through the EXE charset to four-byte sprite descriptors.
`tools/attacks.py` retargets the references to appended English glyph strings within the same sector budget,
clears the old text and removes Japanese line splits. `asm/attacks.asm` maps glyphs to the English font,
with an empty cell for spaces and 8 px centring. The longest is 25 cells (200 px).

`tools/cardscan.py` runs the skill's jp_left DBCS scanner on the card slots and candidate NUL-delimited
double-byte strings throughout the rebuilt image, descending into decoded PAC leaves. Exceptions in
`tbl/sjis-reviewed.tsv` are keyed by leaf, offset and exact run. There is no blanket file exemption.
The candidate scan excludes TIM pixels and XA/STR streams. It cannot detect tile art, unbounded strings
embedded in code or captions baked into video. The custom token format is checked separately.
