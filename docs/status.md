# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 4. Extract passed 2026-12-13 (`python -X utf8 tools/check_text.py`, also in `tools/check.py`).
- **Done:** RE notes in `docs/re/` (text codes and the two fonts per page, script blocks, PAC/LZSS, EXE file
  table, story-step table, graphics survey); tools `pac.py`, `isols.py`, `timsheets.py`, `filetable.py`,
  `steps.py`, `fontps1.py`, `mktbl.py`, `mkcodes.py`; debug tool `tools/debug/` (warp to every story step, map
  battle and the ending; string viewer): `docs/re/debug.md`; `tools/build.py` (check_rom -> dumpsxiso ->
  mkpsxiso; `--identity` proves the round trip, `build/dk4_en.bin/.cue` boots).
- **Phase 4 (done):** the script is extracted to `script/` (one file per block, `script/index.tsv` maps
  id -> file, byte range, glyph and escape counts) through the codec in `tools/dk4tbl.py`; `tools/scripts.py`
  finds the blocks and `tools/check_text.py` is the gate: every script round-trips byte for byte, each block's
  header tiles its entry exactly, and every non-block leaf that carries dialogue-like text is accounted for in
  `tbl/keep.tsv` with a reason the check re-proves (`tim<N>` = N well-formed TIMs, `code` = an overlay or the
  EXE, `record` = a 0x0023-headed map record, `palette` = a counting colour table). Totals: 115 blocks,
  22,875 scripts, 1,136,733 glyph tokens.
- **Open (font table):** `tbl/codes.tsv` has only 116 codes, so 90% of glyph tokens are `[XXXX]` escapes - the
  extraction is complete and lossless but not yet readable. Settle the 16x16 kana block (its cells read as
  12 px fragments), the 0x10-0x1f set and the 0x180-0x1ff half-width cells, then re-run
  `tools/mktbl.py` + `tools/mkcodes.py`. `work/analyze/glyphs.tsv` has the measured code/u/v pairs; the exec
  hook in `work/analyze/glyphlog.lua` collects more (needs `emu.py --debugger`). More scenes = more measured
  cells = no geometry guessing.
- **Next (phase 5):** engine spike and marker build - font/VWF decision, and the marker build doubles as the
  check for text the extractor missed (overlay inline strings, the 0x10-0x1f set, EXE charset rows).
- **Later (noted in docs/re):** script command arguments (`tools/scripts.py` treats every >= 0x600 token as an
  opaque 2-byte command; argument counts still come from the interpreter); map-battle box renderer (not the
  0x800138d4 dispatcher); RAM load limits; relocation of grown files. `tools/check_scenes.py <build cue>`
  compares overlays with the files in `work/extract`: once overlays are edited, extract the build for it.
  Edits go in `work/build/files` and are repacked by `build.py`.
- **Not covered by the debug tool:** `END_LYM` ending, game over, save/load menus. No save editor (no user
  saves).
- **Open bugs:** none.
- **Waiting on the user:** GUI keyboard input in `tools/pcsx/` not checked by hand (unattended run);
  PCSX-Redux default keyboard map assumed.
