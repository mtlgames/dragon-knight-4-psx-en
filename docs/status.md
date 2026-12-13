# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 6. Translate (phase 5 engine spike + marker build passed 2026-12-14: `python -X utf8 tools/check_boxes.py`).
- **Done:** phases 0-4 (RE notes `docs/re/`, debug tool `tools/debug/`, identity build, script extracted to
  `script/` via `tools/dk4tbl.py`, gate `tools/check_text.py`).
- **Phase 5 (done):** English VWF in game (`docs/re/vwf.md`, decision D9): `asm/vwf.asm` (glyph routine
  0x80013cd8 rewritten, pen advance from a width table; space = control 0x08 narrowed to 3 px in the EXE's 4
  switches + overlays HEX.BIN/OPENING.BIN/ENDING.BIN, `insert.SPACE_SITES`), font `tools/enfont.py` (glyphs from
  `tools/font_en.py`) drawn into page 832 of `DATA/ETC/MWSET.PAC` (`pac.lzss_encode`/`pac.pack`, EXE file table
  size patched). `tools/build.py` now runs `tools/insert.py`: font + asm + **marker text** in every script page
  (`<block>.<script>.<page> The quick brown fox...`, same byte length; ids in `work/text/marker.tsv`).
  Marker build boots (smoke ok) and shows ids in opening captions, m00 CG scenes, town box (m05), map-battle box
  (h00), ending. Width gate: `docs/boxes.tsv` (4 groups, shots in `docs/screenshots/boxes/`), `tools/check_boxes.py`.
  String viewer `tools/debug/view.lua` now takes `VIEW='hex:..'` (from `tools/entext.py --hex "text"`),
  `TARGET='file:off'`, `AFTER`, `FILES`; `tools/debug/pool.lua` logs the sprite pool.
- **Limits for translators/lint (measured):** box text 234 px (`tools/entext.py --width`), name line + 3 lines;
  EXE-path boxes (town, opening captions) max **39 tokens per line incl. spaces** (line buffer 0x50 bytes);
  map-battle box (HEX*.PAC) max **90 glyph sprites per page** (spaces free) - cause not found yet (not the
  sprite pool: 144 slots free; not EXE code; look in HEX.BIN's box code). Lifting it is the next engine task.
- **Next (phase 6):** before dispatching translators: (1) try to lift the 90-glyph cap (HEX.BIN), else put it in
  the lint; (2) write the English insert path (`insert.apply(marker=False)` reading translations, growing
  scripts -> RAM load limits and file sectors unmeasured; `fix_table` stops a build that needs more sectors);
  (3) set up `tools/batches.py` + translator brief with the limits above and the SNES glossary; (4) the code
  -> char table (`tbl/codes.tsv`) is still ~90% escapes: translators need readable JP, so settle it first
  (16x16 kana block, measured pairs in `work/analyze/glyphs.tsv`).
- **Not extracted yet (marker build can't show them):** EXE/overlay strings (menus, name entry charset at EXE
  0x92500, save/load, battle UI labels), graphics text (`docs/re/graphics.md`). Kanji 0x310-0x35f lost texels
  to the English cells (unused by English).
- **Not covered by the debug tool:** `END_LYM` ending, game over, save/load menus. No save editor.
- **Open bugs:** none.
- **Waiting on the user:** GUI keyboard input in `tools/pcsx/` not checked by hand (unattended run);
  PCSX-Redux default keyboard map assumed.
