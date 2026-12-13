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
all 50 script PACs moved warps to m00 and shows its English box. `DK4_MOVE=rel,..` forces a move (debug).
Our LZSS encoder packs a little worse than the original, so every edited PAC grows a few KB.

## PAC (**verified**: `tools/pac.py`, all 1345 LZ entries of the top level consume exactly their size)
Entry table of 12 bytes `(u16 type, u32 offset, u32 size, u16 0)`, ending where the first entry's data starts.
Entries may themselves be PACs. Type 0x1001 = LZSS; other types are raw (TIM, script, sound data...).

## LZSS (type 0x1001)
`u32 unpacked size`, then Okumura LZSS: flag byte LSB first (1 = literal), match = 2 bytes
`pos = b0 | (b1 & 0xF0) << 4`, `len = (b1 & 0x0F) + 3`, 4096-byte ring starting at 0xFEE, zero filled.
No compressor yet (needed only if a graphic or script inside a 0x1001 entry is edited: graphics are).

## Free space / limits (**not measured**)
RAM load-buffer sizes for script blocks and PACs are unknown: measure before phase 7 grows any block.
