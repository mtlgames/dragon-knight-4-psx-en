# Disc, containers, compression, space

## Disc
449,944,656-byte Mode 2/2352 image, 854 files. `tools/mkpsxiso/.../dumpsxiso` extracts it; `tools/isols.py BIN`
lists LBA and size. Order: executable, `DATA/*` , XA streams, `XA1/XADAMI1.XA` (28 MB, name suggests a dummy) last.

## Identity repack (**verified** 2026-12-13)
`tools/build.py --identity` (also in `tools/check.py`) runs `dumpsxiso -q -l -x work/id/files -s work/id/layout.xml`
on the `.cue`, then `mkpsxiso -y -o build/id.bin -c build/id.cue work/id/layout.xml`, and compares SHA-1 with the
dump: same 449,944,656 bytes, same hash (`b9ccc808...`) as `rom.sha1`. `-l` writes every file's LBA into the XML as
`offs=`, which is what keeps XA streams and everything else where the dump has them; the layout ends with
`<dummy sectors="150" type="0">` covering the tail after `XADAMI1.XA`. Both tools resolve paths from the XML's own
folder, so `-x`/`-s` are given relative to the repo root and the XML holds `files/...` sources. The 450 MB round trip
takes about 4 s, so it runs in every commit's check. `build.py` (no flag) repacks `work/build/layout.xml` as
`build/dk4_en.bin/.cue`, which passes `emu.py --smoke` (exit 0, 2600 frames).

## File table in the EXE (**verified** by matching the ISO tree)
`SLPS_006.64` file 0x764ec..0x77bc0: `(u32 lba, u32 size)` pairs, 729 of 854 files. No file names in the EXE, so a
file that moves or changes size must be patched here. Not listed: XA streams (addressed some other way - **keep
their LBAs**); `LOGO.STR`/`ROBO.STR` have their LBA listed with another size (sector-based).

Relocation (**verified** 2026-12-14, `insert.relocate`): a file that outgrows its sectors gets a new `offs` past
the last file + 150 sectors, and its table pair is repointed; every other file's `offs` is reset to the dump's LBA
on each build (a reused `work/build/layout.xml` keeps the previous build's moves, which overlapped). A build with
all 50 script PACs moved warps to m00 and shows its English box.
Our LZSS encoder packs a little worse than the original, so every edited PAC grows a few KB.

## PAC (**verified**: `tools/pac.py`, all 1345 LZ entries of the top level consume exactly their size)
Entry table of 12 bytes `(u16 type, u32 offset, u32 size, u16 0)`, ending where the first entry's data starts.
Entries may themselves be PACs. Type 0x1001 = LZSS; other types are raw (TIM, script, sound data...).

## LZSS (type 0x1001)
`u32 unpacked size`, then Okumura LZSS: flag byte LSB first (1 = literal), match = 2 bytes
`pos = b0 | (b1 & 0xF0) << 4`, `len = (b1 & 0x0F) + 3`, 4096-byte ring starting at 0xFEE, zero filled.
No compressor yet (needed only if a graphic or script inside a 0x1001 entry is edited: graphics are).

## Load limits and English text buffers

Cold boot with `tools/debug/warp.lua`, `--debugger --script tools/debug/loads.lua` logs the file index, destination
and return address. The trace is at 8007bf58. The transfer at 8007d180 copies the size from the PAC directory
verbatim via 8003d944. A PAC is still live until its last entry has been copied. Addresses below are hex.

| Resource | Observed loader / constraint |
|---|---|
| MAT | m23r index 470 at 80110000, RA 800c7c0c. M23R.BIN copies entries to 8018d000, 8016a000, 801b0000 and 801dc000 in that order. Limit 5a000 before entry 1 destroys the end of the loaded file. m15r index 463 at the same base. The old English MAT23_A2 size 373436 exceeded this bound. |
| Ending | ending index 448 at 80110000, RA 800c7fc8. Apply the town limit to both ending variants. |
| SHIN | M02.BIN + b978 loads 445 at 80110000 then copies one entry to 80148000. Reserve at most 1000 per entry. |
| HEX | h24 index 321 and h31 index 328 at 80110000, RA 800eaa88. Retain the largest stock load of 322 sectors (HEX24A, 658650 bytes) as a conservative upper bound. HEX.BIN + 22fb0 copies entry 5 to 801dc000. The AA00 animation code at 801e8000 (8007cd44) caps the text area at c000. |
| MWSET | 275 at 80150000, original 42 sectors. MWSET.BIN at 800c7e84 copies entry 2 to 801ec000. H overlays and town sprite work start at 801f0000. |
| OPEN / TITLE | opening loads 276 at 801dc000, below the menu table. TITLE is staged at 80180000, held to the original 54 sectors. |

`insert.check_load` includes CD sector rounding. The audit bounds LZSS output by the stock decoded leaf size.
Graphic dimensions are unchanged. Limits derived from stock occupancy are conservative, not a complete map of the heap.

### Compact entries

English town, battle and menu blocks that outgrow their region use `tools/compact.py`. A set bit 15 in an
offset means the low 15 bits select a word-aligned byte stream. The first byte supplies bits 8–15 of the
expansion address in 801e0000. Then each byte is one token, except ff followed by a literal little-endian
word. Zero still terminates. Plain offsets keep the original format, including MWSET names 0–222 used
by HEX.BIN. Compact dialogue scratch is 801ea100..801ebfff for towns, 801e6000..801e7fff for battles.
Menus use 801ef800..801effff. Both the packed streams and the longest decoded entry have to fit.

`asm/compact.asm` shares the five copies of the dispatch at 80012dfc..80012f50 to fit the expander,
keeping the five jump-table entry addresses. It also handles the direct draw path and the secondary menu
lookup. ENDING.BIN + 5568 calls the same code. The gate checks the original bytes and entry points,
assembles on zero and ff inputs, checks exact write spans, and decodes packed entries back to u16 for comparison.
The optional Unicorn test executes the MIPS lookup and sprite conversion. Cold boots reached English text
on m15r, m23r, h24 and ending. The ending warp loads END_LYM.PAC, so the other ending still needs coverage.
