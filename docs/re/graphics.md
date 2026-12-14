# Graphics text survey

Method: every TIM on the disc (inside nested PACs too) rendered by `tools/timsheets.py work/extract/files
work/gfx/sweep` (1391 unique, `index.tsv` maps id -> file@offset), read by four reviewers; unclear ids zoomed.
Ids below are that sweep's ids. Not covered: STR movies (LOGO/ROBO, logos), art that is not a TIM, lettering too
small for sheet scale. Phase 8 tours must confirm each row on screen.

| Ids | Source (first place) | Japanese | Plan |
|---|---|---|---|
| 505 | `ETC/MWSET.PAC.00.00` | font atlas: digits, full-width Latin, punctuation, 12 px + 16 px kana (codes 0x20-0x17f), battle labels (AT DF .. EXP, already Latin) | done: English VWF font drawn here (phase 5, `tools/enfont.py`) |
| 506 | MWSET | large digits/Latin | keep: no Japanese |
| 552 | `HEX1/HEX00A.PAC.03.04` | `ユニットをえらんで下さい` + OK, unit-type name strips, kana glyph rows | done: prompt `hex_select`; strips `hex_units_a`..`e` (Sword, Dragon:A, Ninja, Magic, Dragon:G, Golem, Rider, Sapper, M.Sword, Axe, Cannon, Priest, Bow, Brawl; 6 px a letter inside each strip's own width); all 33 HEX*A copies. The prompt (castle call list) is never drawn from a New Game warp (empty roster; the 20 x 0xAC table at 0x8009F4F8 that 0x8002c994 initialises stays empty through story warps); its proof is the h09 battle's texture page read back from VRAM (`tools/vramshot.py`, tour extra `hex_select`: page 832,256, CLUT 288,480) |
| 1-51, 552 (kana rows) | battle mini-font: 8x8 cells at x 104+, 16 per row | digits, small kana, katakana, IPT, drawn from **game glyph codes** by HEX.BIN (routine at file 0x11cc, base 0x800c7a78: reads the HEX script block's string; < 0x28 ends; 0x6a/0x83/0x3a/0x41/0x3e punctuation; < 0xe7: x = ((code-0x88)&15)*8+0x68; >= 0xe7 katakana from code-0xd0). Draws the unit-box name line (seen: `ン隊"ケ` for an English name) | done (552): `hex_minifont` (5x7 caps + small-caps lowercase in the kana cells) + `insert.MINIFONT_PATCH` (code -> cell byte table `gfx_make.mini_table()` in the freed mapping code; end test < 0x08 so the space draws). The unit box's stat numbers (LV, AT.., turn) come from a separate drawer that uses cells 0-9 and 19-22 (+, -) directly: those keep their art (`MINI_KEEP`). Sheets 0-1 (BTLBG*.PAC.01, side-view battle): no drawer maps text to those cells (only HEX.BIN has the kana->cell code), no text seen in side-view shots: keep, phase 8 tour confirms |
| 1-51 (strips) | `BTLBG*.PAC.01` x 104 y 0-31, y 72 | the same unit-type strips in the side-view battle texture | keep for now: no side-view screen showing them found yet (phase 8 tour); redraw with `mini_strips` if one appears |
| LOGO.STR | prologue FMV | captions `遠い遠い未来の世界……` (on screen at boot frame 2600, smoke `final.png`; not in any script file), `人類は新しい文明のありかたを見付け出していた`, `そんな時代…… 物語は` burned into the MDEC frames (blurred, not font text; not in any file's glyph codes) | done (D11): `tools/fmv.py` re-encodes only the caption frames 59-123, 151-229, 253-355 (jPSXdec partial-replace of the caption rect; same size and LBA; 2163 changed sectors, ~5 MB carried); English from the SNES prologue; checked: `tour.py --extra` prologue sheet |
| 512 | `ETC/TITLE.PAC.00` (16 bpp) | `©エルフ1994 ©バンプレ企画1996` | done: `title_copyright` ("©elf 1994 ©Banpre Kikaku 1996", old lettering erased by `gfx_make.erase_lettering`; in-game `work/qa/tour/title/sheet.png` reviewed ok) |
| 911 | `MAT2/ENDING.PAC.01.06` | `バンプレ企画` logo line, Latin credit font | done: `credits_banpre` ("Banpre Kikaku"; not what the credit pages show, see next row) |
| - | `BTLE7A/BTLEND.DAT` chunk 60 leaf 0, `BTLEND_A.DAT` chunk 58 leaf 0 | credit book page `バンプレ企画` (pages stream from these DATs: 24-sector chunks, each a 2-leaf LZSS PAC of 256x256 8bpp TIMs, read to 0x80110000 and decoded by 0x80011ba0 every ~292 frames; gfx path `@chunk.leaf`) | done: `credits_page_banpre` (DejaVu Serif Bold 11 blended to the page palette; in-game f21900 checked). All other pages are the original's own Latin art |
| 478 | battle effect | `臨兵闘者皆陣列在前` (spell characters) | keep: ritual art (ruling to record if changed) |
| 406 | `BTLP012` effect | a Sanskrit seed syllable | keep (not Japanese) |
| 820, 853 | `MAT02_A` map tileset | small red shop sign in kana | keep for now: 5-px red kana on a wall poster (`MAT02_A`/`MAT08_A.PAC.01.00`, x 147-174, y 100-108), unreadable even zoomed; open question in docs/status.md |
| 1335 | `V204` card art | unreadable book-cover scribble | keep |

Title logo, menus on the save-book screen (NEW GAME, EXIT, YES/NO), GAME OVER, TURN OVER: already English.
Dialogue is font-drawn script text. The prologue captions (`そんな時代……`) are not: they are inside LOGO.STR (row above).
