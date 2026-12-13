# English font and VWF (phase 5)

## Decision (**verified** in game 2026-12-14)
VWF in the game's own glyph path: each glyph is already its own GsSPRITE, so the pen advance per code is all
that changes. `asm/vwf.asm` rewrites the small-font routine 0x80013cd8 (codes 0x20-0x9f, 12x16 cells of page 832)
in the same space plus the unreferenced routine after it (0x80013de4; no jal/pointer in the EXE or any file):
same sprite setup, then pen (`0x8006cde0`) += `WIDTHS[code-0x20]` - 12. `tools/enfont.py` draws the glyphs
(`tools/font_en.py`, the SNES project's font at 1x: 9 body rows + 3 descender rows, cell rows 4-15) into page
832 inside `DATA/ETC/MWSET.PAC` (outer 0, inner 0, LZSS; re-encoded by `pac.lzss_encode`) and writes the width
table. Letters keep the JP font's Latin cells (A = 0x32 .. z = 0x65); the rest go in 0x66-0x7e and 0x89-0x9d.
Kept: 0x7f-0x82 UI arrows, 0x83 ー, **0x87/0x88 = the page-wait arrow frames** (found when they showed "= >").
Cells 0x20-0x2a share texels with the 0x10-0x1f half-width digits (v=0, u<128): not used.

Shots: torture line (all printable ASCII) `work/qa/p5tort/sheet.png`; opening captions and town/map-battle boxes
draw through the same path (map battle box **verified** too, h00).

## Limits measured
- Line buffer 0x8006fa70: 0x50 bytes = 40 tokens incl. terminator -> **39 glyphs per line**.
- Map-battle portrait box (h00): 39 x 'm' (234 px) fits from x=78: box text width **>= 234 px**.
- **Glyph sprite pool**: slot = 0xbe - (b[0x80073158] + b[0x8005ec88] + b[0x8005d290]), b[0x8005d290] counts the
  page's glyphs. A page of 9+1+39+1+39+1+39 glyphs lost its 4th line after 3 glyphs in h00; 78 glyphs drew whole.
  So a page holds **about 80-90 glyphs** with the h00 map's sprites (other maps: unmeasured).
  The English 08 space advances without a sprite. The final-stream gate includes speaker ink and both brackets.
